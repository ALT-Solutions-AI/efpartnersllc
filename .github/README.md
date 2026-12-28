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

Vercel builds each push or merge to `main` and publishes the successful build to [efpartnersllc.vercel.app](https://efpartnersllc.vercel.app/). To review changes before they go live, push a separate branch and open its Vercel preview from GitHub.

The root `vercel.json` runs `python3 -B build.py`, serves only `dist/` and keeps trailing slashes and the noindex header. After publishing, check the Vercel status on the GitHub commit and open the live site to verify your changes.
