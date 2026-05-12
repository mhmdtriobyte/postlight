/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        // Primary accent color (orange)
        accent: {
          DEFAULT: '#f97316',
          50: '#fff7ed',
          100: '#ffedd5',
          200: '#fed7aa',
          300: '#fdba74',
          400: '#fb923c',
          500: '#f97316',
          600: '#ea580c',
          700: '#c2410c',
          800: '#9a3412',
          900: '#7c2d12',
        },
        // Dark theme colors
        dark: {
          bg: '#1a1a1a',
          panel: '#262626',
          border: '#404040',
          hover: '#333333',
          input: '#1f1f1f',
          text: '#e5e5e5',
          muted: '#a3a3a3',
          950: '#0a0a0a',
          900: '#111111',
          850: '#161616',
          800: '#1a1a1a',
          750: '#1f1f1f',
          700: '#262626',
          650: '#2d2d2d',
          600: '#333333',
          500: '#404040',
          400: '#525252',
          300: '#737373',
          200: '#a3a3a3',
          100: '#d4d4d4',
        },
        // HTTP method colors
        method: {
          get: '#22c55e',
          post: '#eab308',
          put: '#3b82f6',
          delete: '#ef4444',
          patch: '#a855f7',
          options: '#6b7280',
          head: '#06b6d4',
        },
        // Status code colors
        status: {
          success: '#22c55e',
          redirect: '#3b82f6',
          client: '#eab308',
          server: '#ef4444',
        },
        // Syntax highlighting colors
        syntax: {
          key: '#f97316',
          string: '#22c55e',
          number: '#3b82f6',
          boolean: '#a855f7',
          null: '#ef4444',
          bracket: '#737373',
        }
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['JetBrains Mono', 'Fira Code', 'Consolas', 'monospace'],
      },
      animation: {
        'fade-in': 'fadeIn 0.15s ease-out',
        'fade-out': 'fadeOut 0.15s ease-out',
        'slide-in': 'slideIn 0.2s ease-out',
        'slide-up': 'slideUp 0.2s ease-out',
        'pulse-subtle': 'pulseSubtle 2s ease-in-out infinite',
        'spin-slow': 'spin 1.5s linear infinite',
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        fadeOut: {
          '0%': { opacity: '1' },
          '100%': { opacity: '0' },
        },
        slideIn: {
          '0%': { transform: 'translateX(-10px)', opacity: '0' },
          '100%': { transform: 'translateX(0)', opacity: '1' },
        },
        slideUp: {
          '0%': { transform: 'translateY(10px)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        },
        pulseSubtle: {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0.6' },
        },
      },
      boxShadow: {
        'glow': '0 0 20px rgba(249, 115, 22, 0.3)',
        'glow-sm': '0 0 10px rgba(249, 115, 22, 0.2)',
        'modal': '0 25px 50px -12px rgba(0, 0, 0, 0.5)',
      },
      transitionProperty: {
        'height': 'height',
        'spacing': 'margin, padding',
      }
    },
  },
  plugins: [],
}
