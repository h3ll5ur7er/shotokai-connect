---
id: SKS-62
title: Publish the demo on GitHub Pages and send it to the club
type: chore
status: todo
priority: high
labels: [m1, product]
---

The demo build runs without a backend and shows the first screens with fictitious data ([[Development]]). Published on GitHub Pages, the sensei and the committee can try it on their own phones.

Done when the demo is reachable under a link, the link has been sent, and the feedback is recorded.

- [ ] Merge the skeleton into the default branch
- [ ] Repository settings: Pages > Source: "GitHub Actions"
- [ ] First run of the workflow `.github/workflows/demo.yml` is green; fix it if not, it has never run
- [ ] Open the link on a phone and click through start, calendar, session and wiki
- [ ] Send the link, with a line on what is real and what is not: fictitious data, no sign-in, changes lost on reload
- [ ] Record the feedback and turn it into tasks ([[SKS-61]])

A private repository needs a paid plan for Pages; the demo holds no real data, so a public Pages site is fine.
