import { createApp } from 'vue'
import App from './lib/experiment/viewer/App.vue'
import { setPresetSources } from './lib/experiment/viewer/utils/presetLoader.js'

// plot presets of the program, left in sessionStorage by the viewer widget's pop-out button
try {
    const raw = sessionStorage.getItem('experiment_viewer_popup_presets')
    if (raw) {
        setPresetSources(JSON.parse(raw))
    } else {
        // opened on its own: the presets of the program (gui.set_experiment_defaults), kept by the GUI page
        const defaults = JSON.parse(localStorage.getItem('bilbolab_gui_experiment_defaults') || 'null')
        if (defaults && defaults.presets && defaults.presets.length) setPresetSources(defaults.presets)
    }
} catch { /* only the user's presets */ }

// Set title from URL params
const params = new URLSearchParams(window.location.search)
const title = params.get('title')
if (title) document.title = title

createApp(App).mount('#viewer-root')
