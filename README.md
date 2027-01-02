# The First 40 Days

One link where friends and family sign up to help, plus a private Family area for the parents.

- **App:** https://thepatrickreardon-sys.github.io/Thefirst40days/ (the QR code opens this link, so never change it)
- **Rules for anyone changing the app, Claude included:** [RULES.md](RULES.md)
- **How to use it:** [GUIDE.md](GUIDE.md)

| File | What it does |
|---|---|
| `index.html` | Helper page and Elena's tab |
| `family.html` | Private Family area, opened inside the helper page |
| `firestore.rules` | Who can read and write what. Changes only count once published in Firebase |
| `ivy.js`, `wren.webp`, `nest.webp` | The ivy border, the opening bloom and the wrens |
| `sw.js` | Lets the app open without a connection |
| `build_ics.py`, `fetch_firestore.py` | Build the public calendar feed |
| `private_calendar.py` | Builds the optional private Family calendar |
| `push_signups.py` | Sends phone alerts to Elena and Patrick when someone signs up, changes or cancels |
| `tests/` | Runs the app with made-up data and tries to break it |
