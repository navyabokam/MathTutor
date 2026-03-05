/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        edtech: {
          primary: "#4F8EF7",
          secondary: "#7B61FF",
          accent: "#FFD93D",
          background: "#F4F8FF",
          card: "#FFFFFF",
          success: "#4CAF50",
          error: "#FF6B6B",
          text: "#333333",
        },
      },
      boxShadow: {
        card: "0 10px 30px rgba(15,23,42,0.12)",
      },
    },
  },
  plugins: [],
};
