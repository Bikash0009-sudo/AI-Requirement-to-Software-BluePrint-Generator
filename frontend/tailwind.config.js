/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: { extend: {
    colors: { ink: '#07111f', cyan: '#7cdbff', violet: '#9b8cff' },
    boxShadow: { glow: '0 0 55px rgba(124,219,255,.16)' },
    animation: { 'float-slow': 'float 8s ease-in-out infinite' },
    keyframes: { float: { '0%,100%': { transform: 'translateY(0)' }, '50%': { transform: 'translateY(-14px)' } } }
  } },
  plugins: [],
};
