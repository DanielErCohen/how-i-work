# QA from a recording

A Claude Code skill that turns a screen recording and your spoken notes about your own app into one page of issues, each with today's screen, two or three drawn options and a recommendation. Confirmed issues become GitHub issues through [`distill-to-gh-issue`](../distill-to-gh-issue/SKILL.md).

The whole session, from recording to filed issues, takes me under an hour.

## What you need

- Claude Code. Tested on Linux. macOS should work the same way and is not tested yet. Windows is not tested.
- `ffmpeg` (with `ffprobe`), `python3` and `git`. The scripts use the Python standard library only. Check them with:

  ```bash
  ffmpeg -version && python3 --version && git --version
  ```

- Your app's code on the same computer, if you want the technical fixes checked against it. Without it, the skill still runs from the recording and marks those fixes "not checked against the code".
- To file issues: the GitHub command line `gh`, signed in.
- Optional: `whisper` or `whisper-cli`, to transcribe a narrated recording. Without it, paste your notes.
- Optional: Playwright, for a browser check of the page before hand-over. Without it, Claude says the page was not browser-checked.

## Recording tips

- Turn the microphone on and talk through what you see.
- Keep it under five minutes, one flow per recording.
- Move the file to the computer that runs Claude Code.

## Install

This block is safe to run again. It clones the repo if it is not there, copies each skill folder only when it is not installed yet and creates `apps.md` only when it does not exist.

```bash
[ -d ~/how-i-work ] || git clone https://github.com/DanielErCohen/how-i-work.git ~/how-i-work
mkdir -p ~/.claude/skills
for s in qa-from-recording distill-to-gh-issue; do
  [ -e ~/.claude/skills/$s ] || cp -R ~/how-i-work/skills/$s ~/.claude/skills/$s
done
[ -e ~/.claude/skills/qa-from-recording/apps.md ] || cp ~/.claude/skills/qa-from-recording/apps.example.md ~/.claude/skills/qa-from-recording/apps.md
```

To update later, pull and copy the two skill folders over the installed ones. Your `apps.md` and `config.local.md` are not in the repo, so they stay.

```bash
git -C ~/how-i-work pull
for s in qa-from-recording distill-to-gh-issue; do
  cp -R ~/how-i-work/skills/$s/. ~/.claude/skills/$s/
done
```

Then give the skill your app:

- `apps.md` has one row per app: its repo, a run folder and the files that hold its colours and fonts. On your first run Claude finds those files if your code is on the computer, and shows you the row before it saves it. Keep `apps.md` private.
- To file issues, copy `distill-to-gh-issue/config.example.md` to `config.local.md` in the same folder and list the organisations and repos it must never file into.

To see the output first, open `example/index.html` in a browser. It is a finished page for a made-up plant-watering app.

## The first prompt

Record your screen while you use the build and talk through what you see. Then type:

```text
Use qa-from-recording on my app [name]. The recording is at [path]. My notes are [pasted below / at path / none: transcribe the recording].
```

## What comes back

1. A short list of questions, if a note and the recording disagree or a note is ambiguous. You answer before anything is built.
2. A decision page, served on `127.0.0.1` (or bundled into one HTML file). Each issue shows:
   - today's screen from your recording, or a note that the recording does not show it;
   - the problem in plain words, from your notes or found in the frames;
   - two or three drawn options in your app's own look, one marked recommended;
   - the strongest reason not to do it;
   - for a bug, the fix in plain English and again as a technical lead for the engineer, written after the code was read;
   - Confirm, Not now and Drop it, a comment box, and the issue draft.
3. Your answers, saved as you click, in `answers.json` (or downloaded from the bundled file).

The run lives in `~/qa-runs/<app>/<yyyy-mm-dd>-<label>/`, with `raw/` for your notes, `shots/` for the evidence frames and `page/` for the page.

## The rounds

Comment on anything you want changed. Claude applies the comments, rebuilds those issues and says what changed. Two to three rounds are normal. Only issues you confirm go further.

## How issues get filed

Your Confirm on the page decides what each issue says. Then Claude runs `distill-to-gh-issue` from inside your app's repository folder. It reads the code, writes the spec and asks you for a final yes on each issue before it files.

- A confirmed duplicate is not filed. Claude gives you the link to the open issue.
- `gh` cannot upload images. The issue text describes the option you chose in words and names the evidence frame. The pictures stay in the run folder and in the single-file page, which you can attach or share.
- The run folder keeps a README with a table of what was filed.

## Limits

- I use it on my own apps.
- Tested on this public copy: the install block run twice in a stand-in home folder, the frame-cutting script at 1 and 2 frames per second on a generated video, the server and the bundler on bad input, and the sample page in headless Chrome at 1280 and 390 px, including choosing an option, confirming, reloading and the single-file version opened from disk.
- Tested on Linux. macOS should work the same way and is not tested yet. Windows is not tested.
- Not tested: someone else's recording or app, and filing issues from the public copy.
- The sample is invented and its pictures of today's screen are drawn.
- The options are HTML sketches of a change nobody has built. The models that read the screenshots can misread one, so check the evidence on the page.
- The server has no login and listens on `127.0.0.1`. Bind it to another address only on a private network. With `--bind <address>`, open the page on exactly that address.
- Recordings can show emails, account names and payment details. Grey them out before any frame goes into a repository.
