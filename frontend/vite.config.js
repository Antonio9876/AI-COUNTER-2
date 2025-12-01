import { defineConfig } from 'vite';
import { svelte } from '@sveltejs/vite-plugin-svelte';
import path from 'path';

// Junior Dev Tip: This file controls how your development server runs.
export default defineConfig({
  plugins: [svelte()],
  
  resolve: {
    alias: {
      // This allows you to import files using "$lib/" instead of "../../../lib/"
      $lib: path.resolve('./src/lib'),
      $components: path.resolve('./src/lib/components')
    }
  },

  server: {
    port: 5173,
    // This proxy forwards requests to your Python Backend
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
      },
      // This forwards the real-time WebSocket connection
      '/ws': {
        target: 'ws://localhost:8000',
        ws: true,
        changeOrigin: true
      }
    }
  }
});