import { defineConfig } from 'vite'
import path from 'path'
import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'


function figmaAssetResolver() {
  return {
    name: 'figma-asset-resolver',
    resolveId(id) {
      if (id.startsWith('figma:asset/')) {
        const filename = id.replace('figma:asset/', '')
        return path.resolve(__dirname, 'src/assets', filename)
      }
    },
  }
}

export default defineConfig({
  plugins: [
    figmaAssetResolver(),
    // The React and Tailwind plugins are both required for Make, even if
    // Tailwind is not being actively used – do not remove them
    react(),
    tailwindcss(),
  ],
  resolve: {
    alias: {
      // Alias @ to the src directory
      '@': path.resolve(__dirname, './src'),
    },
  },

  // File types to support raw imports. Never add .css, .tsx, or .ts files to this.
  assetsInclude: ['**/*.svg', '**/*.csv'],

  // Pre-transform the app entry while the server is starting up, so the
  // browser doesn't wait for the first request to compile the module graph.
  server: {
    warmup: {
      clientFiles: ['./src/main.tsx'],
    },
  },

  // Форсируем ASCII-экранирование кириллицы в бандле (\u0412\u043b...) чтобы
  // Telegram WebView на Android, игнорирующий charset, не декодировал UTF-8 как windows-1251
  // (как в основном фронте frontend/vite.config.ts).
  esbuild: {
    charset: 'ascii',
  },
})
