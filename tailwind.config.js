/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./templates/**/*.html",
    "./static/js/**/*.js",
    "./apps/**/templates/**/*.html",
    "./apps/**/static/**/*.js",
  ],
  theme: {
        extend: {
          colors: {
            dark: {
              900: '#0f0f23',
              800: '#1a1a2e',
              700: '#16213e',
              600: '#1e2749',
              500: '#2a3f5f',
              400: '#3a4f6f',
              300: '#4a5f7f',
              200: '#5a6f8f',
              100: '#6a7f9f'
            },
            accent: {
              blue: '#3b82f6',
              purple: '#8b5cf6',
              green: '#10b981',
              orange: '#f59e0b'
            }
          },
          backgroundImage: {
            'gradient-dark': 'linear-gradient(135deg, #0f0f23 0%, #1a1a2e 50%, #16213e 100%)',
            'glass-gradient': 'linear-gradient(135deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0.05) 100%)'
          },
          backdropBlur: {
            'xs': '2px'
          }
        }
      },
  plugins: [],
}
