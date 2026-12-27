// Extra bouwstenen die je in blogartikelen en werkboekpagina's kunt gebruiken, zonder ze te importeren.
import MDXComponents from '@theme-original/MDXComponents';
import Cta from '@site/src/components/Cta';
import DeelOpLinkedIn from '@site/src/components/DeelOpLinkedIn';
import {Werkblad, Downloads, WerkboekKop, Bronvermelding} from '@site/src/components/werkboek';

export default {
  ...MDXComponents,
  Cta,
  DeelOpLinkedIn,
  Werkblad,
  Downloads,
  WerkboekKop,
  Bronvermelding,
};
