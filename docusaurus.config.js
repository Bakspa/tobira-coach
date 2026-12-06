// Configuratie van de TOBIRA-Coaching-site (Docusaurus), zelfde opzet als bakspa.nl.
// Teksten staan NIET hier, maar in de map `inhoud/` (homepage, programma)
// en in de map `blog/` (artikelen). Zie de readme.

const fs = require('fs');
const path = require('path');
const yaml = require('js-yaml');

// Tijdelijk draait de site op https://bakspa.github.io/tobira-coach/.
// Overstappen naar het eigen domein tobira-coach.nl? Zie de readme:
// zet dan url op 'https://tobira-coach.nl', baseUrl op '/' en voeg static/CNAME weer toe.
const baseUrl = '/tobira-coach/';

// Leest alle .yml-bestanden in `inhoud/` en maakt ze beschikbaar voor de homepage.
function inhoudPlugin() {
  const dir = path.join(__dirname, 'inhoud');
  return {
    name: 'tobira-inhoud',
    getPathsToWatch() {
      return [path.join(dir, '*.yml')];
    },
    async loadContent() {
      const data = {};
      for (const file of fs.readdirSync(dir)) {
        if (file.endsWith('.yml')) {
          data[path.basename(file, '.yml')] = yaml.load(fs.readFileSync(path.join(dir, file), 'utf8'));
        }
      }
      return data;
    },
    async contentLoaded({content, actions}) {
      actions.setGlobalData(content);
    },
  };
}

/** @type {import('@docusaurus/types').Config} */
const config = {
  title: 'TOBIRA-Coaching',
  tagline: 'Leiderschap dat deuren opent',
  favicon: 'img/favicon.svg',

  url: 'https://bakspa.github.io',
  baseUrl,
  organizationName: 'Bakspa',
  projectName: 'tobira-coach',
  trailingSlash: true,

  onBrokenLinks: 'throw',
  onBrokenAnchors: 'warn',
  markdown: {
    hooks: {
      onBrokenMarkdownLinks: 'warn',
    },
  },

  i18n: {
    defaultLocale: 'nl',
    locales: ['nl'],
  },

  // Het boek gebruikt Graphik (betaald lettertype). Hanken Grotesk is een vrije, verwante letter.
  stylesheets: [
    'https://fonts.googleapis.com/css2?family=Hanken+Grotesk:ital,wght@0,300;0,400;0,500;0,600;0,700;0,800;1,400&display=swap',
  ],

  presets: [
    [
      'classic',
      {
        docs: false,
        blog: {
          routeBasePath: 'blog',
          blogTitle: 'Blog',
          blogDescription: 'Artikelen over leiderschap, coaching en de TOBIRA-reis: inspireren, motiveren en activeren.',
          showReadingTime: true,
          blogSidebarCount: 0,
          postsPerPage: 'ALL',
          onInlineAuthors: 'ignore',
          onUntruncatedBlogPosts: 'ignore',
          feedOptions: {type: null},
          editUrl: 'https://github.com/Bakspa/tobira-coach/edit/main/',
        },
        theme: {
          customCss: require.resolve('./src/css/custom.css'),
        },
        sitemap: {},
      },
    ],
  ],

  plugins: [inhoudPlugin],

  themeConfig: {
    image: 'img/social-default.png',
    metadata: [
      {name: 'theme-color', content: '#483a30'},
    ],
    colorMode: {
      defaultMode: 'light',
      disableSwitch: true,
      respectPrefersColorScheme: false,
    },
    navbar: {
      logo: {
        alt: 'TOBIRA-Coaching',
        src: 'img/logo/tobira-logo.png',
        height: 40,
      },
      // Links naast het logo, rechts de kennismakingsknop (zelfde opzet als bakspa.nl).
      // activeBaseRegex '^$' voorkomt dat de #-links altijd als "actief" oplichten.
      items: [
        {to: '/#reis', label: 'De reis', position: 'left', activeBaseRegex: '^$'},
        {to: '/#programma', label: 'Programma', position: 'left', activeBaseRegex: '^$'},
        {to: '/#vormen', label: 'Coaching & workshops', position: 'left', activeBaseRegex: '^$'},
        {to: '/blog', label: 'Blog', position: 'left', activeBasePath: 'blog'},
        {to: '/#over', label: 'Over mij', position: 'right', activeBaseRegex: '^$'},
        {to: '/#faq', label: 'Vragen', position: 'right', activeBaseRegex: '^$'},
        {to: '/#contact', label: 'Kennismaken', position: 'right', className: 'navbar-cta', activeBaseRegex: '^$'},
      ],
    },
    footer: {
      style: 'dark',
      copyright:
        '© ' + new Date().getFullYear() + ' TOBIRA-Coaching · Willem-Peter Perquin<br><span class="footer-tm">TOBIRA (扉) is Japans voor <em>deur</em>. Inspireer · Motiveer · Activeer.</span>',
    },
  },
};

module.exports = config;
