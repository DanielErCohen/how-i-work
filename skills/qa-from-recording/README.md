# QA from a recording

A Claude Code skill that turns a screen recording and your spoken notes about your own app into one page of issues, each with today's screen, two or three drawn options and a recommendation. Confirmed issues become GitHub issues through [`distill-to-gh-issue`](../distill-to-gh-issue/SKILL.md).

I use it on my own apps. A pass takes me under an hour.

## What you need

- Claude Code.
- `ffmpeg` and `ffprobe`, to cut the recording into frames.
- `python3`, for the small server and the bundler (standard library only).
- Optional: `whisper` or `whisper-cli`, if your recording is narrated and you have no transcript. Without it, paste your notes.
- For filing: `gh` and a local copy of the repository, as `distill-to-gh-issue` needs.

## Install

Copy the folder into your skills folder, together with `distill-to-gh-issue`:

```bash
[ -d ~/how-i-work ] || git clone https://github.com/DanielErCohen/how-i-work.git ~/how-i-work
mkdir -p ~/.claude/skills
cp -Rn ~/how-i-work/skills/qa-from-recording ~/how-i-work/skills/distill-to-gh-issue ~/.claude/skills/
cp ~/.claude/skills/qa-from-recording/apps.example.md ~/.claude/skills/qa-from-recording/apps.md
```

Then edit `apps.md`: one row per app, with its repo, a run folder and the files that hold its colours and fonts. Keep `apps.md` private. For `distill-to-gh-issue`, copy its `config.example.md` to `config.local.md` and list the repos it must never file into.

To see the output first, open `example/index.html` in a browser. It is a finished page for an invented plant-watering app. Nothing in it is real.

## The first prompt

Record your screen while you use the build and talk through what you see. Then type:

```text
Use qa-from-recording on my app [name]. The recording is at [path]. My notes are [pasted below / at path].
```

## What comes back

1. A short list of questions, if a note and the recording disagree or a note is ambiguous. You answer before anything is built.
2. A decision page, served on `127.0.0.1` (or bundled into one HTML file). Each issue shows:
   - today's screen from your recording, or a note that the recording does not show it;
   - the problem in plain words, from your notes or found in the frames;
   - two or three drawn options in your app's own look, one marked recommended;
   - the strongest reason not to do it;
   - for a bug, the fix in plain English and again in technical terms, after the code was read;
   - Confirm, Not now and Drop it, a comment box, and the issue draft.
3. Your answers, saved as you click, in `answers.json` (or downloaded from the bundled file).

## The rounds

Comment on anything you want changed. Claude applies the comments, rebuilds those issues and says what changed. Two to three rounds are normal. Only issues you confirm go further.

## How issues get filed

For each confirmed issue, Claude uses `distill-to-gh-issue` in your app's repo: it reads the code, writes the spec, describes the option you chose with its picture and files the issue after you review the draft. The run folder keeps a README with a table of what was filed.

## Limits

- Tested: I use it on my own apps. On this kit, `scripts/cut-frames.sh` ran on a short generated test video, `scripts/serve.py` served the example, and the example page was checked in a headless browser at 1280 and 390 px, including choosing an option, confirming, reloading, and the bundled single-file version.
- Not tested: a recording from anyone else's phone or app, Windows, and filing issues from this public copy.
- The example is built by hand for an invented app. Its "Today" pictures are drawn mocks, because it has no real recording.
- The drawn options are sketches in HTML, not screenshots of a built change. Readers (small fast models) can misread a frame; the skill checks each chosen frame once more, and you should still look at the evidence.
- The page has no login. The server binds to `127.0.0.1`; if you bind it to another address, use a private network only.
- Recordings can show emails, account names and payment details. Grey them out before any frame goes into a repository.
