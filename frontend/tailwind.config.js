/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        cream: {
          50: '#FDFCFA',
          100: '#FAF8F5',
          200: '#F5F3EE',
          300: '#EDE9E1',
          400: '#E0DBD3',
          500: '#D4CFC5',
          600: '#B8B2A8',
          700: '#9C968C',
          800: '#6B6560',
          900: '#3D3A36',
        },
        accent: {
          50: '#FDF5F0',
          100: '#F9E5D8',
          200: '#F2C9AE',
          300: '#E8A77E',
          400: '#D98B5C',
          500: '#C4704B',
          600: '#A85A38',
          700: '#8C4A2E',
          800: '#6E3A24',
          900: '#4D291A',
        },
        charcoal: {
          50: '#F5F4F3',
          100: '#E8E6E4',
          200: '#D1CCC8',
          300: '#A8A29B',
          400: '#87817A',
          500: '#6B6560',
          600: '#504C48',
          700: '#3D3A36',
          800: '#2A2826',
          900: '#1A1612',
        }
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        serif: ['"Noto Serif"', '"Playfair Display"', 'Georgia', 'serif'],
      },
      typography: {
        DEFAULT: {
          css: {
            '--tw-prose-body': '#3D3A36',
            '--tw-prose-headings': '#1A1612',
            '--tw-prose-bold': '#1A1612',
            '--tw-prose-code': '#A85A38',
            '--tw-prose-links': '#C4704B',
          }
        }
      }
    },
  },
  plugins: [],
}
