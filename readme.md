# tobira-coach

De site staat (tijdelijk) op **https://bakspa.github.io/tobira-coach/**.

Website van TOBIRA-Coaching: coaching en workshops voor leidinggevenden, in drie fasen (Inspireer, Motiveer, Activeer).
Gebouwd met [Docusaurus](https://docusaurus.io), met dezelfde opzet als [bakspa.nl](https://bakspa.nl), en gepubliceerd op GitHub Pages.
Kleuren en sfeer komen uit het boekontwerp *Leiderschap dat deuren opent*.

TOBIRA® is een geregistreerd Europees woordmerk (merknummer EM019361858). De vermelding staat in de footer (`docusaurus.config.js`) en met ® bovenaan de homepage (`inhoud/home.yml`).

## Teksten aanpassen

Alle teksten staan in gewone tekstbestanden. Je hoeft geen HTML of code aan te raken.

| Wat | Bestand |
|---|---|
| Homepage: hero, voordelen, het boek (IMA, TO/BI/RA), intro werkboek, het buddyboekje (met KOFFIE zonder OMA), het coachingprogramma, over mij, blogkaarten, FAQ, contact | [`inhoud/home.yml`](inhoud/home.yml) |
| Werkboek op de homepage: de workshopkaarten (titel, fase, hoofdstuk, duur, kernmodel, werkblad, pagina) | [`inhoud/werkboek.yml`](inhoud/werkboek.yml) |
| Werkboek-pagina's onder `/werkboek/`: overzicht, 12 workshops en 2 bijlagen | [`werkboek/`](werkboek/) (gemaakt uit het werkboek, zie hieronder) |
| Blogartikelen (blog staat nog uit, zie hieronder) | [`blog/`](blog/) (één `.md`-bestand per artikel) |

### Een taal- of tikfout herstellen, in je browser

1. Open het bestand op GitHub en klik op het potloodje (**Edit this file**).
2. Pas de tekst aan.
3. Klik op **Commit changes…**, kies *Create a new branch and start a pull request* en klik op **Propose changes**.
4. GitHub bouwt de site als controle. Groen vinkje? Klik **Merge pull request**. Binnen een paar minuten staat de wijziging live.

### Spelregels voor de `.yml`-bestanden

- Verander alleen de tekst achter de dubbele punt of na het streepje; laat de inspringing (spaties vooraan) staan.
- Bevat een tekst een dubbele punt (`:`) of begint hij met een aanhalingsteken, zet de hele tekst dan tussen aanhalingstekens: `tekst: "Let op: zo dus"`.
- In teksten werken **vet** (`**vet**`), *cursief* (`*cursief*`) en links (`[tekst](https://adres)`).

### Spelregels voor blogartikelen (`.md`)

- Bovenaan staat tussen `---` de informatie over het artikel: titel, adres (`slug`), omschrijving voor Google en LinkedIn, en de afbeelding.
- De datum in de bestandsnaam bepaalt alleen de volgorde; hij wordt nergens getoond.
- Alles boven `<!-- truncate -->` verschijnt als inleiding in het blogoverzicht.
- **Kernzin:** `<div className="citaat">` … `</div>`, met een lege regel erboven en eronder.
- **Faseblok** in de kleur van een fase: `<div className="fase-blok fase-to">` (of `fase-bi`, `fase-ra`).
- **Bolletjeslijst met amber stippen:** zet de lijst tussen `<div className="checks">` en `</div>`.
- **Bouwstenen:** `<Cta titel="…">tekst</Cta>` (blok met kennismakingsknop) en `<DeelOpLinkedIn tekst="Herkenbaar?" />`.
- Gebruik geen accolades `{ }` in gewone tekst; die betekenen iets speciaals.

### Blog aanzetten

De blog staat nog uit: er is geen menu-item, geen blogsectie op de homepage en de pagina's onder `/blog` worden niet gebouwd. Het eerste artikel staat al klaar in `blog/`. Aanzetten: zet in `docusaurus.config.js` `const BLOG_AAN = false;` op `true`.

### Nieuw blogartikel

1. Kopieer `blog/2026-12-06-waarom-tobira.md` naar `JJJJ-MM-DD-korte-titel.md` en pas de gegevens bovenaan aan.
2. Maak een illustratie (1200×627) in `static/img/blog/`. Het voorbeeld staat in [`illustraties/`](illustraties/) (`rsvg-convert bron.svg -o static/img/blog/naam.png`).
3. Zet het artikel bovenaan bij `blog: uitgelicht:` in `inhoud/home.yml` als het op de homepage moet staan (maximaal drie).

## Het werkboek bijwerken

De pagina's onder `/werkboek/` en de werkbladen (PDF) komen rechtstreeks uit het Word-bestand van het werkboek. Nieuwe versie van het werkboek? Maak alles opnieuw aan in plaats van de pagina's met de hand aan te passen:

```bash
# 1. PDF van het werkboek maken (of exporteer de PDF vanuit Word; dat geeft de mooiste werkbladen)
soffice --headless --convert-to pdf werkboek_TOBIRA_vX.docx

# 2. Pagina's maken in werkboek/ (de map wordt overschreven)
python3 scripts/werkboek2mdx.py werkboek_TOBIRA_vX.docx werkboek /tmp/werkboek-meta.json

# 3. Werkbladen knippen naar static/werkboek/ (PDF) en static/img/werkboek/ (voorbeeld)
rm -rf static/werkboek static/img/werkboek
python3 scripts/werkbladen.py werkboek_TOBIRA_vX.pdf /tmp/werkboek-meta.json static src/data/werkbladen.json
```

Op elke pagina van de werkbladen komt automatisch een voetregel met logo, copyright, de bronvermelding en www.tobira-coach.nl, plus een lichte bronvermelding langs de rechterrand; ook de PDF-eigenschappen (titel, auteur, copyright) worden ingevuld. Tekst en jaartal aanpassen: bovenaan `scripts/merk.py`.

Nodig: Python 3 met `python-docx`, `Pillow`, `pypdf` en `reportlab`, LibreOffice (stap 1) en poppler (`pdftotext`, `pdftoppm`, `pdftocairo`, `pdfunite`).

Het script herkent de vaste opbouw van het werkboek: `WORKSHOP n — titel` als hoofdstuk, de kop-tabel met tijdsduur, het blokkenschema, kaders voor materialen, voorbereiding en facilitatortips, de blokken met stappen, valkuilen, reflectievragen en `WERKBLAD — WORKSHOP n: naam`. Houd die opbouw aan in nieuwe versies.
Kijk daarna of de workshopkaarten in `inhoud/werkboek.yml` nog kloppen (duur, hoofdstuk, werkblad).

## Kleuren (uit het boekontwerp)

| Rol | Kleur |
|---|---|
| TO · Inspiratie | amber `#F8AA00` |
| BI · Motivatie | bruin `#633825` |
| RA · Activatie | oranje `#EC6711` |
| Accent ("Dit is de fase van …") | teal `#61AAA6` |
| Donker (omslag, hero, footer) | `#483A30` |
| Zachte vlakken | crème `#FFF5E9`, zand `#F6F3EF` |

Het boek gebruikt het lettertype Graphik (betaald); de site gebruikt de vrije, verwante Hanken Grotesk.
Alle kleuren staan bovenaan in [`src/css/custom.css`](src/css/custom.css).

## Publiceren op GitHub Pages

De site wordt gebouwd en gepubliceerd door GitHub Actions (`.github/workflows/deploy.yml`).

- *Settings → Pages → Build and deployment → Source* moet op **GitHub Actions** staan.
- Het adres staat in `docusaurus.config.js`: `url: 'https://bakspa.github.io'` en `baseUrl = '/tobira-coach/'`.

### Later: overstappen naar het eigen domein tobira-coach.nl

1. In `docusaurus.config.js`: `url: 'https://tobira-coach.nl'` en `const baseUrl = '/';`.
2. Maak het bestand `static/CNAME` met als enige regel `tobira-coach.nl`.
3. *Settings → Pages → Custom domain* op `tobira-coach.nl`, met **Enforce HTTPS** aan.
4. DNS bij de registrar: vier A-records voor `@` (185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153) en een CNAME-record `www` → `bakspa.github.io`.

## Lokaal bekijken (optioneel)

```bash
npm install
npm start        # ontwikkelserver op http://localhost:3000/tobira-coach/
npm run build    # bouwt de site in de map build/
```

## Structuur

| Map / bestand | Inhoud |
|---|---|
| `inhoud/` | Teksten van de homepage en de workshopkaarten |
| `werkboek/` | De werkboek-pagina's (gemaakt met `scripts/werkboek2mdx.py`) |
| `scripts/` | Scripts om het werkboek om te zetten naar pagina's en werkbladen |
| `blog/` | Blogartikelen |
| `static/img/` | Logo, boekomslag, foto, blogillustraties, voorbeelden van de werkbladen |
| `static/werkboek/` | De werkbladen als PDF |
| `illustraties/` | Bronbestanden (SVG) van logo en blogillustraties |
| `src/pages/index.js` | Opbouw van de homepage (leest `inhoud/`) |
| `src/components/`, `src/theme/` | Bouwstenen en aanpassingen aan Docusaurus |
| `src/css/custom.css` | Vormgeving (kleuren uit het boekontwerp) |
| `docusaurus.config.js` | Instellingen: menu, footer, adres van de site |
