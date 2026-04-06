import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      '/upload_resume': 'http://127.0.0.1:8000',
      '/generate_cover_letter_pgm': 'http://127.0.0.1:8000',
      '/synthesize_audio': 'http://127.0.0.1:8000',
      '/cloud_history': 'http://127.0.0.1:8000',
      '/send_email_ses': 'http://127.0.0.1:8000',
      '/validate_manual_project': 'http://127.0.0.1:8000'
    }
  }
})
