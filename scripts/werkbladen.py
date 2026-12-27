"""Knipt de werkbladen en bijlagen uit de PDF-versie van het werkboek.
Gebruik: python3 -I werkbladen.py werkboek.pdf meta.json static_dir data.json"""
import json, re, subprocess, sys
from pathlib import Path
from PIL import Image, ImageChops
pdf, meta, static, data = sys.argv[1], json.load(open(sys.argv[2])), Path(sys.argv[3]), sys.argv[4]
(static / 'werkboek').mkdir(parents=True, exist_ok=True)
(static / 'img' / 'werkboek').mkdir(parents=True, exist_ok=True)
npages = int(re.search(r'Pages:\s+(\d+)', subprocess.check_output(['pdfinfo', pdf], text=True)).group(1))
pages = {}
for i in range(1, npages + 1):
    t = subprocess.check_output(['pdftotext', '-f', str(i), '-l', str(i), '-layout', pdf, '-'], text=True)
    m = re.search(r'WERKBLAD — WORKSHOP (\w+)', t) or re.search(r'^\s*BIJLAGE ([AB]) —', t, re.M)
    if m and i > 5:
        pages.setdefault(m.group(1), i)
def slug(s):
    s = s.lower().replace('&', 'en')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')
items = []
for w in meta['workshops']:
    for b in w['werkbladen']:
        items.append({'code': b['code'], 'naam': b['naam'], 'workshop': w['nr'], 'titel': w['titel'], 'fase': w['fase'], 'doc': w['slug']})
for b in meta['bijlagen']:
    items.append({'code': b['code'], 'naam': b['titel'], 'workshop': None, 'titel': 'Bijlage ' + b['code'], 'fase': 'bijlage', 'doc': b['slug']})
files = []
for it in items:
    p = pages[it['code']]
    code = re.sub(r'^(\d+)', lambda m: m.group(1).zfill(2), it['code']).lower()
    base = (f"tobira-werkblad-{code}-{slug(it['naam'])}"
            if it['workshop'] else f"tobira-bijlage-{it['code'].lower()}-{slug(it['naam'])}")
    out = static / 'werkboek' / f'{base}.pdf'
    # pdftocairo schrijft de pagina opnieuw met alleen de gebruikte tekens van de lettertypen (klein bestand)
    subprocess.run(['pdftocairo', '-pdf', '-f', str(p), '-l', str(p), pdf, str(out)], check=True)
    png = static / 'img' / 'werkboek' / f'{base}.png'
    subprocess.run(['pdftoppm', '-r', '110', '-png', '-singlefile', '-f', str(p), '-l', str(p), pdf, str(png)[:-4]], check=True)
    im = Image.open(png).convert('RGB')
    bg = Image.new('RGB', im.size, (255, 255, 255))
    bbox = ImageChops.difference(im, bg).getbbox()
    if bbox:
        pad = 24
        im = im.crop((max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(im.width, bbox[2] + pad), min(im.height, bbox[3] + pad)))
    im.save(png)
    it.update({'pagina': p, 'pdf': f'werkboek/{base}.pdf', 'png': f'img/werkboek/{base}.png', 'breedte': im.width, 'hoogte': im.height})
    files.append(str(out))
bundel = static / 'werkboek' / 'tobira-werkbladen-compleet.pdf'
subprocess.run(['pdfunite', *files, str(bundel)], check=True)
json.dump({'bundel': 'werkboek/tobira-werkbladen-compleet.pdf', 'werkbladen': items}, open(data, 'w'), ensure_ascii=False, indent=1)
print(len(items), 'werkbladen', [it['pagina'] for it in items])
