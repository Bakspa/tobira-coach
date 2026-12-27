"""Zet het TOBIRA-werkboek (.docx) om naar MDX-pagina's voor Docusaurus.

Gebruik: python3 -I werkboek2mdx.py werkboek.docx uitvoermap/ meta.json
"""
import json
import re
import sys
from pathlib import Path

import docx
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

SRC, OUT, META = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
OUT.mkdir(parents=True, exist_ok=True)
doc = docx.Document(SRC)

# Pagina's van de werkbladen in de PDF-versie van het werkboek (zie werkbladen.py).
FASE = {'TO': 'to', 'BI': 'bi', 'RA': 'ra', 'INTERMEZZO': 'tobira'}
FASELABEL = {
    'to': 'TO · Voor de deur (Inspiratie)',
    'bi': 'BI · De deur openen (Motivatie)',
    'ra': 'RA · De drempel over (Activatie)',
    'tobira': 'Intermezzo · Het TOBIRA-gespreksmodel',
}


# Kortere webadressen voor workshops met een lange titel.
KORT = {6: 'waardebewust-leiden', 8: 'gedragsarchitectuur'}


def slugify(s):
    s = s.lower()
    for a, b in (('é', 'e'), ('ë', 'e'), ('ï', 'i'), ('ç', 'c'), ('&', 'en')):
        s = s.replace(a, b)
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s


def esc(t):
    """Maak gewone tekst veilig voor MDX/markdown."""
    t = t.replace('\\', '\\\\')
    for ch in '{}<>':
        t = t.replace(ch, {'{': '&#123;', '}': '&#125;', '<': '&lt;', '>': '&gt;'}[ch])
    t = t.replace('*', '\\*').replace('_', '\\_').replace('`', '\\`').replace('[', '\\[').replace(']', '\\]')
    return t


def para_md(p):
    """Paragraaf -> markdown met vet/cursief, aaneengesloten runs samengevoegd."""
    segs = []
    for r in p.runs:
        if not r.text:
            continue
        key = (bool(r.bold), bool(r.italic))
        if segs and segs[-1][0] == key:
            segs[-1][1] += r.text
        else:
            segs.append([key, r.text])
    out = ''
    for (b, i), t in segs:
        if not t.strip():
            out += ' ' if t else ''
            continue
        lead = t[:len(t) - len(t.lstrip())]
        trail = t[len(t.rstrip()):]
        core = esc(t.strip())
        if i:
            core = f'_{core}_'
        if b:
            core = f'**{core}**'
        out += (' ' if lead else '') + core + (' ' if trail else '')
    out = re.sub(r'[ \u00a0]{2,}', ' ', out).strip()
    # invullijnen (____) als nette lijn tonen
    out = re.sub(r'(\\_){4,}', '<span className="wb-lijn"></span>', out)
    return out


def is_list(p):
    return p._p.find('.//' + qn('w:numPr')) is not None or p.style.name == 'List Paragraph'


def fill_of(tc):
    s = tc.find('.//' + qn('w:shd'))
    return s.get(qn('w:fill')) if s is not None else None


def cells(tbl):
    res = []
    for row in tbl.rows:
        seen, r = set(), []
        for c in row.cells:
            if id(c._tc) in seen:
                continue
            seen.add(id(c._tc))
            r.append(c)
        res.append(r)
    return res


def blocks(container_el, parent):
    for el in container_el.iterchildren():
        tag = el.tag.split('}')[1]
        if tag == 'p':
            yield Paragraph(el, parent)
        elif tag == 'tbl':
            yield Table(el, parent)


def plain(cell):
    return '\n'.join(p.text for p in cell.paragraphs).strip()


def kader(cls, inner):
    return f'<div className="wb-kader {cls}">\n\n{inner.strip()}\n\n</div>\n'


def md_table(tbl, link=None):
    rows = cells(tbl)
    def cell_txt(c):
        parts = []
        for b in blocks(c._tc, c):
            if isinstance(b, Paragraph):
                s = para_md(b)
                if s:
                    parts.append(('• ' if is_list(b) else '') + s)
        return '<br />'.join(parts).replace('|', '\\|') or ' '
    out = []
    for i, r in enumerate(rows):
        vals = [cell_txt(c) for c in r]
        if link:
            vals = link(i, vals)
        vals = [re.sub(r'^\*\*(.*)\*\*$', r'\1', v) if i == 0 else v for v in vals]
        out.append('| ' + ' | '.join(vals) + ' |')
        if i == 0:
            out.append('|' + '---|' * len(vals))
    return '\n'.join(out) + '\n'


STAP_RE = re.compile(r'^(Blok|Deel|Fase)\s.+·\s*\d', re.S)


def content_md(container_el, parent, mode=''):
    """Inhoud van een cel of document-stuk -> markdown (recursief)."""
    out, lst = [], []
    def flush():
        if lst:
            out.append('\n'.join(lst) + '\n')
            lst.clear()
    first = True
    for b in blocks(container_el, parent):
        if isinstance(b, Paragraph):
            s = para_md(b)
            if not s:
                continue
            raw = b.text.strip()
            if is_list(b):
                lst.append('- ' + s)
                continue
            flush()
            if first and mode == 'stap' and STAP_RE.match(raw):
                titel, _, tijd = raw.partition('·')
                out.append(f'### {esc(titel.strip())}\n\n<p className="wb-tijd">{esc(tijd.strip())}</p>\n')
            elif mode == 'stap' and re.match(r'^Stap \d', raw) and s.startswith('**') and s.endswith('**'):
                out.append(f'#### {esc(raw.strip())}\n')
            else:
                out.append(s + '\n')
        else:
            flush()
            out.append(table_md(b, nested=True))
        first = False
    flush()
    return '\n'.join(out)


def table_md(tbl, nested=False, section=''):
    rows = cells(tbl)
    nr, nc = len(rows), max(len(r) for r in rows)
    first = rows[0][0]
    txt = plain(first)
    # 2x2 kop met tijdsduur, deelnemers, setting, hoofdstuk
    if 'Tijdsduur' in txt:
        items = []
        for r in rows:
            for c in r:
                k, _, v = plain(c).partition(':')
                k = re.sub(r'^[^\wÀ-ÿ]+', '', k).strip()
                items.append(f'<div><span>{esc(k)}</span>{esc(" ".join(v.split()))}</div>')
        return '<div className="wb-meta">\n' + '\n'.join(items) + '\n</div>\n'
    # Reflectievragen: elke cel is een vraag
    if section == 'reflectie' and nc == 1 and not txt.startswith('Neem de tijd'):
        out = []
        for r in rows:
            c = r[0]
            ps = [p for p in c.paragraphs if p.text.strip()]
            if not ps:
                continue
            q = esc(' '.join(ps[0].text.split()))
            rest = '\n\n'.join(para_md(p) for p in ps[1:])
            out.append(f'<div className="wb-vraag">\n\n**{q}**\n\n{rest}\n\n</div>\n')
        return '\n'.join(out)
    # Eén cel met alleen een tabel erin (valkuilen)
    if nr == 1 and nc == 1:
        inner = list(blocks(first._tc, first))
        tbls = [b for b in inner if isinstance(b, Table)]
        if tbls and not any(isinstance(b, Paragraph) and b.text.strip() for b in inner):
            return md_table(tbls[0])
    if nc == 1:
        out = []
        for r in rows:
            c = r[0]
            t = plain(c)
            f = fill_of(c._tc) or ''
            if not t:
                continue
            if t.startswith('💡'):
                out.append(kader('wb-tip', content_md(c._tc, c)))
            elif STAP_RE.match(t):
                out.append(f'<div className="wb-stap">\n\n{content_md(c._tc, c, mode="stap")}\n</div>\n')
            elif re.match(r'^Pauze', t):
                out.append(f'<p className="wb-pauze">{esc(" ".join(t.split()))}</p>\n')
            elif t.startswith('📋'):
                out.append(kader('wb-materialen', content_md(c._tc, c)))
            elif t.startswith('Voorbereiding'):
                out.append(kader('wb-voorbereiding', content_md(c._tc, c)))
            elif nested:
                out.append(kader('wb-voorbeeld', content_md(c._tc, c)))
            elif f.upper() in ('D6E4F0', 'DAEEF3'):
                out.append(kader('wb-info', content_md(c._tc, c)))
            elif f.upper() in ('FDE9D4', 'FDEADA'):
                out.append(kader('wb-oranje', content_md(c._tc, c)))
            else:
                out.append(kader('wb-grijs', content_md(c._tc, c)))
        return '\n'.join(out)
    return md_table(tbl)


# ---------- Document in stukken knippen ----------
body = doc.element.body
secties = []  # (soort, titel, [blokken])
cur = None
for b in blocks(body, doc._body):
    if isinstance(b, Paragraph) and b.style.name == 'Heading 1':
        cur = {'h1': b.text.strip(), 'items': []}
        secties.append(cur)
    elif cur is not None:
        cur['items'].append(b)

meta = {'workshops': [], 'bijlagen': []}


def render_items(items, page):
    out, section, werkblad = [], '', None
    for b in items:
        if isinstance(b, Paragraph):
            st = b.style.name
            t = b.text.strip()
            if not t:
                continue
            if st == 'Heading 2':
                m = re.match(r'WERKBLAD — WORKSHOP (\w+): (.+)', t)
                if m:
                    werkblad = {'code': m.group(1), 'naam': m.group(2).strip()}
                    page['werkbladen'].append(werkblad)
                    section = 'werkblad'
                    out.append(f'## Werkblad {esc(m.group(1))}: {esc(werkblad["naam"])}\n\n'
                               f'<Werkblad code="{m.group(1)}" naam="{werkblad["naam"].replace(chr(34), "")}" />\n')
                    continue
                section = 'reflectie' if t.startswith('Reflectievragen') else ''
                out.append(f'## {esc(t)}\n')
            elif section == 'werkblad':
                continue
            elif st == 'Heading 3':
                out.append(f'### {esc(t)}\n')
            elif is_list(b):
                out.append('- ' + para_md(b))
            else:
                s = para_md(b)
                if section == 'reflectie' and t.startswith('Neem de tijd'):
                    out.append(kader('wb-info', s))
                elif t == 'Voorbereiding facilitator':
                    out.append(f'### Voorbereiding facilitator\n')
                else:
                    out.append(s + '\n')
        else:
            if section == 'werkblad':
                continue
            out.append(table_md(b, section=section))
    # lijstitems aan elkaar plakken
    txt = '\n'.join(out)
    return tidy(txt)


def tidy(txt):
    # na een lijst altijd een lege regel, en nooit meer dan één lege regel
    txt = re.sub(r'(\n- [^\n]*)\n(?!- |\n)', r'\1\n\n', txt)
    return re.sub(r'\n{3,}', '\n\n', txt)


def front(d):
    return '---\n' + '\n'.join(f'{k}: {json.dumps(v, ensure_ascii=False)}' for k, v in d.items()) + '\n---\n\n'


for s in secties:
    h1 = s['h1']
    m = re.match(r'WORKSHOP (\d+) — (.+)', h1)
    if m:
        nr = int(m.group(1))
        titel = m.group(2).strip()
        if titel.upper().startswith('INTERMEZZO'):
            titel = 'Intermezzo: ' + titel.split('—', 1)[1].strip()
        items = s['items']
        # fase + ondertitel: losse alinea's of een 1x1-tabel vóór de kop-tabel
        kop = []
        while items and not (isinstance(items[0], Table) and 'Tijdsduur' in plain(cells(items[0])[0][0])):
            b = items.pop(0)
            if isinstance(b, Paragraph):
                if b.text.strip():
                    kop.append(b.text.strip())
            else:
                kop += [p.text.strip() for p in cells(b)[0][0].paragraphs if p.text.strip()]
        fase = 'tobira'
        tagline = ''
        for k in kop:
            w = k.split(':')[0].split()[0].upper() if k else ''
            if w in FASE and (':' in k or w == 'INTERMEZZO') and len(k) < 60:
                fase = FASE[w]
            elif not tagline:
                tagline = k
        metatab = cells(items[0])
        info = {}
        for r in metatab:
            for c in r:
                k, _, v = plain(c).partition(':')
                info[re.sub(r'^[^\wÀ-ÿ]+', '', k).strip().lower()] = ' '.join(v.split())
        kort = KORT.get(nr) or slugify(titel.replace('Intermezzo: ', ''))
        slug = f'{nr}-{kort}'
        page = {'nr': nr, 'titel': titel, 'fase': fase, 'tagline': tagline, 'slug': slug,
                'duur': info.get('tijdsduur', ''), 'deelnemers': info.get('deelnemers', ''),
                'hoofdstuk': info.get('hoofdstuk', ''), 'werkbladen': []}
        body_md = render_items(items, page)
        fm = {'title': f'Workshop {nr} — {titel}', 'sidebar_label': f'{nr}. {titel}', 'sidebar_position': nr + 1,
              'slug': slug, 'description': tagline}
        head = (f'<p className="wb-fase wb-fase-{fase}">{FASELABEL[fase]}</p>\n\n'
                f'<p className="wb-tagline">{esc(tagline)}</p>\n\n')
        (OUT / f'{nr:02d}-{slug.split("-", 1)[1]}.mdx').write_text(front(fm) + head + body_md + '\n<Bronvermelding />\n', encoding='utf-8')
        meta['workshops'].append(page)
    elif h1.startswith('BIJLAGE'):
        code = h1.split()[1]
        titel = h1.split('—', 1)[1].strip()
        page = {'werkbladen': []}
        body_md = render_items(s['items'], page)
        slug = f'bijlage-{code.lower()}'
        fm = {'title': f'Bijlage {code}: {titel}', 'sidebar_label': f'Bijlage {code}: {titel}',
              'sidebar_position': 20 + ord(code) - 64, 'slug': slug}
        dl = f'<Werkblad code="{code}" naam="{titel}" bijlage />\n\n'
        (OUT / f'{slug}.mdx').write_text(front(fm) + dl + body_md + '\n<Bronvermelding />\n', encoding='utf-8')
        meta['bijlagen'].append({'code': code, 'titel': titel, 'slug': slug})
    elif h1.startswith('Hoe gebruik'):
        meta['intro_items'] = True
        s['_intro'] = True
        intro = s

# ---------- Overzichtspagina ----------
lookup = {str(w['nr']): w for w in meta['workshops']}


def link(i, vals):
    if i == 0:
        return vals
    nr = re.sub(r'\D', '', vals[0])
    if nr in lookup:
        w = lookup[nr]
        vals[2] = f'[{esc(w["titel"])}](./{int(nr):02d}-{w["slug"].split("-", 1)[1]}.mdx)'
    return vals


out = []
for b in intro['items']:
    if isinstance(b, Paragraph):
        t = b.text.strip()
        if not t:
            continue
        if b.style.name == 'Heading 2':
            out.append(f'## {esc(t)}\n')
        elif is_list(b):
            out.append('- ' + para_md(b))
        else:
            out.append(para_md(b) + '\n')
    else:
        rows = cells(b)
        if len(rows) > 3 and len(rows[0]) >= 4:
            out.append(md_table(b, link=link))
        else:
            out.append(table_md(b))
txt = '\n'.join(out)
txt = tidy(txt)
fm = {'title': 'Het werkboek', 'sidebar_label': 'Overzicht', 'sidebar_position': 1, 'slug': '/',
      'description': 'Het werkboek bij TOBIRA – Leiderschap dat deuren opent: twaalf workshops met stap-voor-stap facilitatorinstructies, reflectievragen en werkbladen om te downloaden.'}
(OUT / 'index.mdx').write_text(front(fm) + '<WerkboekKop />\n\n## Hoe gebruik je dit werkboek?\n\n' + txt
                               + '\n## Werkbladen downloaden\n\n<Downloads />\n\n<Bronvermelding />\n', encoding='utf-8')
json.dump(meta, open(META, 'w'), ensure_ascii=False, indent=1)
print(len(meta['workshops']), 'workshops,', len(meta['bijlagen']), 'bijlagen')
