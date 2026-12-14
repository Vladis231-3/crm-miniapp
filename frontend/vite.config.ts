import { defineConfig } from 'vite'
import { mkdirSync } from 'node:fs'
import { readFile, writeFile } from 'node:fs/promises'
import path from 'path'
import { promisify } from 'node:util'
import { gzip } from 'node:zlib'
import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'

const gzipFile = promisify(gzip)

export default defineConfig({
  plugins: [
    {
      name: 'windows-build-temp',
      apply: 'build',
      config() {
        if (process.platform !== 'win32') return

        // Large esbuild transforms pass input through a temporary file. Keep it
        // in the workspace so esbuild can remove it under Windows integrity rules.
        const buildTemp = path.resolve(__dirname, 'node_modules/.cache/build-temp')
        mkdirSync(buildTemp, { recursive: true })
        process.env.TEMP = buildTemp
        process.env.TMP = buildTemp
      },
    },
    {
      name: 'precompress-frontend-assets',
      apply: 'build',
      async writeBundle({ dir }, bundle) {
        if (!dir) return
        const files = Object.keys(bundle).filter(name => /\.(js|css)$/.test(name))
        await Promise.all(files.map(async name => {
          const filename = path.join(dir, name)
          const content = await readFile(filename)
          if (content.length < 1024) return
          const compressed = await gzipFile(content, { level: 9 })
          if (compressed.length < content.length) await writeFile(filename + '.gz', compressed)
        }))
      },
    },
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

  server: {
    // IPv4-only binding: IPv6 loopback (::1) is broken on this machine
    host: '127.0.0.1',
    warmup: {
      // Vite discovers dependencies through the entry and its lazy imports.
      // Warm only shared files so other roles do not delay the first screen.
      clientFiles: [
        './src/main.tsx',
        './src/styles/index.css',
        './src/app/context/AppContext.tsx',
      ],
    },
  },

  // Форсируем ASCII-экранирование кириллицы в бандле (\\u0412\\u043b...) чтобы
  // Telegram WebView на Android, игнорирующий charset, не декодировал UTF-8 как windows-1251
  esbuild: {
    charset: 'ascii',
  },

  // Let Rollup share chart code only between screens that import it.
  build: {
    chunkSizeWarningLimit: 900,
    rollupOptions: {
      output: {
        // Иконки используются на нескольких экранах. Объединяем их, чтобы
        // браузер не запрашивал десятки файлов по 300–600 байт при входе.
        manualChunks(id) {
          if (id.includes('/node_modules/lucide-react/')) return 'icons'
        },
      },
    },
  },
})
