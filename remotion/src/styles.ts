/** One restrained presentation for full-frame documentary media. */

export const BRAND = {
  navy: '#0A1428',
  amber: '#FFB020',
  text: '#F4F7FB',
};

export type StylePack = {
  name: 'documentary';
  accent: string;
  bg: string;
  fontHeading: string;
  fontBody: string;
  gradeOverlay: string;
  visualFilter: string;
  motion: {kenBurns: number};
};

const DOCUMENTARY: StylePack = {
  name: 'documentary',
  accent: BRAND.amber,
  bg: '#000000',
  fontHeading: 'Mukta',
  fontBody: 'Mukta',
  // ONE case-file grade over every source (stock, archival, AI) so a Pexels
  // clip, a 1959 photograph and a FLUX still read as one film: slightly
  // desaturated, firmer contrast, cool shadows, soft vignette, fine grain.
  gradeOverlay:
    'radial-gradient(ellipse 85% 80% at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.46) 100%), ' +
    'linear-gradient(180deg, rgba(0,0,0,0.10) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 62%, rgba(0,0,0,0.38) 100%)',
  visualFilter: 'saturate(0.84) contrast(1.08) brightness(0.98)',
  motion: {kenBurns: 0.8},
};

export const getStyle = (_name?: string): StylePack => DOCUMENTARY;
