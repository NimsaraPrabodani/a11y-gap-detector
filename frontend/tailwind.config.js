/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        navy: { 900: '#15133b', 800: '#1f1d55' },
        brand: { DEFAULT: '#2347e0', dark: '#1a37b3' },
        violet: { report: '#5b2fd6' },
        page: '#f4f6fb',
      },
    },
  },
  plugins: [],
}
