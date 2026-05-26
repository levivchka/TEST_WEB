import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import path from 'path';

export default defineConfig({
  plugins: [react()],
  build: {
    outDir: path.resolve(__dirname, '../blog/static/blog/react'),
    emptyOutDir: true,
    rollupOptions: {
      input: path.resolve(__dirname, 'src/main.jsx'),
      output: {
        entryFileNames: 'neko-app.js',
        chunkFileNames: 'neko-[name].js',
        assetFileNames: 'neko-app.[ext]',
      },
    },
  },
});
