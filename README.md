# Research Notes

The stories behind my papers: how each systematic review or meta-analysis went from first idea to publication.

**Live site:** https://arkanshsharma019.github.io/
**Repo:** https://github.com/arkanshsharma019/arkanshsharma019.github.io (formerly `Research-Blog`)

## Where things are

| Path | What it is |
|---|---|
| `content/posts.json` | The list of posts: id (used in the URL), file, date, one-line summary, topics, paper title, journal, DOI |
| `content/post1.json` … | One file per post: story title, date and body blocks |
| `content/about.json` | About page: name, title line, bio, contact links, research / education / awards |
| `content/site.json` | Site name, address, description, and the Google Search Console code |
| `images/`, `media/` | Pictures, logos, the home-page video and its poster frame |
| `assets/` | `style.css` (design, incl. dark mode), `site.js` (small interactions), `favicon.svg` |
| `build.py` | Turns `content/` into the finished website in `_site/` (not committed) |
| `.github/workflows/pages.yml` | On every push to `main`: runs `build.py` and pushes the result to the `gh-pages` branch, which GitHub Pages serves. Don't edit `gh-pages` by hand. |

## Add a new post

1. Put any images in `images/`.
2. Create `content/post5.json`:
   ```json
   {
     "title": "Story title",
     "date": "2026-12-01",
     "body": [
       { "type": "image", "src": "images/gf5.jpg", "alt": "Describe the figure", "caption": "Graphical abstract" },
       { "type": "p", "text": "Paragraph text. Links like <a href=\"https://...\" target=\"_blank\" rel=\"noopener\">this</a> work." },
       { "type": "h2", "text": "Optional subheading" },
       { "type": "p", "text": "• Bullet one<br>• Bullet two" }
     ]
   }
   ```
   A paragraph that starts with `•` becomes a bullet list.
3. Add an entry to `content/posts.json` with `id`, `file`, `date`, `summary`, `topics`, `paper_title`, `journal`, `doi`.
   `topics` is a list such as `["Epilepsy", "Headache"]`. Each topic becomes a filter button on the Archive page, with a count, so reuse an existing topic name when it fits. A new name makes a new button automatically.
4. Commit and push (or edit on github.com). The site rebuilds itself within about a minute.

## Preview on this Mac

```bash
python3 build.py && python3 -m http.server -d _site 8000
```
Then open http://localhost:8000.

## Google

- Every page has its own title, description, share preview, and structured data. `sitemap.xml`, `robots.txt` and `feed.xml` (RSS) are generated.
- To verify ownership in Google Search Console, put the code from the "HTML tag" method into `"google_site_verification"` in `content/site.json`, then push.
- Old links (`/Research-Blog/#post/...`) are sent to the new pages by the small `Research-Blog` redirect repo and by `assets/site.js`.
