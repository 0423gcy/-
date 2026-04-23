/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#e6f4ff',
          100: '#bae0ff',
          200: '#91caff',
          300: '#69b1ff',
          400: '#4098ff',
          500: '#1898ff',
          600: '#096dd9',
          700: '#0050b3',
          800: '#003a8c',
          900: '#002266',
        },
        success: '#52c41a',
        warning: '#faad14',
        error: '#ff4d4f',
      },
      fontFamily: {
        sans: ['PingFang SC', 'Microsoft YaHei', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
