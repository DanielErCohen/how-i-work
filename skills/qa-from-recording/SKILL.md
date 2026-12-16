---
name: qa-from-recording
description: Turn a QA pass on your own app (a screen recording or screenshots, plus your spoken or written notes) into one decision page of issues. Reads the frames, matches them to your notes, asks you questions where a note and the recording disagree, finds further design, UX and bug issues you did not mention, and builds an HTML page where each issue shows today's screen next to two or three drawn options, one recommended, the strongest counter, Confirm / Not now / Drop it and a comment box. After a few rounds of comments, confirmed issues are filed through the distill-to-gh-issue skill. Use when you share a recording or screenshots with QA notes, or say "QA pass" or "go through this build". Nothing goes to GitHub until you confirm on the page.
---

# QA from a recording

The output is one page per QA pass: the issues found, each with today's screen and two or three better options drawn in the app's own design system, ready for you to pick and confirm. A finished sample page for an invented app is in `example/index.html` (open it in a browser); `example/notes.md` holds the notes it was built from.

Tools needed: Claude Code, `ffmpeg` and `ffprobe`, `python3`, `git`. Optional: `whisper` or `whisper-cli` (transcribing a narrated recording), Playwright (a browser check of the page), and `gh`, signed in (filing issues).

## Inputs
- The user names the app. Look it up in `apps.md` in this folder (copy `apps.example.md` to `apps.md` the first time): repo, run folder, design system, issue rules.
- An app that is not in the table: if its repository is on the computer, find the colour and font files yourself, propose the row, show it and add it to `apps.md` after the user's yes. If the repository is not on the computer, the skill still runs from the recording. Read the colours and fonts off the frames, start each technical fix with "Not checked against the code." so the page says so, and ask for the repo name only when the user wants to file issues.
- Recordings (.mp4 or .mov), screenshots and notes. The notes are a transcript, a dictation file or text in chat. Dictation carries transcription errors in names; check them against the app's screens and code.
- Narrated recording with no transcript: Claude cannot hear the audio. Check `which whisper whisper-cli`. If one exists, extract the audio with `ffmpeg -i <recording> -vn -ac 1 -ar 16000 <run>/raw/audio.wav` and transcribe it (`whisper <run>/raw/audio.wav --output_format txt`, or `whisper-cli -m <model file> -f <run>/raw/audio.wav -otxt`). If neither exists, ask the user to paste typed or dictated notes, and mention in one line that installing whisper would let the skill transcribe next time. Do not guess what was said.
- Work out the build from Settings, the test-distribution page or the store page if it shows in the recording; otherwise ask in the same message as any other question.

## Where the run lives
- One run folder per pass: `~/qa-runs/<app>/<yyyy-mm-dd>-<label>/`, where `<label>` is the build or what was tested. Claude creates it at the start with `raw/` (the notes as given), `shots/` (only the evidence frames the page shows) and `page/` (the decision page). `evidence.md` and `README.md` sit beside them.
- The recordings and the full frame cut stay out of git: frames go in a scratch folder, recordings stay where the user put them, and `README.md` says where that is.
- Before any frame goes into a repo, grey out emails, account names, payment details, browser history and one-time codes.

## The loop

### 1. Cut frames
Run `scripts/cut-frames.sh <recording> <scratch-dir> <tag> [frames-per-second]` once per recording (`r1`, `r2`). By default it cuts one frame per second at half size, named by second (`r1-t0004.jpg` is recording 1 at 0:04), and prints the busy windows where the screen changed a lot. It first deletes that tag's earlier frames in the folder. Never use single-frame `-ss` seeks; on some phone video files they land on the wrong moment. For a recording longer than about 5 minutes or with fast switches, cut the whole recording again at 2 frames per second into a second folder (`scripts/cut-frames.sh <recording> <scratch-dir-2> <tag> 2`). Those frames are named `r1-t0004-0.jpg` and `r1-t0004-1.jpg` (4.0 s and 4.5 s).

### 2. Read the frames with small fast models
Subagents running a small fast model (Haiku is one) read the frames; the lead does not open them in bulk. At most four readers at once, about 40 frames each, the rest queued. Brief each reader with the frames folder and file range, the app, and these asks:
- (a) A timeline: timestamp, screen, what the user does.
- (b) For each of the user's notes (paste them, numbered), the timestamp range where it happens.
- (c) Issues the user did not mention: layout breaks, cut-off or overlapping text, uneven spacing, type or colour off the design system, confusing copy, dead ends, slow or blank states, flashes, wrong data, anything that looks like a bug. One line each, with its timestamp.
- (d) If the frames show another app, say so in one line and stop.
Readers' timestamps can be 2 to 4 seconds off: use their output for the timeline and the note mapping only.

### 3. Ask before you build
Match what the readers found against the notes, then ask the user your questions before you design anything. Ask when:
- a note and the recording disagree (the note says the button is blue, the frames show grey);
- a note is ambiguous (it could mean two screens, two states or two builds);
- a reader's finding looks like a choice the user made on purpose;
- the notes mention something the recording does not show and you cannot place it in the code.
Put all the questions in one message, numbered, each with your best guess so a one-word answer settles it. Do not build the page on a guess. If nothing needs asking, say so in one line and go on. Record the questions and answers in `evidence.md`.

### 4. Pick evidence frames
For each issue that needs a picture, a reader pass gets the target state in words and a file range, reads one file per call, and returns the file that shows it. Then a caption check: a second pass confirms each chosen frame shows what its caption says and flags personal data. Copy the confirmed frames into `shots/` with short names (`welcome.jpg`).

### 5. Distill the issues
- Read the app before claiming what it does: the screen spec or the code on the default branch for any behaviour an issue rests on. A reader's finding you cannot see in a frame or in the code does not become an issue.
- One issue per problem. Merge notes about the same problem; split a note that holds two.
- A bug seen in the recording gets its frame. A bug the user describes that the recording does not show becomes an issue without a picture, and its problem text says so.
- Open each problem with the plain sentence. Jargon belongs in the technical box.
- Group by area (Onboarding, Settings, the screen name), areas in the order the user meets them, small findings last.
- Mark each issue `src: "you"` (the notes) or `src: "found"` (the recording), and `later: 1` when it is low value for its cost.
- Check each against open issues: `gh issue list -R <repo> --search "<words>" --state open`. A duplicate gets `dup: "<url>"` instead of a draft.
- Write `evidence.md`: each issue, its source note or "found", its frames with timestamps, its next step.

### 6. Design the options, then draw them
- A visual issue gets two or three options, A, B, C. Each changes the approach, so B is more than a bigger A. One is closest to today. Exactly one has `rec: true`. Read the app's design system and screen spec (paths in `apps.md`) before drawing. Before a big redesign option, look at how the leading apps in the category solve it.
- Draw each option as a phone in `mocks.js` (see `template/mocks.example.js`), with the app's tokens and fonts in `page/mock-app.css`. A multi-step flow gets one phone per step. A pure behaviour fix may be text only: `m: []` and a clear `line`.
- A bug or technical problem gets one to three fixes as text-only options, and the recommended fix is stated twice in the `fix` field: `fix.plain` in simple English a non-engineer follows, and `fix.tech` for the engineer, saying what in the code needs to change (file and line, function, the condition or value), written after reading the code. The technical fix is a lead for the engineer, who decides the how. Never state it from the frames alone. A bug seen in the recording gets the pair too.
- Check a bug's story with numbers before you write it: the stated cause must produce the stated symptom, with clock times in the plain text, and the test in `fix.tech` must fail on today's code. Every drawn option for the issue must be covered by the stated fix or consistent with it.
- Each issue carries the strongest counter: the best reason not to do it, or not now.
- Each issue carries a draft for `distill-to-gh-issue`. The QA draft carries Summary, Problem, Desired behavior, and for a bug Steps to reproduce and Actual versus expected, a `file:line` pointer or "not found in the code", and a success check (one line). `distill-to-gh-issue` adds Out of scope, Open questions and its risk table when it files. The draft cites the build, the date and the evidence frame with its recording and second (or says the recording does not show it). Desired behavior describes the chosen option only, which is the recommended one until the user picks. The other options and the counter stay on the page. Add the app's extra rules from `apps.md`.

### 7. Build the page
- Copy `template/index.html`, `template/mock-base.css` and `template/mock-app.css` into `page/` (the last is a stub: fill in the app's colour and font variables, using `example/mock-app.css` as a filled-in model). Write `page/issues.js` in the shape of `template/issues.example.js` and `page/mocks.js`, and copy `shots/` into `page/shots/` (a shot is named without `.jpg` in `issues.js`).
- `static: true` in `QA` is for a copy hosted on a static site with no save server: answers then stay in the browser and leave through "Download answers".
- The intro, at most four bullets: how many issues, how many from the notes and how many found, the build and date, and any fact that changes how the list reads.
- Copy rules: plain verbs, titles as the change in sentence case ("Ask one privacy question at a time"), the problem in the user's terms, no internal IDs. Option names are short and concrete ("Evening sky"). A caption on a today picture says what the picture shows, and its counts match the drawing.
- Serve it with `scripts/serve.py --dir <run>/page --port <free port from 8890>`, detached with nohup. It binds to `127.0.0.1`. To open it from another device, bind to that device's reachable address yourself with `--bind <ip>` and open the page on that address; the server has no login, so use a private network only.
- When Playwright is installed, check the page with it before handing over, at 1280 px and 390 px: no page errors, every image loads, every mock renders, the nav lists every issue, the counter reads "0 of N answered". Fix before you hand over. Without Playwright, say in the hand-over that the page was not browser-checked.
- When the user wants a file instead of a link, `scripts/bundle.py <run>/page <out>.html` makes one self-contained HTML file; answers there save in the browser and leave through "Download answers".

### 8. Hand over, then 2 to 3 rounds
- Report in three lines: the link, the counts (from notes, found), and the one issue that most deserves attention.
- The answers land in `page/answers.json` (or a `<run-id>-answers.json` the user downloaded). Skip its `rev` and `savedAt` keys; each other key is an issue id with `choice`, `status` (`confirmed`, `later`, `drop`) and `comment`. Only `confirmed` is a go, and a comment can change the option chosen, so read both.
- A comment with no status is an instruction: apply it, rebuild that issue on the page, and say what changed. Two to three rounds of comments, changes and a second look are normal before anything is filed. Stop the rounds when every issue is confirmed, parked or dropped.
- "Not now" goes to `evidence.md` as parked.

### 9. File the confirmed issues
- Before filing, run `gh repo view` in the current folder and check that it names the same repo as the app's row in `apps.md`. If it does not, stop and say so. With no local clone of the repo, the user clones it first or files by hand from the drafts.
- The page's Confirm decides the content of each issue: the chosen option and the user's comment. File through the `distill-to-gh-issue` skill that sits beside this one. Run it from inside the app's repository folder, because it resolves the repo from the current folder. It reads the code, writes the spec and asks what the item leaves open, and it still asks for one final yes per issue before it files.
- `distill-to-gh-issue` reads `config.local.md`, which lists the excluded organisations, repos and handles. The first time, copy its `config.example.md` to `config.local.md` and fill it in. Stay inside it.
- Use a `qa` label only when the repo has one (`gh label list`).
- A confirmed duplicate is not filed. Give the user the open issue's link.
- `gh` cannot upload images. The issue text describes the chosen option in words and names the evidence frame (recording and second). The pictures stay in the run folder and in the single-file page from `scripts/bundle.py`, which the user can attach to the issue or share.
- Set `done` on each filed or dropped issue so the page lists it under "Filed".
- Write the run's `README.md`: what was recorded, the counts, the link, how to read the answers, and a table of issue, area, source, chosen option, and the filed issue or "dropped".
- Stop the server when the user is done with the page.

## Checks before handing over
- Every issue has at least two options and exactly one recommended, or a `dup` link.
- Every bug or technical issue has its fix stated in plain English and technically, and its options match that fix.
- Every "Today" picture shows what its caption says, agrees with the problem text and the notes, and carries no personal data. Check each issue one by one, and compare counts, rows and moments.
- Every draft cites the build, the date and its evidence frame, and its desired behavior describes the chosen option only.
- Every behaviour claim traces to a frame or to the code.
- Duplicates of open issues are marked.
- Questions that a note or frame raised were asked, and the answers are in `evidence.md`.
