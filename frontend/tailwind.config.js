/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        bg: "#07070B",
        panel: "#0F0F17",
        violet: "#8B5CF6",
        cyan: "#22D3EE",
        glow: "#A78BFA",
      },
    },
  },
  plugins: [],
}