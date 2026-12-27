# Executive Financial Partners

[View the website concept](https://efpartnersllc.vercel.app/)

The site is a static preview. Its forms let visitors review their entries locally. They do not send inquiries or applications.

## Run locally

From the repository root, run the following commands with Python 3. The site uses the Python standard library.

```sh
python3 -B build.py
python3 -B preview.py 4328
```

Open [the local preview](http://127.0.0.1:4328/). Rebuild after editing the source, then refresh your browser.

## Working on the site

- Edit profiles, plan details and shared text in `content.py`.
- Edit page templates and routes in `build.py`.
- Styles, interactions and approved media live in `static/`.
- To review the agent animation, scroll down to Meet Our Agents on Home or Careers. The portrait and story slide in together once. Check the name controls, swipe gestures and reduced motion.

## Publication

Build in a clean checkout so the generated `dist/` contains only current pages and assets. For an approved release, stage the contents of `dist/` and a copy of `deploy/vercel.json` at the root of an isolated upload folder. That configuration keeps trailing slashes and the concept's noindex header. Publish only the staged folder to the existing `efpartnersllc` Vercel project.

GitHub stores the source. Publication is a separate step.
