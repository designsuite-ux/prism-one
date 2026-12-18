# Prism One – build rules

- Every build (every HTML page that gets deployed) must carry the favicon.
  Last step of every build, after encrypting with `encall.sh`: `python3 tools/add-favicon.py`
  and check it prints no errors. Never deploy pages without it.
- Favicon files stay in the repo root: `favicon.svg`, `favicon.ico`, `favicon-32.png`, `apple-touch-icon.png`.
  They come from the prism mark in the page header (triangle with amber and teal rays).
- New pages: nothing extra to do beyond running the script on them.
- Commit messages: "Build N" only, with the Co-Authored-By and Claude-Session trailers.
- Every build: update the stamp on the admin page password screen (`id="stamp"` in admin.html) to "Build N · Mon D · h:mm AM/PM PT" (current Pacific time) before committing.
- Never push or deploy unless the user says to.
