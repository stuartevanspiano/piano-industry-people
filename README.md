# Notable People in the Piano Industry

A register of notable people in the piano industry. Each person is one file in `people/`; photos are in `media/`.

The website is built from these files and published automatically to GitHub Pages whenever the main branch changes. The earlier hand-made version of the site is in this repository's history (before November 2026).

- **Edit or add a person:** read [CONTRIBUTING.md](CONTRIBUTING.md).
- **Check your changes:** `python3 scripts/check.py` (needs Python 3 and PyYAML).
- **Build the website:** `python3 scripts/build_site.py` (needs Pillow too), then open `site/index.html`. The design lives in `templates/`.
- **Automatic check:** every push and pull request runs the checker and the build on GitHub.
- **Automatic publishing:** a push to `main` rebuilds the site and publishes it to GitHub Pages (`.github/workflows/pages.yml`).
- **Migration tools:** `tools/from_export.py` drafts people files from the Notion export; `tools/export_photos.py` brings in their photos.

## Example

`people/cunningham.md` starts like this:

```yaml
---
name: J. C. “Jess” Cunningham
born: 1918
died: 1997
status: Deceased
roles: [PTG Leader, Technician]
honors:
- {year: 1977, type: Hall of Fame, title: Hall of Fame}
service:
- {year: 1970, type: PTG President, title: 'PTG President, 1970 to 1972'}
---
```

The bios and links follow below the front matter.
