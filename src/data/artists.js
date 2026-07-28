import miraPhoto from '../assets/images/artist-mira-solberg.svg'
import kofiPhoto from '../assets/images/artist-kofi-adeyemi.svg'
import inesPhoto from '../assets/images/artist-ines-marchetti.svg'

export const artists = [
  {
    name: 'Mira Solberg',
    role: 'Founding Painter',
    photo: miraPhoto,
    quote: 'Painting is just slow light.',
    bio: [
      'Mira Solberg has spent the last decade chasing the half hour before sunset, the only window where, as she puts it, "colour tells the truth." Her studio in the hills keeps no clocks — only a chair turned toward the window.',
      'Trained as a printmaker before she ever touched oil, she still builds her canvases in layers, the way she once built plates: light first, then everything that interrupts it.',
    ],
    stats: [
      { label: 'Active since', value: '2014' },
      { label: 'Based in', value: 'Asheville, NC' },
      { label: 'Works on view', value: '2' },
    ],
    contacts: [
      { type: 'email', label: 'mira@sundialcollective.com', href: 'mailto:mira@sundialcollective.com' },
      { type: 'instagram', label: '@mira.solberg', href: 'https://instagram.com/mira.solberg' },
      { type: 'website', label: 'mirasolberg.com', href: 'https://mirasolberg.com' },
    ],
  },
  {
    name: 'Kofi Adeyemi',
    role: 'Resident Painter',
    photo: kofiPhoto,
    quote: 'I paint the hour, not the place.',
    bio: [
      'Kofi Adeyemi works in long series, returning to the same canvas across weeks until the surface holds more history than image. He calls it "letting the painting argue with itself."',
      'A former geologist, he is drawn to sediment, friction, and the slow violence of erosion — themes that surface again and again beneath his brighter, warmer palettes.',
    ],
    stats: [
      { label: 'Active since', value: '2017' },
      { label: 'Based in', value: 'Lagos, NG' },
      { label: 'Works on view', value: '2' },
    ],
    contacts: [
      { type: 'email', label: 'kofi@sundialcollective.com', href: 'mailto:kofi@sundialcollective.com' },
      { type: 'instagram', label: '@kofi.paints', href: 'https://instagram.com/kofi.paints' },
    ],
  },
  {
    name: 'Inés Marchetti',
    role: 'Guest Painter',
    photo: inesPhoto,
    quote: 'A horizon is just a held breath.',
    bio: [
      'Inés Marchetti paints fields, coastlines, and the in-between hour where one becomes the other. She works fast, often finishing a piece in a single sitting, then leaves it untouched for months before deciding whether it survives.',
      'Her current series, begun after a year living near the Argentine coast, traces the same stretch of horizon through every season.',
    ],
    stats: [
      { label: 'Active since', value: '2012' },
      { label: 'Based in', value: 'Mar del Plata, AR' },
      { label: 'Works on view', value: '2' },
    ],
    contacts: [
      { type: 'email', label: 'ines@sundialcollective.com', href: 'mailto:ines@sundialcollective.com' },
      { type: 'website', label: 'inesmarchetti.studio', href: 'https://inesmarchetti.studio' },
    ],
  },
]
