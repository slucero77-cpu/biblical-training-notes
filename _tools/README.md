Build tools (not published; Jekyll skips folders starting with _).

- split.py <export.md> <repo> <cfg.json>: split a course study guide into a course folder.
- build_app.py <repo>: regenerate app/data.js from the courses listed in the root README.
- build_page.py app_template.html sermon.css <repo>/app/index.html: build the phone app page.
  The CSS is copied from the sermon-notes app so both apps look the same.
After changing the app, bump CACHE in app/sw.js.

Steven prefers the ORIGINAL phone design (rolled back Dec 19, 2026). app/index.html is a copy of app_original.html;
do not run build_page.py on it. To add a course, just run build_app.py and bump CACHE.
