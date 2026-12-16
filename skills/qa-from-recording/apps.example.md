# Apps

Copy this file to `apps.md` in the same folder and fill in one row per app you test. Keep `apps.md` out of any public repo. The skill reads it at the start of each run, so it knows where the code, the run folder and the design system are.

Paths below are examples. `<label>` is the build (`build-42`) or, without one, what was tested.

| App | Code repo | Run folder | Design system to draw with | Issue rules |
|---|---|---|---|---|
| Sprig (plant watering, iPhone and Android) | `your-name/sprig` | `~/qa-runs/sprig/<yyyy-mm-dd>-<label>/` | `sprig/src/theme/` (`colors.ts`, `fonts.ts`); screen list in `sprig/docs/screens.md` | Label every issue `qa`. Say what and why; the how is the engineer's. Players of this app are mostly over 50: favour large type and few choices per screen. |

Column meanings:

- **App:** the name you will say, with one clause on what it is.
- **Code repo:** the `owner/name` the issues are filed in, and where the skill reads the code before it claims how a screen behaves.
- **Run folder:** where one QA pass lives (notes, evidence frames, the page, the README). Recordings and the full frame cut stay out of it.
- **Design system to draw with:** the files holding colours, fonts and spacing, so the drawn options look like the app. A screen list or spec helps too.
- **Issue rules:** anything the issues in that repo must follow: labels, who decides the how, audience, what never to file.
