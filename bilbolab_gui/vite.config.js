import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import * as path from 'node:path'
import { resolve } from 'path'

// Your own widgets and 3D objects ("extensions"): JavaScript files outside this folder that are bundled with
// the front end. The Python package passes their paths in BILBOLAB_GUI_EXTENSIONS (a JSON list); the pages
// import them through the module 'virtual:bilbolab-gui-extensions', which is empty without extensions.
const EXTENSIONS = JSON.parse(process.env.BILBOLAB_GUI_EXTENSIONS || '[]')
const PROJECT_ROOT = path.resolve(__dirname)

function extensions() {
  const VIRTUAL = 'virtual:bilbolab-gui-extensions'
  const RESOLVED = '\0' + VIRTUAL
  return {
    name: 'bilbolab-gui-extensions',
    enforce: 'pre',
    async resolveId(id, importer) {
      if (id === VIRTUAL) return RESOLVED
      // A bare import ('@babylonjs/core', 'chart.js') in a file outside this folder is resolved as if it were
      // made from here, so extensions use the same libraries (and the same copies of them) as the front end.
      const bare = !id.startsWith('.') && !id.startsWith('/') && !id.startsWith('\0') && !id.includes(':')
      if (bare && importer && !importer.startsWith(PROJECT_ROOT) && !importer.startsWith('\0')) {
        return this.resolve(id, path.join(PROJECT_ROOT, 'gui.js'), {skipSelf: true})
      }
    },
    load(id) {
      if (id === RESOLVED) return EXTENSIONS.map(file => `import ${JSON.stringify(file)};`).join('\n')
    },
  }
}

// Pages reachable without ".html", as with the built front end (PAGES in utils/js/frontend.py). Without this,
// Vite takes an extensionless path such as /gui for a module request and answers a page load with gui.js.
const PAGES = {'/gui': '/gui.html', '/app': '/app.html'}

function pages() {
  return {
    name: 'bilbolab-gui-pages',
    configureServer(server) {
      server.middlewares.use((req, res, next) => {
        const [pathname, query] = req.url.split(/\?(.*)/s)
        const page = PAGES[pathname.replace(/\/+$/, '')]
        if (page && (req.headers.accept || '').includes('text/html')) {
          req.url = page + (query ? '?' + query : '')
        }
        next()
      })
    },
  }
}

// The package folder is the front-end project: the pages (gui.html, app.html, the popups) sit next to the
// Python modules, and lib/assets is served as the public folder (textures, 3D models, icons).
export default defineConfig({
  root: './',
  base: './',
  publicDir: './lib/assets',
  plugins: [pages(), extensions(), vue()],
  resolve: {
    alias: {
      // the public API for your own widgets and 3D objects: import {Widget, registerWidget} from 'bilbolab-gui'
      'bilbolab-gui': path.resolve(__dirname, './lib/api.js'),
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
    allowedHosts: ['.local'],
    // serve and watch the extension files, which live outside this folder
    fs: {allow: [PROJECT_ROOT, ...EXTENSIONS.map(file => path.dirname(file))]}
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
    outDir: process.env.BILBOLAB_GUI_OUT_DIR || './dist',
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
        'network-popup': path.resolve(__dirname, './network-popup.html'),
        'experiment-designer-popup': path.resolve(__dirname, './experiment-designer-popup.html'),
        'experiment-viewer-popup': path.resolve(__dirname, './experiment-viewer-popup.html')
      }
    }
  }
})
