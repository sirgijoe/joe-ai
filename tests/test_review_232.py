"""2.3.2: fixes from the outside review of 2.3.1.

#4  a portable Joe's settings file carries none of the vault's keys (engine_key was left in)
#7  two missions queued in the same second both stay (the second used to replace the first)
#16 a mission Joe won't queue is an error to the connected app, not a success
#5  a paired phone has its own conversation: nothing said or attached on the PC reaches its prompts
#6  joe_summarize checks the address the chosen writing program really uses, before reading the file
#3  RESUME still hands a finished task's items to the task that works FROM it
#2  a part written to the file but not yet counted (Joe closed in between) isn't written twice on resume
#1  a new run started while the old one wraps up: no lock held while waiting, and the old one's last
    steps never empty the new one's queue
"""
from __future__ import annotations

import json
import threading
from datetime import datetime

import pytest

from joeai import fsutil, mcp, portable, shrink, vault
from joeai.config import Settings
from joeai.engine import Engine
from joeai.items import split_items
from joeai.mission import parse

from fake_ollama import FakeOllama
from test_core import env  # noqa: F401
from test_textengines import _H, _server
from test_tools import app  # noqa: F401

GOOD = """=== JOE MISSION ===
TASK: Mug blurbs
CHUNKS: 2 x 5
FORMAT: one friendly line per mug
=== END ==="""
BAD = GOOD.replace("FORMAT", "SAVE: ../../evil.md\nFORMAT")


@pytest.fixture
def joe(tmp_path, monkeypatch):
    monkeypatch.setenv("JOE_CONFIG", str(tmp_path / "settings.json"))
    fake = FakeOllama()
    s = Settings()
    s.workspace = str(tmp_path / "ws")
    s.ollama.url = fake.url
    s.ollama.text_model = "qwen3:14b"
    s.save()
    j = mcp.Joe(s)
    j.fake = fake
    (j.sb.output / "x.txt").write_text("hello from Output\n", encoding="utf-8")
    yield j
    fake.close()


def _call(joe, name, args):
    return mcp.handle(joe, {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                            "params": {"name": name, "arguments": args}})["result"]


# --------------------------------------------------------------------------- #4 portable keys
def _all_keys_set() -> Settings:
    s = Settings()
    d = {}
    for p in vault.SECRETS:
        obj = s
        for k in p[:-1]:
            obj = getattr(obj, k)
        setattr(obj, p[-1], "SECRET-" + vault.dotted(p))
        d[vault.dotted(p)] = getattr(obj, p[-1])
    assert len(d) == len(vault.SECRETS) and all(d.values())
    return s


def test_portable_settings_carry_none_of_the_vaults_keys():
    d = portable.portable_settings(_all_keys_set())
    for p in vault.SECRETS:
        assert vault._get(d, p) == "", vault.dotted(p)
    assert "SECRET-" not in json.dumps(d)


def test_a_made_portable_joe_has_no_keys_on_the_drive(tmp_path, monkeypatch):
    monkeypatch.setenv("JOE_PORTABLE", "0")
    s = _all_keys_set()
    s.workspace = str(tmp_path / "ws")
    target = tmp_path / "usb" / "Joe"
    target.parent.mkdir()
    portable.make(s, target, {"settings": True}, lambda m: None)
    text = (target / "JoeData" / "settings" / "settings.json").read_text(encoding="utf-8")
    assert "SECRET-" not in text
    assert s.ollama.engine_key == "SECRET-ollama.engine_key"      # this PC's own settings are untouched


# --------------------------------------------------------------------------- #7 same-second names
class _Frozen(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 11, 30, 21, 0, 0)


@pytest.mark.parametrize("tonight", [False, True])
def test_two_missions_in_the_same_second_both_stay(joe, monkeypatch, tonight):
    monkeypatch.setattr(mcp, "datetime", _Frozen)
    first, second = GOOD, GOOD.replace("one friendly line", "one grumpy line")
    a = joe.queue(first, tonight=tonight)
    b = joe.queue(second, tonight=tonight)
    c = joe.queue(first, "Mug blurbs", tonight=tonight)
    folder = joe.sb.missions / ("Tonight" if tonight else "Queue")
    files = sorted(p.name for p in folder.glob("*.txt"))
    assert files == ["mug-blurbs_20261130_210000.txt", "mug-blurbs_20261130_210000_2.txt",
                     "mug-blurbs_20261130_210000_3.txt"]
    texts = [(folder / f).read_text(encoding="utf-8") for f in files]
    assert "friendly" in texts[0] and "grumpy" in texts[1] and "friendly" in texts[2]
    for out, name in zip((a, b, c), files):                       # each answer names its own file
        assert name in out and not isinstance(out, mcp.Refused)
    assert mcp._mission_files(folder) and set(mcp._mission_files(folder)) == set(files)


def test_save_for_tonight_twice_in_a_second_keeps_both(app, monkeypatch):  # noqa: F811
    """Joe's own SAVE FOR TONIGHT button goes through the same Joe.queue."""
    monkeypatch.setattr(mcp, "datetime", _Frozen)
    j = mcp.Joe(app.settings)
    j.sb = app.sb
    j.queue(GOOD, tonight=True)
    j.queue(GOOD, tonight=True)
    assert len(mcp._mission_files(app.sb.missions / "Tonight")) == 2


def test_write_new_text_never_replaces(tmp_path):
    p = tmp_path / "a" / "one.txt"
    fsutil.write_new_text(p, "first\n")
    with pytest.raises(FileExistsError):
        fsutil.write_new_text(p, "second\n")
    assert p.read_text(encoding="utf-8") == "first\n"


# --------------------------------------------------------------------------- #16 refusals are errors
def test_a_refused_mission_is_an_error_to_the_app(joe):
    r = _call(joe, "joe_queue_mission", {"mission": BAD})
    text = r["content"][0]["text"]
    assert r["isError"] is True
    assert text.startswith("Problem:") and "Nothing was queued" in text      # the same readable words
    assert not list((joe.sb.missions / "Queue").glob("*.txt"))
    r = _call(joe, "joe_queue_mission", {"mission": GOOD})
    assert r["isError"] is False and "Queued as mug-blurbs_" in r["content"][0]["text"]
    assert len(list((joe.sb.missions / "Queue").glob("*.txt"))) == 1


def test_a_refusal_through_another_tool_is_an_error_too(joe, monkeypatch):
    """joe_make_pictures and joe_run_tool queue through the same check."""
    monkeypatch.setattr(mcp.Joe, "check", lambda self, text: (False, "Problem: no"))
    r = _call(joe, "joe_make_pictures", {"description": "a red mug", "count": 4, "style": "nonsense"})
    assert r["isError"] is True and "Nothing was queued" in r["content"][0]["text"]
    assert "isn't one of Joe's" not in r["content"][0]["text"]


def test_checking_a_bad_mission_is_still_an_answer(joe):
    """joe_check_mission was asked "is this right?"; "no, because..." is its answer, not a failure."""
    r = _call(joe, "joe_check_mission", {"mission": BAD})
    assert r["isError"] is False and r["content"][0]["text"].startswith("Problem:")


# --------------------------------------------------------------------------- #5 the phone's own talk
SECRET = "the garage code is 4417"


def test_phone_talk_never_sees_the_pcs_conversation(app):  # noqa: F811
    app.chat_history = [
        {"role": "user", "content": "what does this say?\n\n[attached notes.txt]\n" + SECRET},
        {"role": "assistant", "content": "It says " + SECRET + "."}]
    seen: list = []
    from joeai import chat
    real = chat.reply

    def spy(a, history, text):
        seen.append([dict(h) for h in history])
        return real(a, history, text)
    chat.reply = spy
    try:
        r = app.phone.ask("what was in that file again?", "phone-a")
    finally:
        chat.reply = real
    assert r["ok"], r
    assert seen == [[]]                                    # the phone's first turn starts from nothing
    assert len(app.chat_history) == 2                      # and adds nothing to the PC's conversation
    assert [h["role"] for h in app.phone._talks["phone-a"]] == ["user", "assistant"]


def test_phone_prompt_holds_no_pc_attachment_text(app, monkeypatch):  # noqa: F811
    sent: list = []
    real = app.services.ollama.chat

    def chat(msgs, **kw):
        sent.append(json.dumps(msgs))
        return real(msgs, **kw)
    monkeypatch.setattr(app.services.ollama, "chat", chat)
    app.chat_history = [
        {"role": "user", "content": "what does this say?\n\n[attached notes.txt]\n" + SECRET},
        {"role": "assistant", "content": "It says " + SECRET + "."}]
    assert app.phone.ask("what was in that file again?", "phone-a")["ok"]
    assert sent and all(SECRET not in s and "[attached" not in s for s in sent)
    sent.clear()
    assert app.talk("what was in that file again?")["ok"]  # the PC's own Talk still has its conversation
    assert sent and SECRET in sent[0]


def test_each_phone_has_its_own_conversation(app, monkeypatch):  # noqa: F811
    sent: list = []
    real = app.services.ollama.chat

    def chat(msgs, **kw):
        sent.append(json.dumps(msgs))
        return real(msgs, **kw)
    monkeypatch.setattr(app.services.ollama, "chat", chat)
    assert app.phone.ask("why is the sky blue at noon, zebra-word?", "phone-a")["ok"]
    sent.clear()
    assert app.phone.ask("why is grass green?", "phone-b")["ok"]
    assert sent and "zebra-word" not in sent[0]
    sent.clear()
    assert app.phone.ask("why is grass green?", "phone-a")["ok"]
    assert sent and "zebra-word" in sent[0]                # its own earlier turn is still there
    assert len(app.chat_history) == 0


def test_phone_follow_up_cant_pick_up_the_pcs_pictures(app):  # noqa: F811
    from joeai import chat
    pics = [{"kind": "image", "name": "gran.jpg", "rel": "Inbox/gran.jpg"}]
    app.talk_pics = (pics, len(app.chat_history))          # a picture just dropped into Talk on the PC
    assert chat._recent_pics(app, "restore it") == pics    # the PC's next message means that picture
    called: list = []
    real = chat._recent_pics
    chat._recent_pics = lambda a, t: called.append(t) or real(a, t)
    try:
        app.phone.ask("can you restore it for me please?", "phone-a")
    finally:
        chat._recent_pics = real
    assert called == []


# --------------------------------------------------------------------------- #6 summarize: real address
def _no_read(monkeypatch):
    def boom(self, rel):
        raise AssertionError("the file was read before the address was checked")
    monkeypatch.setattr(mcp.Joe, "_shrink_source", boom)


def test_summarize_refuses_another_engine_on_another_computer(joe, monkeypatch):
    """Ollama's own address is this PC, but the chosen writing program is on the home network."""
    joe.s.ollama.engine = "openai"
    joe.s.ollama.engine_url = "http://192.168.1.50:8000"
    from joeai.services import ServiceManager
    assert ServiceManager(joe.s, log=lambda *_: None).ollama.base == "http://192.168.1.50:8000"
    _no_read(monkeypatch)
    calls = joe.fake.calls
    out = joe.call("joe_summarize", {"path": "Output/x.txt"})
    assert "isn't on this PC" in out and "nothing was sent" in out
    assert joe.fake.calls == calls


def test_summarize_refuses_ollama_on_another_computer(joe, monkeypatch):
    joe.s.ollama.url = "http://192.168.1.50:11434"
    _no_read(monkeypatch)
    assert "nothing was sent" in joe.call("joe_summarize", {"path": "Output/x.txt"})


def test_summarize_uses_ollama_on_this_pc(joe):
    out = joe.call("joe_summarize", {"path": "Output/x.txt"})
    assert "Output/x.txt" in out and joe.fake.calls >= 1


def test_summarize_uses_another_engine_on_this_pc(joe):
    """An OpenAI-style program on this PC is fine even when Ollama's address points elsewhere."""
    srv, url = _server()
    try:
        joe.s.ollama.engine = "llamacpp"
        joe.s.ollama.engine_url = url
        joe.s.ollama.text_model = "qwen3-14b"
        joe.s.ollama.url = "http://192.168.1.50:11434"     # not the one in use
        _H.last = None
        out = joe.call("joe_summarize", {"path": "Output/x.txt"})
        assert "nothing was sent" not in out and "Output/x.txt" in out
        assert _H.last and "hello from Output" in json.dumps(_H.last)
        assert joe.fake.calls == 0
    finally:
        srv.shutdown()
        srv.server_close()


def test_local_means_a_real_loopback_address():
    assert shrink.is_local("http://127.0.0.1:11434") and shrink.is_local("http://localhost:1234")
    assert shrink.is_local("http://[::1]:11434") and shrink.is_local("http://127.0.0.2:8080")
    assert not shrink.is_local("http://127.example.com:11434")     # a name that only starts with "127."
    assert not shrink.is_local("http://192.168.1.50:8000") and not shrink.is_local("https://api.example.com")


# --------------------------------------------------------------------------- #3 resume keeps FROM
TWO = ("TASK: Blurbs\nCHUNKS: 2 x 3\nFORMAT: name and one line\n"
       "TASK: Prices\nFROM: Blurbs\nCHUNKS: 2 x 3\nHEADER: Name,Price\nSAVE: p.csv")


def _stop_after_blurbs(app):  # noqa: F811
    """Run TWO, pressing Stop the moment the first task finishes; returns that task's item names."""
    real = app.log

    def log(line):
        real(line)
        if line.startswith("Finished 'Blurbs'"):
            app.stop.set()
    app.log = log
    assert app.enqueue(TWO)["ok"]
    app.thread.join(60)
    app.log = real
    last = json.loads((app.sb.meta / "last_run.json").read_text(encoding="utf-8"))
    assert last["missions"][0]["unfinished"] == ["Prices"]
    eng = Engine(app.settings, app.sb, log=lambda *_: None)
    m = parse(TWO)
    st = json.loads(eng._state_path(m.jobs[0]).read_text(encoding="utf-8"))
    assert st["status"] == "done" and len(st["titles"]) == 6
    return st["titles"]


def test_resume_hands_the_finished_tasks_items_over(app, monkeypatch):  # noqa: F811
    sent: list = []
    names = _stop_after_blurbs(app)
    real = app.services.ollama.chat

    def chat(msgs, **kw):
        sent.append(json.dumps(msgs))
        return real(msgs, **kw)
    monkeypatch.setattr(app.services.ollama, "chat", chat)
    r = app.resume("resume")
    assert r["ok"] and r["started"] == 1
    app.thread.join(60)
    rows = [s for s in sent if "CSV COLUMNS" in s]
    assert rows, "the dependent task never asked the model"
    assert all(n in rows[0] for n in names[:3]) and names[3] not in rows[0]
    assert any(names[3] in s for s in rows[1:])
    assert any("FROM 'Blurbs': 6 item(s) handed to 'Prices'" in ln for ln in app.logs)
    assert not any("writes on its own" in ln for ln in app.logs)
    done = json.loads(Engine(app.settings, app.sb, log=lambda *_: None)
                      ._state_path(parse(TWO).jobs[1]).read_text(encoding="utf-8"))
    assert done["status"] in ("done", "partial")           # (the pretend model's CSV rows come up short)


def test_resume_fails_the_task_when_the_finished_file_is_gone(app, monkeypatch):  # noqa: F811
    _stop_after_blurbs(app)
    eng = Engine(app.settings, app.sb, log=lambda *_: None)
    m = parse(TWO)
    st = json.loads(eng._state_path(m.jobs[0]).read_text(encoding="utf-8"))
    (app.sb.output / st["output"]).unlink()
    eng._state_path(m.jobs[0]).unlink()
    calls: list = []
    real = app.services.ollama.chat
    monkeypatch.setattr(app.services.ollama, "chat", lambda msgs, **kw: calls.append(1) or real(msgs, **kw))
    assert app.resume("resume")["ok"]
    app.thread.join(60)
    after = json.loads(eng._state_path(m.jobs[1]).read_text(encoding="utf-8"))
    assert after["status"] == "failed" and "FROM 'Blurbs'" in after["note"]
    assert calls == []                                     # it didn't write from nothing


def test_from_in_one_run_is_as_before(env):  # noqa: F811
    s, sb, fake = env
    states = Engine(s, sb, log=lambda *_: None).run_mission(parse(TWO))
    assert states[0].status == "done" and states[1].status in ("done", "partial")
    assert parse(TWO).finished == [] and parse(TWO).named("Blurbs").name == "Blurbs"


# --------------------------------------------------------------------------- #2 written, not counted
class _PowerCut(BaseException):
    """Joe's program ending on the spot: nothing after this line runs."""


LIST = "TASK: Mug names\nCHUNKS: 3 x 4\nFORMAT: name and one line\nSAVE: mugs.md"


def _cut_after_append(monkeypatch, at_part: int):
    """The power goes right after part `at_part` is in the file and before the state file counts it."""
    real = Engine._save_state

    def save(self, job, st):
        if st.parts_done == at_part and st.status == "running":
            raise _PowerCut()
        return real(self, job, st)
    monkeypatch.setattr(Engine, "_save_state", save)
    return real


def test_a_part_written_but_not_counted_isnt_there_twice(env, monkeypatch):  # noqa: F811
    s, sb, fake = env
    m = parse(LIST)
    real = _cut_after_append(monkeypatch, 2)
    with pytest.raises(_PowerCut):
        Engine(s, sb, log=lambda *_: None).run_mission(m)
    out = sb.output / "mugs.md"
    assert len(split_items(out.read_text(encoding="utf-8"))) == 8          # part 2 is in the file...
    eng = Engine(s, sb, log=lambda *_: None)
    saved = json.loads(eng._state_path(m.jobs[0]).read_text(encoding="utf-8"))
    assert saved["parts_done"] == 1 and saved["items"] == 4                # ...and the state file doesn't know
    monkeypatch.setattr(Engine, "_save_state", real)
    lines: list = []
    st = Engine(s, sb, log=lines.append).run_mission(parse(LIST))[0]
    items = split_items(out.read_text(encoding="utf-8"))
    assert st.status == "done" and st.items == 12
    assert len(items) == 12 and len({it.title for it in items}) == 12
    assert [it.title for it in items] == st.titles
    assert any("taken out so it isn't there twice" in ln for ln in lines)
    assert not list((sb.meta / "state").glob("*.pending"))


def test_text_added_by_hand_is_never_taken_out(env, monkeypatch):  # noqa: F811
    """The same cut, but the person then typed into the file: nothing is removed."""
    s, sb, fake = env
    real = _cut_after_append(monkeypatch, 2)
    with pytest.raises(_PowerCut):
        Engine(s, sb, log=lambda *_: None).run_mission(parse(LIST))
    monkeypatch.setattr(Engine, "_save_state", real)
    out = sb.output / "mugs.md"
    with open(out, "a", encoding="utf-8") as f:
        f.write("MY OWN NOTE\n")
    before = out.read_text(encoding="utf-8")
    Engine(s, sb, log=lambda *_: None).run_mission(parse(LIST))
    assert out.read_text(encoding="utf-8").startswith(before)


def test_a_normal_stop_and_resume_removes_nothing(env):  # noqa: F811
    s, sb, fake = env
    stop = threading.Event()

    def log(line):
        if "part 2/3" in line:
            stop.set()
    st = Engine(s, sb, log=log, stop=stop).run_mission(parse(LIST))[0]
    assert st.status == "stopped" and st.parts_done == 2
    assert not list((sb.meta / "state").glob("*.pending"))
    lines: list = []
    st = Engine(s, sb, log=lines.append).run_mission(parse(LIST))[0]
    assert st.status == "done" and st.items == 12
    assert len(split_items((sb.output / "mugs.md").read_text(encoding="utf-8"))) == 12
    assert not any("taken out" in ln for ln in lines)


# --------------------------------------------------------------------------- #1 old run wrapping up
ONE = "TASK: {name}  SAVE: {save}.md  CHUNKS: 1 x 2"


def _hold_at_wrap_up(app, monkeypatch):  # noqa: F811
    """Start a run and hold it just after its loop ends (it no longer takes work), before its last steps."""
    at, go = threading.Event(), threading.Event()
    real = app._write_last_run

    def write():
        if threading.current_thread().name == "joe-run" and app.accepting is False and not at.is_set():
            at.set()
            assert go.wait(30)
        return real()
    monkeypatch.setattr(app, "_write_last_run", write)
    assert app.enqueue(ONE.format(name="First", save="first"))["ok"]
    assert at.wait(60)
    return app.thread, go


def test_waiting_for_the_old_run_doesnt_hold_its_lock(app, monkeypatch):  # noqa: F811
    old, go = _hold_at_wrap_up(app, monkeypatch)
    waited: dict = {}
    real = old.join

    def join(timeout=None):                                # enqueue's wait: now let the old run go on
        go.set()
        real(5)
        waited["alive"] = old.is_alive()
    old.join = join
    r = app.enqueue(ONE.format(name="Second", save="second"))
    assert waited == {"alive": False}                      # it could finish (its last steps need the lock)
    assert r == {"ok": True, "queued": 0}
    app.thread.join(60)
    assert app.thread is not old and (app.sb.output / "second.md").exists()


def test_an_old_run_wrapping_up_late_leaves_the_new_queue_alone(app, monkeypatch):  # noqa: F811
    old, go = _hold_at_wrap_up(app, monkeypatch)
    old.join = lambda timeout=None: None                   # the 180 s wait, over at once: it's still wrapping up
    started = threading.Event()
    monkeypatch.setattr(app, "_work", lambda *a: started.wait(30))     # the new run, not yet at its first step
    finished = app.finished["n"]
    r = app.enqueue(ONE.format(name="Second", save="second"))
    assert r["ok"] and [e["label"] for _, _, e in app.queue] == [app.run_log[0]["label"]]
    new = app.thread
    assert new is not old and old.is_alive()
    go.set()                                               # the old run's last steps happen now
    threading.Thread.join(old, 30)
    assert not old.is_alive()
    assert len(app.queue) == 1 and "Second" in app.queue[0][0]      # still waiting for the new run
    assert app.finished["n"] == finished                   # and the old run didn't announce the new one done
    started.set()
    new.join(30)
