# Profile README notes

## Fixed on 27 Dec 2026
- Contribution graph was broken (github-readme-activity-graph.vercel.app did not load).
- Rapidleech project card was broken (gh-card.dev did not load).
- Both are now drawn by `scripts/generate.py` into `assets/`, with no third-party service.
- Removed a second row of repo/follower/star badges that repeated the top row.
- Typing banner repeated the name shown in the header image; it now rotates short lines.

## Added
- Rust, Kotlin and PHP (languages used by the public repos).
- Six featured project cards.

## Richer page (27 Dec 2026, owner's request)
- Tech Arsenal widened (languages, AI tools, web, mobile, cloud, databases, tools). Remove any badge that should not be there.
- Added "What I Build", "Live Sites", repo numbers and a language bar (both redrawn daily).

## How it stays fresh
`.github/workflows/profile.yml` runs daily (and on demand from the Actions tab).
If the GitHub API fails, nothing is overwritten and the last images stay.

## Changing the featured projects
Edit `FEATURED` in `scripts/generate.py`, and the matching `<img>` lines in `README.md`.

## Hidden projects
QDM and QDM-Android are kept off this page at the owner's request (27 Dec 2026). Do not add them back.

## Header animation
`assets/hero.svg` is a hand-generated animated SVG (stars, neon floor, typed lines, orbiting tech). It replaced the two third-party header banners.

## Private repo count
The "Private repos (with orgs)" figure is the fixed `PRIVATE_REPOS` value in `scripts/generate.py` (257, counted 27 Dec 2026 across the owner's account and organizations). Update it by hand. Only the number goes on the page, never repository names.

## Image clicks and live sites
Owner's rule (27 Dec 2026): clicking an image must never open the image file. Wrap every new image in a link (to the profile page, or to the project or site it shows). Live Sites lists the owner's public sites; link the site only, never a private repository.
