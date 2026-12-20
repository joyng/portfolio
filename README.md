# Joy Ng — UX portfolio

A plain static site (HTML, CSS and a bit of JS) for GitHub Pages. You don't need a framework, a build server or a subscription.

The content (text, images, videos) was moved over from the old Adobe Portfolio site. The design and code are new.

## Folder layout

| Path | What it is |
| --- | --- |
| `content/site.json` | All page text, image lists, project order and the navigation. **Edit this.** |
| `assets/` | Images and videos, one folder per project. `assets/covers/` holds the home-page thumbnails. |
| `css/style.css` | Colours, fonts and layout. The variables at the top set the theme. |
| `js/site.js` | Click-to-zoom for images. |
| `tools/build.py` | Turns `content/site.json` into the HTML pages. |
| `index.html`, `*/index.html` | Generated pages. Don't edit these by hand, because the next build overwrites them. |

## Editing

1. Change `content/site.json`. To add an image, put it in `assets/<project>/` and add an `image` block.
2. To change the name, role, email or social links, edit the constants near the top of `tools/build.py`.
3. Rebuild and preview:

```bash
python3 tools/build.py
python3 -m http.server 8000   # then open http://localhost:8000
```

## Publishing on GitHub Pages

1. Create a repository on GitHub. If you name it `<your-username>.github.io`, the site will be at `https://<your-username>.github.io/`. Any other name puts it at `https://<your-username>.github.io/<repo-name>/`.
2. Push this folder:

```bash
git remote add origin https://github.com/<your-username>/<repo-name>.git
git push -u origin main
```

3. On GitHub, go to **Settings → Pages**. Set the source to **Deploy from a branch**, then pick `main` and `/ (root)`.
4. If you have a custom domain, add it on the same Settings page and point the DNS at GitHub Pages.

Old Adobe Portfolio paths such as `/crowdtasksg` and `/work` still resolve, so existing links keep working if you move a custom domain over.
