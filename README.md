# C-Hydro · Hydro & Drought

[Explore the catalogue](https://c-hydro.github.io/) · [Hydro](https://c-hydro.github.io/hydrology.html) · [Drought](https://c-hydro.github.io/drought.html) · [Supporting tools](https://c-hydro.github.io/other.html) · [Workflows](https://c-hydro.github.io/workflows.html)

CIMA Research Foundation maintains this directory of public [C-Hydro repositories](https://github.com/orgs/c-hydro/repositories). The [complete package index](REPOSITORIES_SUMMARY.md) includes source code, READMEs, documentation, release links and tags. Search the website by project, model or task. Use **With docs** to show packages with a dedicated documentation site.

## Getting started

- For hydrological modelling, start with [SHYBOX](https://github.com/c-hydro/shybox#readme), its [Read the Docs guide](https://shybox.readthedocs.io/en/latest/) and [SHYDATA](https://github.com/c-hydro/shydata#readme).
- For drought monitoring, see [D3Tools](https://c-hydro.github.io/d3tools/) and its companion packages [DOOR](https://github.com/c-hydro/door#readme), [DAM](https://github.com/c-hydro/dam#readme) and [DRYES](https://github.com/c-hydro/dryes#readme).

## Update the catalogue

The catalogue is a static snapshot. Visitors do not need a GitHub token. The public repository list, project READMEs and version links were reviewed on 2026-12-30. The website itself is linked in the footer and excluded from the package count.

1. Work on `dev`. Compare the public repositories with [catalogue.json](catalogue.json). Read each changed package's README and check its GitHub topics, homepage, releases and tags. Use the repository description when there is no useful README.
2. Add one entry per repository. Set `area` to `Hydro`, `Drought` or `Supporting tools` according to the documented use. The website labels are editorial categories. A related package link describes a connection, not necessarily a required dependency.
3. Set `readme` only when GitHub renders a README. Include a verified `docs` URL where available. Use the original tag of the latest published release in `release`. If there are only source tags, set `tag` instead. Omit both when no version exists. Display versions use `x.x.x` and retain prerelease suffixes. The actual links preserve GitHub's exact tag names.
4. Regenerate and check the static files with Python 3.9 or newer.

```bash
python3 build.py
python3 build.py --check
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [the local preview](http://127.0.0.1:8000/). Test the menu, search, filters and links at desktop and mobile widths. Commit the generated HTML and Markdown with the source changes. The existing GitHub Actions workflow checks area labels. GitHub Pages publishes the root of `main`.

## Design and attribution

The site follows the [SHYBOX documentation](https://shybox.readthedocs.io/en/latest/) with CIMA's navy and gray palette, sticky navigation, Lato, Roboto Slab and the Alpine lake banner. See [asset credits](assets/CIMA_BRAND_SOURCES.txt) and the font notices in [assets/fonts](assets/fonts). Each package maintains its own license and installation requirements.
