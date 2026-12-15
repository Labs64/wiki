# Agent guidelines for the NetLicensing wiki

Jekyll site in `docs/` (theme `Labs64/NetLicensing-Wiki-template` via `remote_theme`), published at
<https://netlicensing.io/wiki/>. `README.md` has the layout table, front matter conventions and the CI description;
this file holds the rules and the shortcuts for working on the pages.

## Quick start

| I want to | Command (from the repository root) |
|-----------|------------------------------------|
| check every code sample against these rules | `python3 scripts/check-samples.py` (or a folder or page: `... docs/integrations`) |
| preview the site | `docker compose up -d`, then <http://localhost:4000/wiki/> |
| build like CI does | the `docker run ... jekyll build` command in `README.md` under *Checks* |
| check guided-tour anchors | `python3 scripts/check-tour-anchors.py /tmp/wiki-site docs/assets/js/guidechimp-tours.js` |
| regenerate diagrams | `python3 scripts/gen-diagrams.py --md` |

The local `jekyll` gem is too old for this theme; use Docker. `check-samples.py` needs `bash`, `node` for JavaScript
blocks, and PyYAML for the spec checks (`python3 -m venv /tmp/wiki-venv && /tmp/wiki-venv/bin/pip install pyyaml`, then run the script with `/tmp/wiki-venv/bin/python`). Run it before you
finish, and fix every error it reports; the wiki is clean today, so a new error is yours.

## Do not guess: use only official, published materials

This applies to **every claim and every code sample anywhere under `docs/`**: API reference, FAQ, guides, client
libraries, licensing models, integrations. If you cannot find an official source, leave the claim out, or say on the page
that the documentation does not describe it.

**NetLicensing side** (endpoints, parameters, response fields, error ids, roles)

- The OpenAPI 3.1 specification is the reference: <https://netlicensing.io/NetLicensing-API/v2.x/netlicensing.yaml>
  (repository `Labs64/NetLicensing-API`; its `llms.txt` is a one-page summary). The XML schema is in
  `Labs64/NetLicensing-Schema`. Client-library behaviour comes from the library's own repository and README
  (`Labs64/NetLicensingClient-<language>`), not from memory.
- Check every endpoint, method and parameter name against the OpenAPI file. Do not invent parameters. Entities also
  accept free-form custom properties, which the spec does not list; see `docs/restful-api/custom-properties.md`.
- Run every NetLicensing call against the public demo account (user `demo`, password `demo`, see
  `docs/faq/faq-try-api-without-account.md`) before you publish it, and delete what you created. The demo account is
  shared: use a unique number such as `docs-<timestamp>`, and delete with `DELETE ...?forceCascade=true`
  (answer `204`).
- Facts to rely on: bodies are `application/x-www-form-urlencoded`; responses are XML, or JSON with
  `Accept: application/json`; a missing entity returns `400`, not `404`; `429` means retry after `Retry-After` seconds.

**Vendor side** (events, headers, signatures, fields, UI labels, limits, licences)

- Use the vendor's official documentation, API reference, OpenAPI file or open-source repository. No blog posts, forum
  answers or memory of how a product "usually" works.
- Cite each source under `## Sources`. A claim must be found in a source that the page cites; if a page makes a claim from
  a document that is not listed, add the document.
- Where the vendor's documentation is silent, write that ("the pages we checked do not describe ..."), as the existing
  pages do. Do not fill the gap.
- Check the product's status before you write a page. If the vendor has announced a shutdown or closed signups, do not
  publish an integration guide for it.
- Re-fetch the source when you change a claim. Vendors rename events, fields and menu items.

**Reading vendor documentation efficiently**

- Many doc sites serve Markdown if you append `.md` to the page URL, and publish an `llms.txt` index.
- A page that is empty without JavaScript usually has an OpenAPI file or a public repository behind it; read that.
- Markdown sources escape characters (`LICENCE\_CHANGE`); strip the backslashes before you search them.
- Verify a claim by finding the exact token (event name, header, field) in the source. A token that you cannot find is a
  claim to remove or to re-check, not to keep.

## Code samples must run by copy and paste

These rules cover every fenced code block in `docs/`, whatever the section. `scripts/check-samples.py` enforces the
checkable ones.

- Mark every value the reader must replace with a visible placeholder in capitals: `YOUR_API_KEY`,
  `YOUR_PRODUCT_NUMBER`, `YOUR_LICENSE_TEMPLATE_NUMBER`, `YOUR_LICENSEE_NUMBER`. Use the same names on every page.
  Never use real-looking numbers in a command (they run, then fail in confusing ways). The one exception is a sample
  that authenticates with the public demo account and uses numbers that exist there.
- Never put a real credential in a sample, not even base64-encoded in an `Authorization` header. Use
  `--user "apiKey:YOUR_API_KEY"`.
- Define every shell variable a block uses, at the top of the block, for example
  `export NETLICENSING_API_KEY="YOUR_API_KEY"`.
- Put placeholders in quotes in shell blocks. Angle brackets (`<...>`) are fine in `http` blocks that only show what a
  vendor sends, but not in anything the reader runs.
- Make a snippet complete: imports, the `async` wrapper and `asyncio.run(...)`, the closing of a client. A fragment that
  fails when pasted is a bug.
- The NetLicensing API takes form-encoded bodies. A JSON or multipart body is answered with HTTP `404`. Say which body
  type to choose in tools that offer several (for example Activepieces: *Raw*, not *Form Data*).
- Keep realistic sample IDs in notification payload examples (`entities.License[0].number`): they show what NetLicensing
  sends and nobody runs them.
- Run a flow, script or library snippet that you publish at least once. A syntax check is the floor, not the test.

## Writing and editing pages

- **Links.** Internal: the page's `permalink`, no leading slash, optional anchor: `[Notifications](notifications#payload-structure)`.
  External: `[text](https://...){:target="_blank"}{:rel="noopener nofollow"}`. Check anchors: a heading's anchor is its
  text in lower case with hyphens, and many pages use the underlined (setext) heading style.
- **Front matter.** Follow `README.md` (*Page front matter conventions*). `parent:` is the parent's exact `title`. Bump
  `last_modified_at` when you change a page's substance.
- **Liquid.** Wrap `{{ ... }}` and `{% ... %}` inside prose or code in `{% raw %}...{% endraw %}`, or the build fails or
  swallows it.
- **Integration pages** (`docs/integrations/`) follow one structure: *In short*, what the vendor sends, a mapping table,
  how to verify the request, retries and duplicates, *Example: the calls* (diagram, then numbered samples), `## Sources`,
  and the closing note. Copy the closest existing page, then change the content, not the structure.
- **New diagram.** Add its spec to `scripts/gen-diagrams.py`, run it with `--md`, and add the image block to the page once.
  Never edit the SVG files by hand.
- **Changelog.** User-visible changes go in `docs/_data/changelog.yml`; the entry format is in the comment at the top of
  that file. `README.md` says `llms.txt` is generated from page front matter and the feed from the changelog, so do not edit those by hand.

## Before you finish

1. `python3 scripts/check-samples.py` reports no errors.
2. Every new claim is in a cited source, and every cited URL opens.
3. You ran each new NetLicensing call (demo account) and each new flow or script, and cleaned up.
4. The build passes (Docker command above), or you say that you could not run it.
5. Your summary says what you verified and how, what you could not run or confirm, and what you changed outside the
   request. If you left a known problem in place, name the file.
