"""Zet de bronvermelding en het copyright van TOBIRA op elke pagina van een PDF.

Onderaan elke pagina komt een voetregel met logo, copyright en www.tobira-coach.nl,
en langs de rechterrand een lichte bronvermelding. Ook de PDF-eigenschappen
(titel, auteur, copyright) worden ingevuld.

Gebruik als los script:  python3 scripts/merk.py bestand.pdf "Titel van het werkblad"
"""
import io
import sys
from datetime import date

from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas

JAAR = date.today().year
AUTEUR = 'Willem-Peter Perquin'
SITE = 'www.tobira-coach.nl'
BOEK = 'TOBIRA – Leiderschap dat deuren opent'
REGEL_1 = f'© {JAAR} {AUTEUR} · Uit het werkboek bij {BOEK}'
REGEL_2 = ('Gebruik en vermenigvuldiging alleen met bronvermelding. '
           'TOBIRA® is een geregistreerd Europees woordmerk (EM019361858).')
RAND = f'© {JAAR} TOBIRA-Coaching · {AUTEUR} · {SITE}'

AMBER, BRUIN, ORANJE = HexColor('#f8aa00'), HexColor('#633825'), HexColor('#ec6711')
DONKER, GRIJS, LICHT = HexColor('#483a30'), HexColor('#7a6c62'), HexColor('#c9bdb2')


def _deurtje(c, x, y, h):
    """Klein TOBIRA-deurtje (zelfde vorm als het logo)."""
    w = h * 0.6
    c.setFillColor(AMBER)
    c.rect(x + h * 0.25, y, w, h, stroke=0, fill=1)
    p = c.beginPath()
    p.moveTo(x + h * 0.25, y + h)
    p.lineTo(x, y + h * 0.9)
    p.lineTo(x, y + h * 0.06)
    p.lineTo(x + h * 0.25, y)
    p.close()
    c.setFillColor(BRUIN)
    c.drawPath(p, stroke=0, fill=1)


def _overlay(breedte, hoogte):
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(breedte, hoogte))
    marge = 36
    # lijn boven de voetregel
    c.setStrokeColor(AMBER)
    c.setLineWidth(1.2)
    c.line(marge, 50, breedte - marge, 50)
    # logo: deurtje + TOBIRA in de drie kleuren
    _deurtje(c, marge, 26, 17)
    x = marge + 20
    c.setFont('Helvetica-Bold', 11)
    for deel, kleur in (('TO', AMBER), ('BI', BRUIN), ('RA', ORANJE)):
        c.setFillColor(kleur)
        c.drawString(x, 33, deel)
        x += c.stringWidth(deel, 'Helvetica-Bold', 11)
    c.setFillColor(DONKER)
    c.setFont('Helvetica', 6)
    c.drawString(x + 1.5, 37.5, '®')
    # tekst
    tx = marge + 78
    c.setFillColor(DONKER)
    c.setFont('Helvetica-Bold', 7.5)
    c.drawString(tx, 37, REGEL_1)
    c.setFillColor(GRIJS)
    c.setFont('Helvetica', 6.5)
    c.drawString(tx, 27, REGEL_2)
    # website rechts
    c.setFillColor(ORANJE)
    c.setFont('Helvetica-Bold', 9)
    c.drawRightString(breedte - marge, 33, SITE)
    c.linkURL('https://' + SITE, (breedte - marge - 100, 26, breedte - marge, 46), relative=0)
    # lichte bronvermelding langs de rechterrand
    c.saveState()
    c.translate(breedte - 16, hoogte / 2)
    c.rotate(90)
    c.setFillColor(LICHT)
    c.setFont('Helvetica', 7)
    c.drawCentredString(0, 0, RAND)
    c.restoreState()
    c.save()
    buf.seek(0)
    return PdfReader(buf).pages[0]


def merk(pad, titel, stempel=True):
    """Voetregel op elke pagina (stempel=False: alleen de PDF-eigenschappen)."""
    lezer = PdfReader(pad)
    schrijver = PdfWriter()
    for pagina in lezer.pages:
        if stempel:
            b, h = float(pagina.mediabox.width), float(pagina.mediabox.height)
            pagina.merge_page(_overlay(b, h))
        schrijver.add_page(pagina)
    schrijver.add_metadata({
        '/Title': titel,
        '/Author': AUTEUR,
        '/Subject': f'Werkblad uit het werkboek bij {BOEK}',
        '/Keywords': 'TOBIRA, werkboek, werkblad, leiderschap, tobira-coach.nl',
        '/Creator': f'TOBIRA-Coaching · {SITE}',
        '/Copyright': f'© {JAAR} {AUTEUR}. Gebruik en vermenigvuldiging alleen met bronvermelding.',
    })
    with open(pad, 'wb') as f:
        schrijver.write(f)


if __name__ == '__main__':
    merk(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'TOBIRA-werkblad')
