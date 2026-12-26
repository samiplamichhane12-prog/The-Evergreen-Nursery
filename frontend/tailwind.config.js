/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        evergreen: {
          50: "#effcf4",
          700: "#16794b",
          800: "#12643e",
          900: "#0d4d31",
        },
      },
    },
  },
  plugins: [],
};
