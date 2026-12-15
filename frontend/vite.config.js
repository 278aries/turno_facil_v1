import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Config Vite con plugin React y proxy opcional para dev
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
  },
})
