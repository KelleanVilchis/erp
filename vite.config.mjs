import { defineConfig } from 'vite'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [tailwindcss()],
  build: {
    rollupOptions: {
      input: './static/css/main.css', // ahora solo compilas el CSS directo
      output: {
        assetFileNames: "css/output.css" // generas solo el output.css en static/css
      }
    },
    outDir: './static', // output directo en /static/
    emptyOutDir: false
  }
});