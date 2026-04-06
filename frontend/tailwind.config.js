/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: '#4F46E5',
        'primary-hover': '#6366F1',
        background: '#F9FAFB',
        card: '#FFFFFF',
        text: '#111827',
        success: '#22C55E',
        warning: '#F59E0B',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      boxShadow: {
        'soft': '0 4px 12px rgba(0,0,0,0.08)',
      },
      borderRadius: {
        'card': '12px',
      }
    },
  },
  plugins: [],
}
