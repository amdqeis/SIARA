import { defineConfig, loadEnv } from 'vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath, URL } from 'node:url'

function googleSiteVerification(token) {
  return {
    name: 'google-site-verification',
    transformIndexHtml() {
      if (!token) return []
      return [
        {
          tag: 'meta',
          attrs: {
            name: 'google-site-verification',
            content: token,
          },
          injectTo: 'head',
        },
      ]
    },
  }
}

// https://vite.dev/config/
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  const verification = (env.VITE_GOOGLE_SITE_VERIFICATION || '').trim()

  return {
    plugins: [vue(), googleSiteVerification(verification)],
    resolve: {
      alias: {
        '@': fileURLToPath(new URL('./src', import.meta.url))
      }
    },
    server: {
      port: 5173,
      proxy: {
        '/api': {
          target: 'http://localhost:8000',
          changeOrigin: true
        }
      }
    }
  }
})
