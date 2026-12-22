/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        void: '#080b0f',
        canvas: '#0d1117',
        panel: '#121820',
        elevated: '#161b22',
        borderline: '#232c36',
        neon: '#39ff14',
        'neon-dim': '#238636',
        phosphor: '#00ff9c',
        amberterm: '#f59e0b',
        danger: '#ff4d4f',
        cyanterm: '#38bdf8',
      },
      fontFamily: {
        pixel: ['"Pixelify Sans"', 'monospace'],
        mono: ['"JetBrains Mono"', 'ui-monospace', 'SFMono-Regular', 'monospace'],
      },
      boxShadow: {
        brutal: '3px 3px 0px 0px #000000',
        neon: '0 0 12px rgba(57, 255, 20, 0.22)',
      },
    },
  },
  plugins: [],
};
