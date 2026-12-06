import React from 'react';
import Link from '@docusaurus/Link';

// Gebruik in een blog:
// <Cta titel="Zelf de deur openen?">
// Tekst van het blok.
// </Cta>
export default function Cta({titel, children}) {
  return (
    <aside className="post-cta">
      <h2>{titel}</h2>
      <div>{children}</div>
      <div className="cta-row">
        <Link className="btn" to="/#boek">Over het boek</Link>
        <Link className="btn btn-ghost" to="/#werkboek">Bekijk het werkboek</Link>
      </div>
    </aside>
  );
}
