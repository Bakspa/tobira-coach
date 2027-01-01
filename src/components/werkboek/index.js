import React from 'react';
import Link from '@docusaurus/Link';
import useBaseUrl from '@docusaurus/useBaseUrl';
import data from '@site/src/data/werkbladen.json';

// Bouwstenen voor de werkboekpagina's. De lijst met werkbladen (src/data/werkbladen.json)
// wordt gemaakt met scripts/werkbladen.py.

function PdfLink({href, children, className = 'btn'}) {
  // Een gewone <a>: PDF's staan in static/ en hoeven niet door de router.
  return <a className={className} href={useBaseUrl(href)} download>{children}</a>;
}

// Voorbeeld + downloadknop van één werkblad. Gebruik: <Werkblad code="1" />
export function Werkblad({code}) {
  const w = data.werkbladen.find((x) => x.code === code);
  const png = useBaseUrl(w ? w.png : '');
  const pdf = useBaseUrl(w ? w.pdf : '');
  if (!w) return null;
  return (
    <div className="wb-download">
      <a href={pdf} className="wb-download-voorbeeld" download aria-label={`Download ${w.naam} (PDF)`}>
        <img src={png} alt={`Voorbeeld van het werkblad ${w.naam}`} width={w.breedte} height={w.hoogte} loading="lazy" />
      </a>
      <div className="wb-download-tekst">
        <p>Print het werkblad bij voorkeur op <strong>A3</strong> (A4 kan ook, maar geeft minder schrijfruimte). Eén los vel per deelnemer, zodat iedereen het mee naar huis kan nemen.</p>
        <p className="wb-download-bron">Onderaan elk werkblad staat de bronvermelding. Laat die staan als je het werkblad gebruikt of doorgeeft.</p>
        <PdfLink href={w.pdf}>Download werkblad (PDF)</PdfLink>
      </div>
    </div>
  );
}

const FASE = {to: 'TO · Inspiratie', bi: 'BI · Motivatie', tobira: 'Intermezzo', ra: 'RA · Activatie', bijlage: 'Bijlage'};

// Alle werkbladen in één lijst, plus de complete bundel. Gebruik: <Downloads />
export function Downloads() {
  return (
    <div className="wb-downloads">
      <div className="wb-bundel">
        <div>
          <strong>Alle werkbladen in één PDF</strong>
          <span>{data.werkbladen.length} pagina's: de werkbladen van alle workshops en de twee bijlagen.</span>
        </div>
        <PdfLink href={data.bundel}>Download alles (PDF)</PdfLink>
      </div>
      <ul className="wb-lijst">
        {data.werkbladen.map((w) => (
          <li key={w.code} className={'fase-' + w.fase}>
            <span className="tag">{FASE[w.fase]}</span>
            <span className="wb-lijst-naam">
              <strong>{w.workshop ? `Werkblad ${w.code}` : w.titel}</strong> {w.naam}
            </span>
            <span className="wb-lijst-acties">
              <Link to={`/werkboek/${w.doc}/`}>{w.workshop ? 'Workshop' : 'Bekijk'}</Link>
              <PdfLink href={w.pdf} className="wb-pdf">PDF</PdfLink>
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}

// Kop bovenaan de overzichtspagina van het werkboek.
export function WerkboekKop() {
  return (
    <div className="wb-kop">
      <p className="wb-kop-sub"><em>“Inspireer, Motiveer en Activeer”</em></p>
      <p>Het online werkboek hoort bij het boek <strong>TOBIRA – Leiderschap dat deuren opent</strong>. Voor HR-professionals, facilitators en leidinggevenden.</p>
      <ul className="wb-kop-feiten">
        <li><strong>12</strong> workshops</li>
        <li><strong>15</strong> werkbladen en templates</li>
        <li><strong>3</strong> fasen: TO · BI · RA</li>
      </ul>
      <div className="cta-row">
        <Link className="btn" to="/werkboek/1-mijn-johari-window/">Begin bij workshop 1</Link>
        <a className="btn btn-ghost" href="#werkbladen-downloaden">Naar de downloads</a>
      </div>
    </div>
  );
}

// Copyright en bronvermelding onderaan elke werkboekpagina.
export function Bronvermelding() {
  const jaar = new Date().getFullYear();
  return (
    <aside className="wb-bron">
      <p><strong>© {jaar} TOBIRA-Coaching</strong> · Uit het werkboek bij <em>TOBIRA – Leiderschap dat deuren opent</em>.</p>
      <p>Gebruik en vermenigvuldiging van teksten en werkbladen alleen met bronvermelding: <strong>TOBIRA-werkboek, www.tobira-coach.nl</strong>. TOBIRA® is een geregistreerd Europees woordmerk (EM019361858).</p>
    </aside>
  );
}
