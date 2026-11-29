import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import * as path from 'node:path'
import { resolve } from 'path'

// The package folder is the front-end project: the pages (gui.html, app.html, the popups) sit next to the
// Python modules, and lib/assets is served as the public folder (textures, 3D models, icons).
export default defineConfig({
  root: './',
  base: './',
  publicDir: './lib/assets',
  plugins: [vue()],
  resolve: {
    alias: {
      '@babylon': path.resolve(__dirname, './babylon/'),
      'uplot': path.resolve(__dirname, 'node_modules/uplot'),
      'vue': 'vue/dist/vue.esm-bundler.js',
      'events': 'events/'
    },
    preserveSymlinks: true
  },
  server: {
    host: true,
    port: 9200,
    allowedHosts: ['.local']
  },
  optimizeDeps: {
    include: [
      '@babylonjs/core',
      '@babylonjs/gui',
      'chart.js/auto',
      'chartjs-adapter-moment',
      'chartjs-plugin-streaming',
      'events',
      'uplot'
    ],
    entries: [
      resolve(__dirname, './index.html'),
      resolve(__dirname, './app.html'),
      resolve(__dirname, './gui.html'),
      resolve(__dirname, './babylon/**/*.js')
    ]
  },
  build: {
    outDir: './dist',
    emptyOutDir: true,
    rollupOptions: {
      input: {
        main: path.resolve(__dirname, './index.html'),
        gui: path.resolve(__dirname, './gui.html'),
        app: path.resolve(__dirname, './app.html'),
        'babylon-popup': path.resolve(__dirname, './babylon-popup.html'),
        'camera-popup': path.resolve(__dirname, './camera-popup.html'),
        'map-popup': path.resolve(__dirname, './map-popup.html'),
        'chart-popup': path.resolve(__dirname, './chart-popup.html'),
        'network-popup': path.resolve(__dirname, './network-popup.html')
      }
    }
  }
})
