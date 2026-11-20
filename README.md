<a href="https://netlicensing.io"><img src="https://netlicensing.io/img/netlicensing-stage-twitter.jpg" alt="Innovative License Management Solution"></a>

# [Labs64 NetLicensing Wiki](https://netlicensing.io/wiki/) - Innovative License Management Solution

[![Lint NetLicensing Wiki](https://github.com/Labs64/wiki/actions/workflows/netlicensing-wiki-lint.yml/badge.svg)](https://github.com/Labs64/wiki/actions/workflows/netlicensing-wiki-lint.yml)

Visit Labs64 NetLicensing at https://netlicensing.io

## Run

### System Requirements
To be able to run the wiki locally you need [Docker](https://www.docker.com) with Compose.

### Docker

1. Clone repository
```bash
git clone https://github.com/Labs64/wiki.git
```

2. Start environment
```bash
docker compose up -d
```

Now you can browse the site at [http://localhost:4000/wiki/](http://localhost:4000/wiki/). The first start takes a minute (it downloads the theme and installs gems); pages rebuild when you save a file.

3. Stop environment
```bash
docker compose down
```

## Repository layout

| Path | What it is |
|------|-----------|
| `docs/` | The published site (Jekyll source). Pages are Markdown with front matter; the theme comes from [Labs64/NetLicensing-Wiki-template](https://github.com/Labs64/NetLicensing-Wiki-template) via `remote_theme`. |
| `docs/_data/changelog.yml` | Source of the [changelog](https://netlicensing.io/wiki/changelog), the home page "What's new" block and the RSS feed. See the comment at the top of the file for the entry format. |
| `docs/guides/` | Task and concept guides (licensing API, offline validation, model comparisons, build vs buy, language quick starts). |
| `docs/netlicensing-mcp/` | MCP server pillar page plus client setup, workflows and security pages. |
| `docs/llms.txt` | Machine-readable site index for AI assistants, generated from page front matter. |
| `scripts/` | CI helpers, and `gen-diagrams.py`, which draws the wiki's diagrams as SVG into `docs/assets/images/` (see below). |

## Checks

Every push and pull request runs [`netlicensing-wiki-lint.yml`](.github/workflows/netlicensing-wiki-lint.yml): it builds `docs/` the same way GitHub Pages does, verifies that the guided-tour anchors still exist, and runs HTMLProofer on internal links, images and scripts. To reproduce locally:

```bash
mkdir -p /tmp/wiki-site && docker run --rm -v "$PWD/docs:/srv/jekyll" -v /tmp/wiki-site:/out -w /srv/jekyll \
  jekyll/jekyll:pages jekyll build --future --strict_front_matter --baseurl "" -d /out
python3 scripts/check-tour-anchors.py /tmp/wiki-site docs/assets/js/guidechimp-tours.js
```

## Diagrams

The flow, sequence and architecture diagrams under `docs/assets/images/` are generated, not drawn by hand. Each one is a small spec in `scripts/gen-diagrams.py`; edit the spec and re-run:

```bash
python3 scripts/gen-diagrams.py        # rewrite the SVGs
python3 scripts/gen-diagrams.py --md   # also refresh the "Text version" lists under each image in the pages
```

The script needs only Python 3. The colors match the wiki CSS, the fonts are the theme's system stack (SVG loaded through `<img>` cannot fetch web fonts), and a dark variant follows `prefers-color-scheme`. A new diagram needs its image block added to the page once by hand; after that `--md` keeps its text version in sync.

## Credits

- [Just the Docs](https://github.com/pmarsceill/just-the-docs) - A modern, highly customizable, and responsive Jekyll theme for documentation with built-in search.

## License and Copyright

Following files, directories and their contents are copyright Labs64. You may not reuse anything therein without permission:

* `docs/` including all subdirectories

All other files and directories are licensed under the [MIT License](https://www.opensource.org/licenses/mit-license.php) unless explicitly stated.

## Page front matter conventions

| Key | Purpose |
|-----|---------|
| `title` | Descriptive page title used for `<title>`, the H1, breadcrumbs and `llms.txt`. Child pages reference their parent by this exact value in `parent:` / `grand_parent:`. |
| `nav_title` | Optional short label for the sidebar when `title` is long. |
| `description` | One or two factual sentences; shown in search results, social previews and `llms.txt`. Do not repeat the title. |
| `last_modified_at` | Date of the last substantive change (`YYYY-MM-DD`); feeds the sitemap `lastmod` and JSON-LD `dateModified`. |
| `faq_category` | FAQ pages only: the group on the [FAQ index](https://netlicensing.io/wiki/faq). FAQ pages also get FAQPage structured data from the theme. |

