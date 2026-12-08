import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// La interfaz solo se comunica con el backend (4.4.1). Las llamadas a /api se
// reenvían al servicio backend, tanto en desarrollo como en vite preview.
const backend = process.env.URL_BACKEND || 'http://localhost:8000'
const proxy = {
  '/api': { target: backend, changeOrigin: true, rewrite: (ruta) => ruta.replace(/^\/api/, '') },
}

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: { proxy },
  preview: { proxy },
})
