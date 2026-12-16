# Apps

Copy this file to `apps.md` in the same folder and fill in one row per app you test. Claude can propose a row for you from your app's code. Keep `apps.md` out of any public repo. The skill reads it at the start of each run, so it knows where the code, the run folder and the design system are.

Paths below are examples. In a run folder, `<yyyy-mm-dd>` is the day of the pass and `<label>` is the build (`build-42`) or, without one, what was tested. Claude creates it with `raw/`, `shots/` and `page/`.

| App | Code repo | Run folder | Design system to draw with | Issue rules |
|---|---|---|---|---|
| Sprig (plant watering, iPhone and Android) | `your-name/sprig` | `~/qa-runs/sprig/<yyyy-mm-dd>-<label>/` | `sprig/src/theme/` (`colors.ts`, `fonts.ts`); screen list in `sprig/docs/screens.md` | Add the `qa` label when the repo has one. Say what and why. The technical fix on the page is a lead for the engineer, who decides the how. Players of this app are mostly over 50: favour large type and few choices per screen. |

Column meanings:

- **App:** the name you will say, with one clause on what it is.
- **Code repo:** the `owner/name` the issues are filed in, and where the skill reads the code before it claims how a screen behaves.
- **Run folder:** where one QA pass lives (notes, evidence frames, the page, the README), always `~/qa-runs/<app>/<yyyy-mm-dd>-<label>/`. Recordings and the full frame cut stay out of it.
- **Design system to draw with:** the files holding colours, fonts and spacing, so the drawn options look like the app. A screen list or spec helps too.
- **Issue rules:** anything the issues in that repo must follow: labels, audience, what never to file. The how stays with the engineer: a technical fix on the page is a lead for them.
