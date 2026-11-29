import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        ink: "#17211f",
        paper: "#f4f0e8",
        mint: "#b9e7d0",
        coral: "#f36f5d",
        line: "#d8d2c5",
      },
      boxShadow: {
        card: "0 18px 50px rgba(23, 33, 31, 0.08)",
      },
    },
  },
  plugins: [],
};

export default config;
