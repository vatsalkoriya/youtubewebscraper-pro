import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./lib/**/*.{js,ts,jsx,tsx,mdx}"
  ],
  theme: {
    extend: {
      colors: {
        ink: "#0d1b2a",
        slate: "#1b263b",
        accent: "#ef476f",
        mint: "#06d6a0",
        sand: "#f4f1de"
      }
    }
  },
  plugins: []
};

export default config;
