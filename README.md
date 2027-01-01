# sohil.site

Sohil Reda's Product Owner portfolio, served as a fully static site (no Framer hosting).

- Pages: `index.html`, `work/`, `experience/`, `certifications/`, `contact/`, `blog/`, `articles/`, `works/<case-study>/`
- `_fc/` – all scripts, images, CMS data and fonts the site uses (local copies)
- `_gf/` – Google font files
- `vercel.json` – clean URLs, caching, and an alias used by CMS data

## Hosting
Deployed on Vercel (static, no build step). Domain: sohil.site.

## Re-syncing from Framer (optional)
If the Framer project is edited and republished at sohil.framer.ai, refresh this copy:

```bash
python3 tools/mirror.py site && python3 tools/post.py && python3 tools/fixjs.py site
# then copy site/* over the repo root and commit
```
