# Rules for The First 40 Days

This file is public. Never put private family details in it.

## Product
- Helpers sign up with only a name. No account is needed.
- Meals are drop-off only: one "Bring a meal" option. No cooking or serving here.
- The link and printed QR code must keep working.
- Never say a sign-up is saved until the database confirms it.
- Never lose something a person is typing.
- Warn when time with Talulah is double-booked.

## Design
- Matches elenabox.com: lavender and plum, Roboto Serif, DM Mono, Poppins, oval buttons.
- The ivy and wrens are decoration: ivy along the top only, a wren flies when you change pages. Never in the way of a tap, hidden in night mode.
- Phone first. Every screen must fit from 320 px wide up to desktop.
- Plain, warm wording.

## Security
- Public: helper names, sign-ups, requests, meal notes, allergies, and an address if one is entered.
- The home address is typed in under Elena, never in this code. Show it only after someone signs up.
- Private: phone numbers, account emails, everything in Family.
- The public schedule shows only "busy" times. No class names, places, or who is with whom. This covers code, calendar files and commit messages too.
- Only Elena, Patrick and managers they add can open Family.

## Every change
1. Work on a branch. Go live only after Patrick says yes.
2. Run `tests/run.sh`. All lines must say PASS.
3. Raise `APP_VER` in `index.html` and the cache name in `sw.js`.
4. If `firestore.rules` changed, publish it in Firebase as well.

## Lessons
- The page redraws whenever anyone signs up. Use `keepTyping()` so forms aren't wiped (Dec 24, 2026).
- Two people can grab the same meal in the same second. Show both, never hide one (Dec 24, 2026).
