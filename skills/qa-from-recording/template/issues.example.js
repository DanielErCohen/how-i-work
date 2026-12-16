/* Run header. The page reads these fields; runId names the localStorage key and the downloaded file. */
window.QA = {
  app: 'Example app',                 // shown in the header and the browser tab
  build: 'build 12',                  // optional, appended to the header
  date: "Dec '26",                    // shown in the page title: "N issues from your QA of <date>"; write it as Mmm 'YY
  runId: 'example-run-1',             // short unique id for this run; names the browser storage key and the downloaded file
  // static: true,                    // add on a copy hosted on a static site with no save server: answers stay in the browser only
  intro: [                            // bullets under the title, plain text
    '2 come from your notes and 1 I found in the recording.',
    'The proposed screens are drawings.'
  ]
};

window.ISSUES = [
  {
    id: 'q01',                        // unique key, also the key in answers.json
    area: 'Onboarding',               // groups issues in the side nav; keep issues of one area together
    title: 'Make the welcome page livelier',   // one line, shown in the nav and as the heading
    src: 'you',                       // 'you' = From your notes, 'found' = Found in the recording
    later: 1,                         // optional: 1 shows the label "Low value for its cost"
    problem: 'The first screen is clear but flat.',   // what is wrong today, one or two sentences
    change: 'One strong picture and a warm line, same single button.',  // optional: the proposed change
    shots: [['shot-a', 'Recording 1, 0:04']],   // [file in shots/ without .jpg (or a path with an extension), caption]
    opts: [                           // at least two options, exactly one with rec:true
      { k: 'A', name: 'Evening sky', line: 'A night sky over a hill, with the name in the middle.', m: ['demo-a'], rec: true },  // m: mock ids from mocks.js; line: caption under the drawing
      { k: 'B', name: 'Plain text', line: 'No picture, a bigger headline and one line of text.', m: ['demo-b'], rec: false }
    ],
    counter: 'The page is seen once, for a few seconds.',   // strongest argument against changing it
    draft: '# Make the welcome page livelier\n\n## Problem\n\nThe first screen is clear but flat.\n\n## Desired behaviour\n\n- One picture, one line, one button.\n'  // issue text in markdown; # ## - lists, tables and **bold** work
  },
  {
    id: 'q02',
    area: 'Settings',
    title: 'Sound toggle is hard to find',
    src: 'found',
    problem: 'Sound is under a menu that is two taps deep.',
    shots: [],                        // empty: the Today slot reads "The recording does not show this"
    opts: [
      { k: 'A', name: 'Switch on the first page', line: 'A switch row at the top of Settings.', m: ['demo-b'], rec: true },
      { k: 'B', name: 'Text only option', line: 'Keep it where it is and add a hint in the menu label.', m: [], rec: false }   // m: [] gives a text-only card showing the line
    ],
    counter: 'Few players change the sound setting at all.',
    draft: '# Sound toggle is hard to find\n\n## Problem\n\nSound is two taps deep.\n'
  },
  {
    id: 'q03',
    area: 'Settings',
    title: 'Reset progress button is too close to Back',
    src: 'you',
    problem: 'A tap on Back can hit Reset by mistake.',
    dup: 'https://github.com/example/app/issues/41',   // optional: link to an issue that already exists; options are not needed
    shots: [['shot-b', 'Recording 2, 0:31']],
    opts: [],
    counter: 'The reset asks for confirmation, so the harm is low.',
    draft: ''                         // empty draft hides the "Read the issue draft" fold
  },
  {
    id: 'q04',
    area: 'Settings',
    title: 'Saved changes are lost after a restart',
    src: 'you',
    problem: 'A bug from the notes that the recording does not show.',
    fix: {                            // optional, for a bug or a technical problem: the fix stated twice
      plain: 'Keep the setting on the phone as soon as it changes, not only when the screen closes.',   // simple English, no jargon
      tech: 'Write the value to local storage in the toggle handler (settings.ts) instead of in onDismiss.'  // what in the code changes, after reading the code
    },
    shots: [],
    opts: [                           // a bug can still carry 1 to 3 fixes as text-only cards
      { k: 'A', name: 'Save on every change', line: 'Write the value the moment the switch moves.', m: [], rec: true },
      { k: 'B', name: 'Save when the screen closes, with a guard', line: 'Keep the current timing and also save when the app goes to the background.', m: [], rec: false }
    ],
    counter: 'The restart loss is rare and a user can set the value again.',
    draft: '# Saved changes are lost after a restart\n\n## Problem\n\nA setting changed and then the app killed in the background comes back unchanged.\n'
  },
  {
    id: 'q05',
    area: 'Settings',
    title: 'Dark mode flicker',
    done: 'https://github.com/example/app/issues/57'   // set after filing: a URL, or 'dropped'. The issue moves to the Filed section and is no longer a card
  }
];
