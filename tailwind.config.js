/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        darkPurple: '#4d377a', // Morado oscuro
        softPurple: '#d1d2cd', // Morado suave
        white: '#ffffff', // Blanco
      },
    },
  },
  plugins: [],
}
