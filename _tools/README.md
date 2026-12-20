Build tools (not published; Jekyll skips folders starting with _).

- split.py <export.md> <repo> <cfg.json>: split a course study guide into a course folder.
- build_app.py <repo>: regenerate app/data.js from the courses listed in the root README.
- build_page.py app_template.html sermon.css <repo>/app/index.html: build the phone app page.
  The CSS is copied from the sermon-notes app so both apps look the same.
After changing the app, bump CACHE in app/sw.js.

Steven prefers the ORIGINAL phone design (rolled back Dec 19, 2026). app/index.html is a copy of app_original.html;
do not run build_page.py on it. To add a course, just run build_app.py and bump CACHE.

Core vs Elective (Dec 19, 2026, Steven's request): the root README has "## Institute" with "### Core courses" and
"### Elective courses" under it (Dec 20: Steven asked that both sit under Institute); build_app.py tags each course by the section it is listed under, and the app groups and labels them.
Course bylines say "Institute Core course" or "Institute Elective course": for electives, put
["@Steven Lucero","Institute Elective course · <date>"] in the cfg "replace" list, and list the course under
"### Elective courses" (replace the "Coming next" line with the first one).

Course downloads (Dec 20, 2026, Steven's request): free PDFs listed under "Class Resources" on a course page are linked
in that course's README as one bullet "- Course downloads (free, from BiblicalTraining.org): [Title](url) · ..." right
after the "Whole guide" bullet. build_app.py reads it into c.dl and the app shows it on the course page. Find them in the
course page HTML ("field_downloads" or <a> links ending .pdf/.zip). Not every course has any.

Enrichment from downloads (Dec 20, 2026, Steven's request, started with OT501): each lesson gets "## For discussion"
(2–3 reflection questions in our own words, inspired by the student guide's group questions) and, where a handout fits,
"## From the course handouts" (charts/outlines summarized in our own words), inserted before "So what for my faith?"
in lessons/*.md and full-study-guide.md (as ###). Data for OT501 is in _tools/enrich_ot501.py. build_app.py now renders
markdown tables. PDFs on <code>.biblicaltraining.org hosts can be fetched as https://s3.amazonaws.com/<code>.biblicaltraining.org/<file>.
