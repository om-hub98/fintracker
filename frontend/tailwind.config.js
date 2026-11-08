/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          primary: "#2563EB",   // Modern Finance Blue
          'primary-hover': "#1D4ED8",
          secondary: "#0F766E", // Deep Teal
          'secondary-hover': "#115E59",
          accent: "#14B8A6",    // Vibrant Teal
          'accent-light': "#CCFBF1",
          bg: "#F8FAFC",        // Slate 50 Canvas
          card: "#FFFFFF",      // Crisp White
          text: "#0F172A",      // Slate 900
          positive: "#16A34A",  // Green
          'positive-light': "#DCFCE7",
          negative: "#DC2626",  // Red
          'negative-light': "#FEE2E2",
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
      },
      boxShadow: {
        subtle: '0 1px 3px 0 rgba(15, 23, 42, 0.04), 0 1px 2px -1px rgba(15, 23, 42, 0.03)',
        card: '0 4px 6px -1px rgba(15, 23, 42, 0.03), 0 2px 4px -2px rgba(15, 23, 42, 0.03)',
      }
    },
  },
  plugins: [],
}

