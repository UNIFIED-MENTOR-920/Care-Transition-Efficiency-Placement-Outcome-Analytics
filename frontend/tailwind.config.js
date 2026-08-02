/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#f0f4ff',
          100: '#e0e7ff',
          500: '#6C63FF',
          600: '#5A52E0',
          700: '#4841C2',
          glow: 'rgba(108, 99, 255, 0.35)',
        },
        teal: {
          accent: '#00D4AA',
          glow: 'rgba(0, 212, 170, 0.35)',
        },
        rose: {
          accent: '#FF6B6B',
        },
        dark: {
          bg: '#0E1117',
          surface: '#1A1D29',
          card: 'rgba(26, 29, 41, 0.75)',
          border: 'rgba(255, 255, 255, 0.08)',
        },
        light: {
          bg: '#F8F9FA',
          surface: '#FFFFFF',
          card: 'rgba(255, 255, 255, 0.85)',
          border: 'rgba(0, 0, 0, 0.08)',
        }
      },
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
      },
      boxShadow: {
        'glass-glow': '0 8px 32px rgba(108, 99, 255, 0.25)',
        'teal-glow': '0 8px 32px rgba(0, 212, 170, 0.25)',
      }
    },
  },
  plugins: [],
}
