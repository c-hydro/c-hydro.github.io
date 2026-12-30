"""Build the C-Hydro static catalogue with Python 3.9+ and no dependencies."""
from html import escape as esc
import json
from pathlib import Path
import re
import sys
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
ORG = 'https://github.com/c-hydro'
SITE = ORG + '/c-hydro.github.io'
AREAS = {'Hydro': 'hydrology', 'Drought': 'drought', 'Supporting tools': 'other'}
ROWS = json.loads((ROOT / 'catalogue.json').read_text())
BY_NAME = {r['name']: r for r in ROWS}
if len(BY_NAME) != len(ROWS) or any(r['area'] not in AREAS for r in ROWS):
    raise ValueError('Check repository names and areas')
for r in ROWS:
    if not re.fullmatch(r'[A-Za-z0-9._-]+', r['name']):
        raise ValueError(r['name'])
    for k in ('docs', 'paper'):
        if k in r and not r[k].startswith('https://'):
            raise ValueError(r[k])


RULE = ('Classification rule: #hydrology covers hydrological models and forecasting, '
        '#drought covers drought monitoring, and #other groups supporting tools. '
        'These catalogue labels reflect repository READMEs, declared topics and project descriptions.')


def version(raw):
    match = re.fullmatch(r'(?:main/)?v?(\d+\.\d+)(\.\d+)?([-+].+)?', raw)
    if not match:
        raise ValueError(f'Check release tag {raw}')
    return match[1] + (match[2] or '.0') + (match[3] or '')


def link(url, label):
    return f'<a href="{esc(url)}">{esc(label)}</a>'


def anchor(name):
    row = BY_NAME[name]
    return link(f"{AREAS[row['area']]}.html#{name}", row['title'])


def metadata(row):
    repo = ORG + '/' + row['name']
    links = [(repo, 'Code')]
    if row['readme']:
        links.append((repo + '#readme', 'README'))
    if 'docs' in row:
        links.append((row['docs'], 'Read the Docs' if '.readthedocs.io' in row['docs'] else 'Documentation'))
    if 'paper' in row:
        links.append((row['paper'], 'Paper'))
    kind = 'release' if 'release' in row else 'tag' if 'tag' in row else None
    if not kind:
        return links, None
    tag = row[kind]
    path = '/releases/tag/' if kind == 'release' else '/tree/'
    return links, (repo + path + quote(tag), kind.title() + ' ' + version(tag))


def card(row):
    name = row['name']
    links, release = metadata(row)
    badge = ''
    if release:
        badge = f'<span class="version" title="{esc(row.get("release") or row["tag"])}">{link(*release)}</span>'
    language = esc(row['language'] or '')
    area = AREAS[row['area']]
    related = ' · '.join(map(anchor, row.get('related', [])))
    if related:
        related = '<div class="related">Related &nbsp;' + related + '</div>'
    return f'''<article class="card" data-card id="{name}" data-language="{language}" data-docs="{int('docs' in row)}">
<div class="top"><h3>{link(links[0][0], row['title'])}</h3>{badge}</div>
<div class="meta">{name}{' · ' + language if language else ''} · <a href="{area}.html">#{area}</a></div>
<p>{esc(row['description'])}</p>
<div class="links">{''.join(link(*x) for x in links)}</div>{related}
</article>'''


def section(area, rows):
    key = AREAS[area]
    return f'''<section data-area id="{key}">
<h2><a href="{key}.html">{area}</a> <span>{len(rows)}</span></h2>
<div class="grid">{''.join(map(card, rows))}</div></section>'''


def workflows():
    groups = [
        ('hydrology', 'Hydro', [
            ('Prepare model inputs', 'Build terrain layers with {shygeo} and prepare weather data with {fp-hyde}. For station rainfall, explore {prism}.'),
            ('Run the models', 'Use {fp-hmc} with {hmc-dev} for runoff and routing. Use {fp-s3m} with {s3m-dev} for snow and glacier evolution.'),
            ('Check outputs', 'Use {hmc-debugger} to inspect model grids. Explore flood mapping with {flomart} and {reflex}.'),
            ('Reproduce a case study', 'Pair the workflows in {shybox} with the matching version of {shydata}. Check the example paths and model requirements in the README.')]),
        ('drought', 'Drought', [
            ('Collect', 'Use {door} to retrieve meteorological or satellite products for the selected period.'),
            ('Prepare', 'Use {dam} to process the datasets and align spatial grids and time intervals.'),
            ('Calculate indicators', 'Use {dryes} to calculate drought indices. Check the input units and reference period for each index.'),
            ('Coordinate the workflow', 'Use {d3tools} for common configuration, data access, time steps and logging across these packages.')])]
    out = ''
    for key, title, steps in groups:
        out += f'<section id="{key}"><h2>{title}</h2><ol>'
        for heading, text in steps:
            text = re.sub(r'{([\w-]+)}', lambda m: anchor(m[1]), text)
            out += f'<li><strong>{heading}</strong><p>{text}</p></li>'
        out += '</ol></section>'
    return out


def page(current, title, rows):
    nav = ''
    for label, key, count in [('All packages','index',len(ROWS))] + [
            (a,k,sum(r['area']==a for r in ROWS)) for a,k in AREAS.items()] + [('Workflows','workflows','')]:
        active = ' aria-current="page"' if key == current else ''
        nav += f'<a href="{key}.html"{active}>{label}<span>{count}</span></a>'
    sub = {'index':'CIMA Research Foundation · Open-source software',
           'hydrology':'Forecasting, catchment models, snow and flood mapping',
           'drought':'Data collection, processing and drought indicators',
           'other':'Earth observation, operations and training',
           'workflows':'Follow the packages from source data to model outputs'}[current]
    if current == 'workflows':
        content = workflows()
    else:
        languages = sorted({r['language'] for r in rows if r['language']})
        content = f'''<div class="filters" hidden>
<label class="search"><svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/></svg>
<input type="search" aria-label="Search packages" placeholder="Search by name, model or task"></label>
<select aria-label="Language or data"><option value="">All languages</option>{''.join('<option>'+esc(lang)+'</option>' for lang in languages)}</select>
<label class="check"><input type="checkbox"> With docs</label>
</div>
<div id="result" aria-live="polite"></div><button hidden id="clear">Clear filters</button>'''
        for a in AREAS:
            items = [r for r in rows if r['area']==a]
            if items:
                content += section(a, items)
    if current == 'index':
        content = ('<div class="shortcuts"><a href="hydrology.html">Hydro</a>'
                   '<a href="drought.html">Drought</a><a href="other.html">Supporting tools</a></div>'
                   + content + f'<details><summary>About the catalogue</summary><p>{RULE}</p>'
                   '<p>Release links open published GitHub releases. Tag links open a source snapshot. '
                   'Packages without either link have no recorded version. The documentation filter '
                   'selects packages with a dedicated documentation site.</p></details>')
    return f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · C-Hydro | CIMA Research Foundation</title>
<meta name="description" content="{sub}. Find package source code, READMEs, documentation and releases.">
<link rel="icon" href="assets/cima-logo-white.png">
<link rel="stylesheet" href="assets/styles.css"><script defer src="assets/site.js"></script>
</head><body>
<a class="skip" href="#content">Skip to content</a>
<aside><div class="brand"><a href="index.html"><img src="assets/cima-logo-white.png" alt="CIMA Research Foundation"><b>C-Hydro</b></a>
<button id="menu" aria-controls="navigation" aria-expanded="false" hidden>Menu</button></div>
<nav id="navigation" aria-label="Main"><h2>Catalogue</h2>{nav}
<h2>Resources</h2><a href="{ORG}">GitHub organization ↗</a>
<a href="https://www.cimafoundation.org/en/">CIMA Foundation ↗</a>
<a href="{SITE}/issues">Suggest an update ↗</a></nav></aside>
<main id="content">
<div class="crumb"><div><a href="index.html">C-Hydro</a> &nbsp; / &nbsp; {title}</div><a href="{SITE}/blob/main/catalogue.json">View on GitHub ↗</a></div>
<header class="hero"><img src="assets/CVA-170.jpg" alt="Alpine lake below snow-streaked mountain ridges">
<div><h1>{title}</h1><p>{sub}</p></div></header>
{content}
<footer>Maintained by <a href="https://www.cimafoundation.org/en/">CIMA Research Foundation</a> · <a href="{SITE}">Website source</a> · <a href="{SITE}/blob/main/REPOSITORIES_SUMMARY.md">Repository index</a></footer>
</main></body></html>
'''


def summary():
    text = '# C-Hydro repository index\n\n[Browse the catalogue](https://c-hydro.github.io/) · [Workflows](https://c-hydro.github.io/workflows.html)\n\n'
    text += RULE + '\n\n'
    for area in AREAS:
        text += f'## {area}\n\n'
        for row in ROWS:
            if row['area'] == area:
                links, release = metadata(row)
                if release:
                    links.append(release)
                text += f"- **{row['title']}** — {row['description']} " + ' · '.join(f'[{label}]({url})' for url,label in links) + '\n'
        text += '\n'
    return text.rstrip()+'\n'


if __name__ == '__main__':
    files = {'index.html': page('index','Hydro &amp; Drought',ROWS),
             'workflows.html': page('workflows','Workflows',[]),
             'REPOSITORIES_SUMMARY.md': summary()}
    for area, key in AREAS.items():
        files[key+'.html'] = page(key,area,[r for r in ROWS if r['area']==area])
    for name, body in files.items():
        path = ROOT / name
        if '--check' in sys.argv:
            if path.read_text() != body:
                sys.exit(f'{name} is stale. Run python3 build.py')
        else:
            path.write_text(body)
    print(f'{len(ROWS)} repositories across {len(AREAS)} areas')
