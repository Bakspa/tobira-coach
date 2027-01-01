import React, {useState} from 'react';
import Layout from '@theme/Layout';
import Link from '@docusaurus/Link';
import useBaseUrl from '@docusaurus/useBaseUrl';
import {usePluginData} from '@docusaurus/useGlobalData';
import useBrokenLinks from '@docusaurus/useBrokenLinks';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Tekst from '@site/src/components/Tekst';

// De opbouw van de homepage. Alle teksten staan in inhoud/home.yml
// en de workshops van het werkboek in inhoud/werkboek.yml.

const LABELS = {to: 'TO · Inspiratie', bi: 'BI · Motivatie', tobira: 'Intermezzo', ra: 'RA · Activatie'};
const FILTERS = [
  ['all', 'Alles'], ['to', 'TO · Voor de deur'], ['bi', 'BI · De deur openen'],
  ['tobira', 'Het TOBIRA-gesprek'], ['ra', 'RA · De drempel over'],
];

function Kop({eyebrow, titel, intro, as: H = 'h2'}) {
  return (
    <header className="section-head">
      {eyebrow && <p className="eyebrow">{eyebrow}</p>}
      <H><Tekst>{titel}</Tekst></H>
      {intro && <p><Tekst>{intro}</Tekst></p>}
    </header>
  );
}

// Een deur die op een kier staat, met TO / BI / RA in het licht erachter.
function Deur() {
  return (
    <svg viewBox="0 0 400 400" role="img">
      <defs>
        <linearGradient id="licht" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#f8aa00" />
          <stop offset="1" stopColor="#ec6711" />
        </linearGradient>
        <linearGradient id="vloer" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#f8aa00" stopOpacity=".45" />
          <stop offset="1" stopColor="#f8aa00" stopOpacity="0" />
        </linearGradient>
      </defs>
      <polygon points="150,340 300,340 380,398 70,398" fill="url(#vloer)" />
      <rect x="150" y="40" width="150" height="300" fill="url(#licht)" />
      <g className="deur-letters" fontFamily="'Hanken Grotesk', sans-serif" fontWeight="800" fill="#483a30" textAnchor="middle">
        <text x="225" y="128" fontSize="78">TO</text>
        <text x="225" y="222" fontSize="78">BI</text>
        <text x="225" y="316" fontSize="78">RA</text>
      </g>
      <rect x="150" y="40" width="150" height="300" fill="none" stroke="#fff5e9" strokeOpacity=".35" strokeWidth="3" />
      <polygon className="deur-blad" points="150,40 88,66 88,322 150,340" fill="#633825" stroke="#7a4a33" strokeWidth="2" />
      <circle cx="102" cy="198" r="6" fill="#f8aa00" />
    </svg>
  );
}

function Hero({h}) {
  return (
    <section className="tb-hero" id="top">
      <div className="wrap hero-grid">
        <div>
          <p className="eyebrow">{h.eyebrow}</p>
          <h1><Tekst>{h.titel}</Tekst></h1>
          <p className="lead"><Tekst>{h.intro}</Tekst></p>
          <div className="cta-row">
            <Link className="btn" to={h.knop_link}>{h.knop}</Link>
            <Link className="btn btn-ghost" to={h.knop_tweede_link}>{h.knop_tweede}</Link>
          </div>
          <ul className="badges" aria-label="De drie fasen">
            {(h.rollen || []).map((r) => <li key={r}>{r}</li>)}
          </ul>
        </div>
        <figure className="hero-art" aria-hidden="true"><Deur /></figure>
      </div>
    </section>
  );
}

function Boek({b}) {
  return (
    <section id="boek" className="section">
      <div className="wrap">
        <div className="boek-intro">
          <img className="boek-omslag" src={useBaseUrl(b.omslag)} alt={b.omslag_tekst} width="520" height="734" loading="lazy" />
          <div>
            <p className="eyebrow">{b.eyebrow}</p>
            <h2><Tekst>{b.titel}</Tekst></h2>
            {b.alineas.map((a, i) => <p key={i}><Tekst>{a}</Tekst></p>)}
          </div>
        </div>
        <div className="fase-grid">
          {b.fasen.map((f) => (
            <article key={f.letters} className={'fase fase-' + f.kleur}>
              <span className="fase-letters" aria-hidden="true">{f.letters}</span>
              <h3>{f.titel}</h3>
              <p className="fase-naam">{f.fase} · {f.hoofdstukken}</p>
              <p><Tekst>{f.tekst}</Tekst></p>
            </article>
          ))}
        </div>
        {b.slot && <p className="slotzin">{b.slot}</p>}
      </div>
    </section>
  );
}

function Werkboek({w, lijst}) {
  const [filter, setFilter] = useState('all');
  const zichtbaar = lijst.filter((c) => filter === 'all' || c.fase === filter);
  return (
    <section id="werkboek" className="section section-alt">
      <div className="wrap">
        <Kop {...w} />
        <div className="filters" role="group" aria-label="Filter op fase">
          {FILTERS.map(([k, label]) => (
            <button key={k} type="button" className={'chip' + (filter === k ? ' is-active' : '')} onClick={() => setFilter(k)}>{label}</button>
          ))}
        </div>
        <div className="course-grid" aria-live="polite">
          {zichtbaar.map((c) => (
            <article key={c.nummer} className={'course fase-' + c.fase}>
              <div className="course-top">
                <span className="tag">{LABELS[c.fase] || c.fase}</span>
                <span className="days">{c.duur}</span>
              </div>
              <p className="course-nr">Workshop {c.nummer} · {c.hoofdstuk}</p>
              <h3>{c.titel}</h3>
              <p className="course-text">{c.tekst}</p>
              <p className="cert">Kernmodel: {c.kernmodel}<br />Werkblad: {c.werkblad}</p>
              <Link className="link" to={`/werkboek/${c.pagina}/`}>Bekijk de workshop →</Link>
            </article>
          ))}
        </div>
        {w.noot && <p className="note"><Tekst>{w.noot}</Tekst></p>}
        {w.knop && <p><Link className="btn" to="/werkboek/">{w.knop}</Link></p>}
      </div>
    </section>
  );
}

function Buddyboekje({b}) {
  const k = b.koffie;
  return (
    <section id="buddyboekje" className="section">
      <div className="wrap">
        <Kop eyebrow={b.eyebrow} titel={b.titel} intro={b.intro} />
        <p className="buddy-uitleg"><Tekst>{b.uitleg}</Tekst></p>
        <ul className="buddy-kaarten">
          {b.kaarten.map((c) => (
            <li key={c.titel} className={'buddy-' + c.kleur}><strong>{c.titel}</strong><span>{c.tekst}</span></li>
          ))}
        </ul>
        <div className="koffie">
          <div className="koffie-tekst">
            <h3><Tekst>{k.titel}</Tekst></h3>
            <p><Tekst>{k.tekst}</Tekst></p>
            {k.koppeling && <p><Tekst>{k.koppeling}</Tekst></p>}
            <p className="koffie-slot"><Tekst>{k.slot}</Tekst></p>
          </div>
          <ol className="koffie-letters">
            {k.letters.map((l, i) => (
              <li key={i}><span className="koffie-letter" aria-hidden="true">{l.letter}</span><div><strong>{l.woord}</strong><span>{l.vraag}</span>{l.stap && <em className="koffie-stap">{l.stap}</em>}</div></li>
            ))}
          </ol>
        </div>
      </div>
    </section>
  );
}

function Coaching({c}) {
  return (
    <section id="coaching" className="section section-alt">
      <div className="wrap">
        <Kop eyebrow={c.eyebrow} titel={c.titel} intro={c.intro} />
        <p className="coaching-uitleg"><Tekst>{c.uitleg}</Tekst></p>
        <ul className="coaching-voor">
          {c.voor.map((v) => <li key={v.titel}><strong>{v.titel}</strong><span>{v.tekst}</span></li>)}
        </ul>
        <p><Link className="btn" to="#contact">{c.knop}</Link></p>
      </div>
    </section>
  );
}

function Over({o}) {
  return (
    <section id="over" className="section section-dark">
      <div className="wrap over-grid">
        <img className="portrait" src={useBaseUrl(o.foto)} alt={o.foto_tekst} width="180" height="180" />
        <div>
          <p className="eyebrow">{o.eyebrow}</p>
          <h2>{o.titel}</h2>
          {o.alineas.map((a, i) => <p key={i}><Tekst>{a}</Tekst></p>)}
        </div>
        <ul className="facts">
          {o.feiten.map((f) => <li key={f.titel}><strong>{f.titel}</strong><span>{f.tekst}</span></li>)}
        </ul>
      </div>
    </section>
  );
}

function BlogKaart({b}) {
  return (
    <Link className="post-card" to={b.link}>
      <img src={useBaseUrl(b.afbeelding)} alt="" width="1200" height="627" loading="lazy" />
      <div className="post-card-body">
        <p className="post-meta">{b.categorie}</p>
        <h3>{b.titel}</h3>
        <p>{b.tekst}</p>
      </div>
    </Link>
  );
}

function Blog({b, linkedin}) {
  const lijst = b.uitgelicht || [];
  return (
    <section id="blog" className="section section-alt">
      <div className="wrap">
        <Kop {...b} />
        {lijst.length > 0
          ? <div className="post-grid">{lijst.map((p) => <BlogKaart key={p.link} b={p} />)}</div>
          : <p className="note">Binnenkort verschijnen hier de eerste artikelen.</p>}
        <p className="note"><Link to="/blog">Alle artikelen</Link> · <a href={linkedin} rel="noopener noreferrer">Volg mij op LinkedIn</a></p>
      </div>
    </section>
  );
}

function Faq({f}) {
  return (
    <section id="faq" className="section faq">
      <div className="wrap narrow">
        <Kop {...f} />
        {f.vragen.map((q) => (
          <details key={q.vraag}>
            <summary>{q.vraag}</summary>
            <p><Tekst>{q.antwoord}</Tekst></p>
          </details>
        ))}
      </div>
    </section>
  );
}

function Contact({c, werkboek, gekozen, setGekozen}) {
  function verstuur(e) {
    e.preventDefault();
    const form = e.currentTarget;
    if (!form.reportValidity()) return;
    const d = new FormData(form);
    const subject = 'TOBIRA: ' + (d.get('onderwerp') || 'vraag');
    const body = [
      'Naam: ' + d.get('naam'), 'Organisatie: ' + d.get('organisatie'), 'E-mail: ' + d.get('email'),
      'Onderwerp: ' + (d.get('onderwerp') || 'algemeen'), '', d.get('bericht'),
    ].join('\n');
    window.location.href = `mailto:${c.email}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
  }
  return (
    <section id="contact" className="section">
      <div className="wrap contact-grid">
        <div>
          <p className="eyebrow">{c.eyebrow}</p>
          <h2>{c.titel}</h2>
          <p><Tekst>{c.intro}</Tekst></p>
          <p className="contact-line"><a href={`mailto:${c.email}`}>{c.email}</a></p>
          <p className="contact-line"><a href={c.linkedin} rel="noopener noreferrer">LinkedIn</a></p>
        </div>
        <form className="form" noValidate onSubmit={verstuur}>
          <label>Naam<input name="naam" required autoComplete="name" /></label>
          <label>Organisatie<input name="organisatie" autoComplete="organization" /></label>
          <label>E-mail<input name="email" type="email" required autoComplete="email" /></label>
          <label>Onderwerp
            <select name="onderwerp" value={gekozen} onChange={(e) => setGekozen(e.target.value)}>
              <option value="">Algemene vraag</option>
              <option>Het boek</option>
              <option>Het werkboek</option>
              <option>Het buddyboekje</option>
              <option>Het TOBIRA-coachingprogramma</option>
              {werkboek.map((t) => <option key={t.nummer}>{`Workshop ${t.nummer}: ${t.titel}`}</option>)}
            </select>
          </label>
          <label>Je vraag of bericht<textarea name="bericht" rows="5" required /></label>
          <button className="btn" type="submit">Verstuur via e-mail</button>
          <p className="form-hint">Dit opent je e-mailprogramma met een vooraf ingevuld bericht.</p>
        </form>
      </div>
    </section>
  );
}

const ANKERS = ['top', 'boek', 'werkboek', 'buddyboekje', 'coaching', 'over', 'blog', 'faq', 'contact'];

export default function Home() {
  const {home, werkboek} = usePluginData('tobira-inhoud');
  const brokenLinks = useBrokenLinks();
  ANKERS.forEach((a) => brokenLinks.collectAnchor(a));
  const {siteConfig} = useDocusaurusContext();
  const blogAan = siteConfig.customFields.blogAan;
  const [gekozen, setGekozen] = useState('');
  return (
    <Layout
      title="Leiderschap dat deuren opent"
      description="TOBIRA – Leiderschap dat deuren opent. Het boek, het online werkboek en het buddyboekje die leidinggevenden helpen uit hun ivoren toren te stappen en medewerkers echt te betrekken, in drie fasen: Inspireer, Motiveer, Activeer.">
      <main className="tb">
        <Hero h={home.hero} />
        <section className="usp">
          <div className="wrap usp-grid">
            {home.usp.map((u) => <div key={u.titel}><strong>{u.titel}</strong><span><Tekst>{u.tekst}</Tekst></span></div>)}
          </div>
        </section>
        <Boek b={home.boek} />
        <Werkboek w={home.werkboek} lijst={werkboek} />
        <Buddyboekje b={home.buddyboekje} />
        <Coaching c={home.coaching} />
        <Over o={home.over} />
        {blogAan && <Blog b={home.blog} linkedin={home.contact.linkedin} />}
        <Faq f={home.faq} />
        <Contact c={home.contact} werkboek={werkboek} gekozen={gekozen} setGekozen={setGekozen} />
      </main>
    </Layout>
  );
}
