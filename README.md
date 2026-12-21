# Research Notes

The stories behind my papers: how each systematic review or meta-analysis went from first idea to publication.

**Live site:** https://arkanshsharma019.github.io/
**Repo:** https://github.com/arkanshsharma019/arkanshsharma019.github.io (formerly `Research-Blog`)

## Where things are

| Path | What it is |
|---|---|
| `content/posts.json` | The list of posts: id (used in the URL), file, date, one-line summary, topics, paper title, journal, DOI |
| `content/post1.json` … | One file per post: story title, date and body blocks |
| `content/research.json` | The "What I study, and how" flow on the About page: areas and methods, then one entry per paper/abstract (area, `method` = `nma`, `ma`, `gbd`, `ml` or `essay`, kind `paper` or `abstract`, title, venue, year, `doi` or `url`, optional `story` = a post id, optional `"show": false` to hide) |
| `content/about.json` | About page: name, title line, bio, contact links, and the tabs research / education / awards / media (a research entry's optional `link` adds a small link button to the lab website after the role) (News & Media: add `period`, `title`, `place` = outlet, `note`, `url`). Logos live in `images/logos/` as trimmed square PNGs on a transparent background. Harvard, Yale and UZH are public-domain versions from Wikimedia Commons (Harvard_University_shield.svg, Yale_University_Shield_1.svg, Uni_Zuerich_Siegel.svg). The news logos come from the outlets' own sites (DocWire's share image, stacked into two lines; Amar Ujala's app icon). Neuromatch and Father Agnel logos come from their own websites |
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
   `topics` is a list such as `["Epilepsy", "Headache"]`. Each topic becomes a filter button on the Archive page, so reuse an existing topic name when it fits. A new name makes a new button automatically.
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

## Research flow ("What I study, and how", About page)

Areas are sorted A–Z by name automatically (in `build.py`), with "Beyond neurology" always last. Methods are drawn in the order of `methods` in the JSON. A band is as thick as the number of papers and abstracts it holds.

Built from `content/research.json` (8 areas; 21 journal papers, 30 abstracts from the October 2026 CV, including GBD work: the three Lancet collaborator papers and the lymphoma abstract under Beyond neurology, the MS, epilepsy and headache GBD abstracts in their own areas).
To add work: add one entry to `items` (with its `area` and `method`) and push. The flow and lists redraw themselves; the build stops with a message if `method` is missing.
Kind `paper` = filled dot, `abstract` = ring. Every DOI was checked against Crossref (Dec 2026).

Four DOIs in the October 2026 CV are wrong; the site uses the correct ones found on Crossref (update the CV too):
- Arimoclomol in ALS: 10.1007/s10072-025-08401-6 (CV has it cut off)
- IL-6 inhibitors in NMOSD: 10.1212/WNL.0000000000216721 (CV is missing a digit)
- Primary CNS lymphoma (SOHO): 10.1016/S2152-2650(25)02227-X (CV has a placeholder)
- SIRI in SAH: 10.1016/j.jns.2025.125495 (CV reuses the ARIA DOI, 10.1016/j.jns.2025.125187, which belongs to the ARIA abstract)

## Post thumbnails

In the Home and Archive lists, a post that has a graphical abstract (its first image) shows a thumbnail on the left, between the number and the text (above the title on phones). Thumbnails are small copies in `images/thumbs/<same name>.jpg` (640px wide); if one is missing the build falls back to the full image. For a new post, make the thumbnail the same way, or just leave it and the full image is used.
