/* Mock registry. Each entry returns the inside of one phone (390 x 800 px, status bar included).
   Use the neutral classes from mock-base.css (.sb .bd .b .p .cd .tabs .sheet ...) and CSS variables
   (--page --surface --ink --soft --line --accent), which mock-app.css can override for the app's look. */
window.MOCKS = {
  'demo-a': function () {
    return '<div class="sb"><span>9:41</span><i></i></div>' +
      '<div class="bd mid ctr"><h1>Good evening</h1><p>One calm line under the title.</p></div>' +
      '<div class="ft"><div class="b p">Start</div></div>';
  },
  'demo-b': function () {
    return '<div class="sb"><span>9:41</span><i></i></div>' +
      '<div class="bar"><b>Settings</b></div>' +
      '<div class="bd"><div class="grp"><div class="set">Sound<div class="sw on"></div></div><div class="set">Music<div class="sw"></div></div></div></div>' +
      '<div class="tabs"><div>Home</div><div class="on">Settings</div></div>';
  }
};
