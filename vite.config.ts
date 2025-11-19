import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [vue()],
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        // Opcional: elimina /api si tu backend no lo espera
        // rewrite: (path) => path.replace(/^\/api/, ''),
      },
    },
  },
})
