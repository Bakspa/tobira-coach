"""Knipt de werkbladen en bijlagen uit de PDF-versie van het werkboek
en zet op elke pagina de bronvermelding en het copyright (zie merk.py).
Gebruik: python3 scripts/werkbladen.py werkboek.pdf meta.json static_dir data.json"""
import json, re, subprocess, sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
from merk import merk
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
    titel = f"Werkblad {it['code']}: {it['naam']}" if it['workshop'] else f"Bijlage {it['code']}: {it['naam']}"
    merk(str(out), f'{titel} · TOBIRA-werkboek')
    png = static / 'img' / 'werkboek' / f'{base}.png'
    subprocess.run(['pdftoppm', '-r', '110', '-png', '-singlefile', str(out), str(png)[:-4]], check=True)
    vol = Image.open(png).convert('RGB')
    voet_y = int(vol.height * (1 - 58 / 842))          # voetregel: onderste 58pt van A4
    rand_x = int(vol.width * (1 - 26 / 595))            # lichte tekst langs de rechterrand niet meetellen
    inhoud = vol.crop((0, 0, rand_x, voet_y))
    bbox = ImageChops.difference(inhoud, Image.new('RGB', inhoud.size, (255, 255, 255))).getbbox()
    pad = 24
    top, bodem = max(0, bbox[1] - pad), min(voet_y, bbox[3] + pad)
    boven = vol.crop((0, top, rand_x, bodem))
    voet = vol.crop((0, voet_y, rand_x, vol.height))
    im = Image.new('RGB', (rand_x, boven.height + voet.height), (255, 255, 255))
    im.paste(boven, (0, 0)); im.paste(voet, (0, boven.height))
    im.save(png)
    it.update({'pagina': p, 'pdf': f'werkboek/{base}.pdf', 'png': f'img/werkboek/{base}.png', 'breedte': im.width, 'hoogte': im.height})
    files.append(str(out))
bundel = static / 'werkboek' / 'tobira-werkbladen-compleet.pdf'
subprocess.run(['pdfunite', *files, str(bundel)], check=True)
merk(str(bundel), 'Alle werkbladen · TOBIRA-werkboek', stempel=False)
json.dump({'bundel': 'werkboek/tobira-werkbladen-compleet.pdf', 'werkbladen': items}, open(data, 'w'), ensure_ascii=False, indent=1)
print(len(items), 'werkbladen', [it['pagina'] for it in items])
