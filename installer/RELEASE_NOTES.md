## What's new in 2.3.2

Fixes from an outside review of 2.3.1. Each one has a test that fails on 2.3.1.

- **A portable Joe no longer carries your writing program's key.** Making a portable copy now blanks every
  key Joe keeps in the vault, including the one for a password-protected writing program.
- **Two missions queued in the same second both stay.** Before, the second one could replace the first
  while both said they were queued.
- **Connected apps are told when a mission was refused.** A bigger AI using Joe now sees a refusal as an
  error instead of a success.
- **Each phone has its own conversation.** A paired phone no longer sees what was said or attached on the PC.
- **Summarize checks the writing program actually in use.** It refuses when that program is on another
  computer, so the file really never leaves your PC.
- **RESUME keeps FROM: items.** A task that takes its list from a task finished before the stop now gets
  that list. If the saved list is gone, the task stops with a clear note instead of making things up.
- **A part isn't written twice after a crash.** If Joe stopped right after writing a part, resuming no
  longer adds that part again.
- **Starting a mission while a run is wrapping up no longer loses it.**

## What's new in 2.3.1

- **The UPDATE button works on more PCs.** When Python's own secure connection to GitHub fails (an
  out-of-date certificate list, or antivirus or a firewall cutting the connection off), Joe now tries the
  computer's own curl and then, on Windows, PowerShell, which use Windows' certificates like a browser.
  The download is still checked against the signed checksum list exactly as before.
- **Updating from 2.2.0 or 2.3.0:** if the button still can't reach GitHub, download the installer for
  your computer from this page and run it: it installs over your old Joe and keeps your settings and work.

## What's new in 2.3

- **Better pictures from the same words.** Every picture style was checked against the models it runs on
  and retested side by side with 2.2 (same words, same seed). The look of a picture now follows what you
  asked for: a fox gets the wildlife look, a castle at sunset the landscape look, a flat lay of products the
  overhead look; a medium word wins ("a castle, photo" is a photo, "watercolor of a dragon" a watercolor);
  the look picks the lens and background instead of fighting the writer over them. The prompt writer is
  told which model will draw (short tags for anime models, a fuller sentence for FLUX.2), and a big
  picture (a 1920x1080 wallpaper) is drawn at the size the model knows and then enlarged, so it no longer
  comes out with doubled heads or stretched rooms.
- **Your own picture models work better out of the box.** A Turbo, Lightning, Hyper or LCM model gets
  its few steps and low prompt strength by itself; Pony and Illustrious models get their own quality words
  and settings. Your style words are never changed.
- **FLUX.2 still helps with the hard ones.** If you pick a model in Setup > Workflows, Joe still uses
  FLUX.2 [klein] (when it's installed) for words in a picture, groups of people, two different animals,
  neon streets and a story's pages, and the log says so. Tick "Always use my chosen model" to turn that off.
- **Changed: the Pictures row of FINE-TUNING only fills in.** A style that has its own value (prompt
  strength, sampler, detail pass) keeps it; the Pictures row is used where a style has none. Set a value on
  the style itself to change it for that style.
- **Kids' pictures:** "for my 6-year-old", "a 2nd grade class" and the like get kid-safe words and checks;
  an adult's age ("a 45 year old man") no longer does.
- **Animate a photo follows Setup > Quality and speed > Video** (Turbo when Video uses it) and keeps the
  same faces and framing from start to end. **Music** takes its tempo, key and beat from your words ("slow",
  "sad", "a waltz", "140 bpm") instead of always 110 BPM in C major.
- **Steadier answers for exact jobs** (proofreading, translating, letters, summaries, minutes, dates) and longer jobs no longer run
  out of room in the writing model.

- **Joe-AiGent, the agent** (Tools > OPEN JOE-AIGENT). Give Joe a whole job and go to bed: he makes a plan,
  does it step by step with Joe's own tools, ticks each point off, checks his own work, and leaves a report
  of what is done, what isn't and why. New: he can **write small Python programs and prove they work**. The
  test is written first; the code is run only in a sealed box (its own empty folder, no network, no other
  programs, time and memory limits); code that passes is kept with its test, code that never passes is set
  aside and marked; working code may be improved, and a change is kept only if every test still passes.
  `Code/ASK A BIGGER AI.md` is a ready message to have a bigger AI check it. Every risky ability is off until
  you have read its screen and said yes. The box is a strong fence, not a vault: the guide says exactly what
  it does and doesn't stop.
- **Wake word** (Setup > Voice and Talk, off unless you tick it): with the open mic, say "Hey Joe" from any
  screen and Joe comes to Talk to answer. Anything else he hears is dropped at once and never leaves the PC.
- **Wikipedia is the search source that's on out of the box.** Ollama's web search went paid, so it is no
  longer first: it is in the list, unticked, with the others. Tick what you want and move it up or down. A
  list you already saved is left as it is.
- **Big pictures no longer slow the picture lists down.** The picture strip on Home and the Files list show
  small preview copies (wallpaper-size pictures used to load in full before any showed). The BIG WINDOW has
  big arrows at the left and right edges (or the left and right arrow keys): opened from the picture strip
  they step through every picture of that run, opened from Files through that folder.
- **Hide personal details: blank out the pictures in a Word file.** Joe can't read words inside a picture (a
  signature, a logo, a scanned page). Tick "Blank out the pictures inside Word files" and every picture in
  the cleaned copy becomes a blank grey box.
- **Picture styles.** Anime and Manga now use the leave-out list Animagine's makers publish, at prompt
  strength 6 with a gentler detail pass. Mascot leans harder on the mascot look. Watercolor no longer adds
  trigger words that were never checked against a real add-on. A "product shot" whose subject is a person
  uses the Photo style (the product look made faces waxy); write `STYLE: product` to keep the product look.
- **Talk with a file attached:** when Joe's model asks to look something up, only words you typed can go
  into the search, never words from the file.
- **Search add-ons are marked:** an add-on's source reads "<its name> (add-on)" in the list and in "Found
  with ...", so it can't pass for one of Joe's own.

- **Tools page: find things faster.** The tools now sit in six closed boxes named for what you want to do
  (Write and edit, Read and understand, Files and spreadsheets, Pictures, Video, Sound and voice); click a
  box to open it. A **Find a tool** box searches names, descriptions and examples as you type. Click the
  star on a tool to keep it in **Favorites** at the top, and **Used lately** shows the last few you ran.
  Drop files on the page and the tools that can use them are listed first.
- **Setup: a shorter menu.** The everyday pages come first (Start here, Look and sound, Voice and Talk,
  Quality and speed, Night shift and alerts, Folders and filing, Privacy and internet); the rest are under
  **Advanced settings**. No setting was removed or changed, only moved, and the find box still knows the
  old page names (type "General" or "System check"). START OVER has its own box on This PC and backup,
  asks first, and keeps your starred tools.
- **Good sites no longer fail over an old Windows certificate.** Windows keeps out-of-date certificates
  forever, and one of them could make Joe refuse a perfectly good site (Wikipedia lookups "couldn't be
  reached" on a real PC). Joe now skips out-of-date certificates when he reads Windows' list (he never
  changes the list itself), and every connection is still fully checked. When a site doesn't answer, Joe
  says why in plain words (a certificate this PC didn't accept, a connection cut off, too slow, no
  internet), **System check** has a **SECURE** line, and DuckDuckGo gets one more try when it drops a
  connection. The guide explains what to do: "Secure connections".
- **Ollama's web search is no longer free, and Joe says so.** Since late October 2026 Ollama asks for paid
  usage credits for web search. Joe used to report "an error (402)"; now he says "Ollama now asks for paid
  usage credits for web search" and moves on to your next source. Setup and the guide no longer call the key
  free. Wikipedia and DuckDuckGo's answer box stay free; your own SearXNG is the free way to search everything.
- **Three ways to search the whole web again.** (1) **Your own SearXNG, with Joe's help**: Setup makes
  the folder and settings file SearXNG needs and shows the one command that starts it (you install Docker
  Desktop yourself); **CHECK MY SEARXNG** says what is wrong in plain words. (2) **LangSearch**, a new
  search source with its own key (a no-cost plan with a usage limit in November 2026). (3) **Your own
  search source**: type any search service's address and where its results are. All three are off until
  you tick them; what Joe asks out of the box is unchanged.
- **Talk looks facts up instead of remembering them.** With online lookups on, a question of fact ("what
  colour are Kubota tractors?") is searched before Joe answers; sums, chat, and questions about you or
  your files are not. When he has to answer from the model's memory, he says so.
- **Talk: quicker, and better at looking things up.** Joe now searches with a few search words instead
  of your whole spoken sentence (which found the wrong things), may search once more when the first
  results don't answer, searches again when you put him right or spell a word out ("C-A-L-H-O-U-N"),
  and never says he looked when he didn't. System check no longer offers a Talk model that thinks for
  seconds before every answer, and says so if yours does. The open mic no longer ends your turn while
  you're still talking (the softer half of a sentence, or anything said right after Joe spoke, could be
  taken for silence). New: **Wait before Joe answers** (Setup > Voice and Talk: how much quiet is allowed
  inside your question; 0.85 seconds as before unless you change it), and the Talk screen shows which
  microphone Joe is listening through.
- **Daily restart** (Setup > Night shift and alerts): a Joe left running closes and opens again once a day (6am unless
  you pick another time), to free memory, the graphics card and the voice programs. Never in the
  middle of a job: he waits until it's done, and the queue, missions on hold and the night shift carry on.
- **Setup > Workflows shows each look's words**: every picture style's looks (Portrait, Landscape...)
  now show the words Joe adds and leaves out for them, filled in, with EDIT, like the style's own words.
- **Tidier Output: one folder per mission.** New work goes into a folder with the date in front
  ("2026-11-10 Showcase video") with every task of that mission inside. A piece of writing gets its
  own folder with its Word, PDF and other copies. Running a task again puts the new one beside the
  old one as "v2", "v3" (never over it), even on another day. Setup > Folders and filing > HOW JOE FILES HIS
  WORK: by date (new), by project, or flat like before. Nothing you already have moves.
- **TIDY MY OUTPUT** (same place): sorts what's already in Output the same way, once. It only moves
  things (nothing is deleted or written over), shows you the list first, and UNDO puts it all back.
  Morning reports, resume, the Files tab, Joe Phone and the connector follow the moved files.
- **Projects** (Files F7 > PROJECTS, or J): group missions into a project, with an About text Joe
  reads when he writes for it, your own notes, a "what's left" list, and every file of its missions
  in one place. A plan with a PROJECT: line joins its project by itself.
- **Safer downloads of programs Joe runs:** uv (for the voice add-ons) and whisper.cpp now come from
  one known release each and are checked byte for byte (SHA-256) before Joe unpacks them; a download
  that doesn't match is thrown away. This also fixes whisper.cpp on Windows: its newest releases no
  longer carry the Windows download Joe asked for.
- **FFmpeg only reads files on your computer:** every picture, video and sound tool now tells FFmpeg
  not to follow web addresses or other places named inside someone else's media file.
- **Key vault:** your keys and passwords (web-search key, connector password, a writing program's key,
  the phone-ping topic) now live in the computer's own protected store instead of the plain settings
  file: Windows' DPAPI, the Mac Keychain, or the Linux keyring (when there isn't one, the settings file
  is kept readable by your account only, and Setup > Privacy and internet says so). They move over by themselves
  on the first start, and none is ever lost. Backups with "include keys" and Portable Joe work as before.
- **Memory (off until you turn it on):** say "remember that I like short captions" and Joe keeps it
  as a note. Setup > Memory lists every note to edit or delete ("forget that ..." works too). Notes stay
  on this computer only, Joe Phone and connected AI apps can't see them unless you allow it, and a
  settings backup leaves them out unless you tick "Include memory". Joe uses them in Talk and when he
  plans on Home, where they show up in the plan's RULES before anything runs.
- **Recurring missions:** start a request with when ("every Sunday night, make next week's meal plan")
  and press REPEAT under the plan. It runs with the night shift on those nights; Setup > Night shift and alerts >
  RECURRING MISSIONS lists them to pause or delete.
- **Clearer morning reports when a long job fails or stops:** a new "What went wrong, in plain words"
  part says for each one how far it got and how long it ran, what happened (the writing or picture
  program wasn't answering, the graphics card ran out of memory, a file was open in Excel, the drive was
  full...), that what's done is kept, and what to do next. Missions left for the next night say plainly
  that nothing was lost and how to run them sooner.
- **Recipe scaling and swaps** in the Budget meal planner: add a recipe (or paste it in the box) and
  say "double it", "half", "for 10 people", "no eggs" or "out of buttermilk". Joe scales every amount
  himself in kitchen numbers (1 1/2 cups, 3/4 tsp) and lists swaps from his own table of common kitchen
  substitutions, saying when a swap changes the dish. No AI guessing, so it's instant.
- **For low vision and screen readers** (Setup > Look and sound): two high contrast themes (dark and
  light), a Large text setting that grows every button and box, screen-reader announcements while Joe
  works (progress, finished and failed jobs; failures as an alert), and voice commands in Talk to move
  through a list or the morning report: "read the third one", "next", "go back", "skip to the CHECK
  items", "how many are there?". See ACCESSIBILITY.md for what works and what doesn't yet.
- **Quicker Talk:** when the Talk model is blank (so the big writing model answers, 10-20 seconds),
  Setup > Start here offers a small model you already have, or a small one to download.
- **Online lookups, more than one search source:** Setup > Privacy and internet > ONLINE LOOKUPS now
  lists where Joe searches, in your order (tick, untick, UP, DOWN). Out of the box it's Wikipedia (see
  above). When the first source can't answer,
  Joe tries the next and tells you which one answered and why ("Found with Wikipedia, because Ollama
  web search didn't answer (the key was refused)"), under the reply and in Talk out loud; it used to
  fall back without a word. A source that fails rests for a few minutes, a task makes 10 searches at
  most (Searches per task), and TEST A SEARCH checks each source on its own.
  New sources, each off until you tick it: **DuckDuckGo Instant Answers** (DuckDuckGo's official free
  answer box; short summaries only, not a list of pages) and **Your own SearXNG** (type its address).
  **Let RESEARCH tasks read whole result pages** (off until you turn it on) reads the top two pages a
  search found instead of only their short snippets; with the Ollama key, Ollama's web fetch reads them,
  and without it Joe's own careful page reader does (text only, never this PC or the home network,
  size and time limits, no scripts).
  **Search add-ons:** an add-on can now bring a search source (a small program that gets only the
  search words, runs with a time limit, without Joe's keys or files, and in its own Python environment
  when it needs packages). Before you turn one on, Joe says plainly that it sees your search words and
  that Joe's makers don't control it; then it waits, unticked, in the search list. See docs/ADDONS.md.
  Agents search through the same list, and an agent run that reads e-mail never looks anything up.

## What's new in 2.2

- **Joe has a face in Talk (F4):** the Joe character stands beside the chat. He listens while the
  mic is open, thinks while he works out an answer, his mouth follows his voice as he talks, he
  smiles when a run is done, looks worried when something failed and gets sleepy during the night
  shift and the screen saver. Setup > Voice & Talk > "Joe's face in Talk": On, Still (no blinking
  or moving mouth; also used when your computer is set to reduce motion) or Off.
- **Nine everyday paperwork tools** on the Tools tab (or just ask on Home). Your files are only read,
  never changed, and everything stays on your computer:
  - **PDF toolkit:** join, split, pick or reorder pages, turn pages, make a PDF smaller, and fill in
    PDF forms. Uses qpdf, a small free program that System check installs for you.
  - **Explain this letter:** a bill, lease or benefits letter in plain words, with every deadline and
    the days left, scam warnings and a polite reply to fill in.
  - **Hide personal details:** names, addresses and account numbers replaced in a copy you can share.
  - **Meeting minutes:** a recording or transcript into decisions, to-dos (who, by when) and a summary.
  - **Bank statement to budget:** where your money went, your regular payments and their price rises.
  - **Resume tailor:** a resume matched to a job posting, plus a cover letter. Nothing invented.
  - **Mail merge:** one letter and a spreadsheet into a personal letter for everyone on the list.
  - **Picture descriptions (alt text):** short descriptions for screen readers and shop listings.
  - **Duplicate photo finder:** copies grouped with the best one to keep. Nothing is deleted.
- **Safer add-on tools:** words filled into an add-on's program can't start with "/" or "@" either
  (some programs read those as a switch or as "read this file").
- **Linux is back:** 2.1.5 went out without its Linux files; the Linux build is fixed and this
  release has them again.

## What's new in 2.1.4

- **UPDATE works on PCs with an out-of-date certificate list:** when Joe's own Python can't make
  a secure connection to GitHub, he now checks and downloads with the computer's own curl
  instead (still a secure connection, and the checksum and signature are checked as always).
- **If UPDATE doesn't work on an older Joe** (it says it couldn't make a secure connection, or
  nothing happens after YES): download the installer from this page and open it. Your files and
  settings are kept, and UPDATE works from then on.

## What's new in 2.1.3

A safety update from an outside review of Joe's code. Please update.

- **Finished copies stay inside Joe's folder:** a Word, PDF, e-book or web-page copy can no longer
  pull in a file from somewhere else on your PC, and can't carry script. Pictures Joe made still
  land on their pages.
- **Joe's window keeps its key to itself:** other programs and other accounts on the PC can no
  longer pick it up from Joe's page, and other web pages can't put Joe's window inside theirs.
- **Private stays private:** a plan (from another AI app, the phone or a pasted answer) can't use
  Joe's own private folders, like your chats, as its INPUT.
- **Joe Phone:** RUN IT only runs the plan Joe showed you, and REMOVE always sticks.
- **Restoring a backup** never points Joe's AI programs at another computer and never turns Joe
  Phone on; Joe's log says what he left as it was.
- **Fixes:** a ComfyUI start line with a path in its options works; a tiny spreadsheet that
  unpacks to gigabytes is refused; a tool's results always go in Output; one failed background
  chore no longer stops the others.

## What's new in 2.1.2

- **Stop keeps your waiting work:** missions still in line are kept ON HOLD, with RUN THEM and
  CLEAR buttons, instead of being thrown away.
- **Better pictures:** pixel art comes out as real crisp pixels; groups of people, riders, neon
  cities and a story's pictures use FLUX.2 klein when it's installed (different faces, characters
  that stay the same from page to page, signs with real letters).
- **Picture books with pictures:** ask for "a picture book about..." and Joe writes it, makes one
  picture per page and puts each on its page in the PDF.
- **Fine-tuning in Setup > Workflows:** prompt strength, style add-on strength, detail pass,
  sampler and versions per picture style; prompt strength and motion for video.
- **Joe recommends better models** that suit your graphics card, in the log and at the top of
  System check (including his pick for writing), and never downloads without your OK.
- **In Files:** MORE LIKE THIS (same layout, change a few words) and WHY DOES THIS LOOK WRONG?
- **Tools:** Make bigger all around, remove background "main subject only", quick character
  turnaround, gentler AI photo repair with a darkroom finish, social graphics without a photo,
  edits kept at your photo's size, proofreading that leaves names and web addresses alone, and a
  meal plan that stays under budget.
- **Fixes:** writing parts keep their own titles and lengths; time estimates match real cards.

## What's new in 2.1.1

- **Faster, complete lists on High quality:** when the model spends all its room thinking and
  writes nothing, Joe writes the rest of that task without thinking first (100 dad jokes: 19
  minutes and 70 jokes before, under 2 minutes and all 100 now).
- **Lists come out the full size you asked for:** if repeats were dropped or a part ran out of
  tries, Joe writes the missing items at the end.
- **The bottom bar shows the right model** after a run, instead of the one the last run used.

## What's new in 2.1

- **20 new tools (48 in all):** Summarize, Rewrite or change the tone, Brainstorm, Study helper,
  Explain or review my code, Ask my spreadsheet, Sort and rename my files, Dates and to-dos to my
  calendar, Budget meal planner, Get found by AI search, Clean up a recording, Cut out ums and
  pauses, Privacy blur, Social graphics and flyers, Dub or voice-over a video, Add B-roll to a
  talking video, Find a book to read aloud, Hear it in a loved one's voice and more.
- **Night shift "Stop by" time:** Joe finishes the job he's on, saves the rest for the next night
  and tells you in the morning report. Type the time any everyday way (7am, 7:30 pm, 0700).
- **Reminders and lists to your phone,** by voice or the Home box, even with the PC off.
- **Watch folders:** drop a file in and the tool you picked runs by itself.
- **Three writing models for your graphics card:** Joe's pick (Gemma or Llama), an alternative
  (Qwen) and one with little to no filtering. Or type any model's name in Setup > Writing.
- **More writing programs:** LM Studio, llama.cpp, LocalAI or any OpenAI-compatible program
  (Jan, KoboldCpp, vLLM), each explained in Setup > Writing.
- **Connects to more apps** (Claude Desktop, Cursor, LM Studio, VS Code, Gemini) the apps' own
  way, and System check spots a connection that needs fixing.
- **Fixes:** plans keep what you asked for even with small models, phone pings work on PCs
  with old certificates, social graphics keep every line of words.

## Meet Joe

Joe does the grunt work on your own computer while you sleep. Tell him what you need in plain
words, check his plan, press RUN IT, and in the morning the drafts are waiting with a short report.

- **Writing:** long lists, whole documents section by section, spreadsheets, code drafts, and
  Word, PDF or EPUB copies. He checks his own work and marks anything unsure with [CHECK].
- **Pictures and short videos** (with ComfyUI): 21 styles, his own image prompts, every picture
  labelled AI-GENERATED.
- **58 ready-made tools:** transcribe, read aloud, proofread, translate, photo tools, OCR,
  photo restore and more.
- **Talk to him** (optional): he listens, answers out loud and drafts the night's plan.
- **Works with bigger AIs:** ASK A BIGGER AI for any chatbot, or connect him to Claude Desktop,
  ChatGPT desktop and other apps as an MCP connector. No keys, no accounts.
- **Looks after himself:** finds Ollama, ComfyUI and your models, asks before installing
  anything, offers three writing models that fit your graphics card (recommended, an
  alternative, and one with little to no filtering), and picks up where he left off.

**Joe is free, open source (GPL-3.0) and fully transparent, and will always remain that way.**
No ads, no upgrades, no donations. Every line of code is in this repository: check it yourself,
or have an AI check it for you.

Joe is in beta: please [open an issue](https://github.com/sirgijoe/joe-ai/issues/new/choose)
if something breaks. Setup and model downloads need the internet; see the README for exactly
when Joe goes online.

[Code signing policy](https://github.com/sirgijoe/joe-ai/blob/main/CODE_SIGNING.md)

## Installing
