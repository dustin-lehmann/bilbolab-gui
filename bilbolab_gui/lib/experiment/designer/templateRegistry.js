/**
 * Template registry for the experiment designer.
 *
 * Templates are predefined experiment YAML files organized by library and category folder.
 *   - The built-in library ships with bilbolab-gui (lib/experiment/templates/builtin) and is bundled into the
 *     front end, so it needs no server.
 *   - The program's own library (ExperimentDesignerWidget(templates=<folder>)) comes from Python through the
 *     GUI connection, with the YAML of every template included; it is editable (save, rename, delete).
 *
 * Structure of a library manifest:
 *   { libraryId: { label, folders: { folderId: { label, templates: [{ id, label, file, description, yaml }] } } } }
 */

import { ref, computed } from 'vue'

// ── Built-in templates (bundled at build time) ──────────────────────────────
const BUILTIN_FILES = import.meta.glob('../templates/builtin/*/*.{yaml,yml}', { query: '?raw', import: 'default', eager: true })

function readField(yaml, key) {
  const m = yaml.match(new RegExp(`^${key}:\\s*(.*)$`, 'm'))
  return m ? m[1].trim().replace(/^["']|["']$/g, '') : ''
}

function titleCase(s) {
  return s.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())
}

function buildBuiltinManifest() {
  const folders = {}
  for (const path of Object.keys(BUILTIN_FILES).sort()) {
    const yaml = BUILTIN_FILES[path]
    const parts = path.split('/')
    const fname = parts[parts.length - 1]
    const folder = parts[parts.length - 2]
    const id = fname.replace(/\.(yaml|yml)$/, '')
    if (!folders[folder]) folders[folder] = { label: titleCase(folder), templates: [] }
    folders[folder].templates.push({
      id,
      label: titleCase(readField(yaml, 'id') || id),
      file: `builtin/${folder}/${fname}`,
      description: readField(yaml, 'description'),
      yaml,
    })
  }
  return { builtin: { label: 'Built-in', folders } }
}

// ── State ───────────────────────────────────────────────────────────────────
const builtinManifest = ref(buildBuiltinManifest())
const programTemplateManifest = ref({})

/** Whether templates have been loaded. */
export const templatesLoaded = ref(true)
// ── Computed: merged template tree ──────────────────────────────────────────

/**
 * Merged template tree for the dropdown menu.
 * Returns an array of library groups:
 *   [{ id, label, folders: [{ id, label, templates: [{ id, label, file, description }] }] }]
 */
export const templateTree = computed(() => {
  const tree = []

  // Built-in templates
  for (const [libId, lib] of Object.entries(builtinManifest.value)) {
    const folders = []
    for (const [folderId, folder] of Object.entries(lib.folders || {})) {
      if (folder.templates && folder.templates.length > 0) {
        folders.push({
          id: folderId,
          label: folder.label || folderId,
          templates: folder.templates,
        })
      }
    }
    if (folders.length > 0) {
      tree.push({ id: libId, label: lib.label || libId, folders, editable: false })
    }
  }

  // The program's templates (editable)
  for (const [libId, lib] of Object.entries(programTemplateManifest.value)) {
    const folders = []
    for (const [folderId, folder] of Object.entries(lib.folders || {})) {
      folders.push({
        id: folderId,
        label: folder.label || folderId,
        templates: folder.templates || [],
      })
    }
    tree.push({ id: libId, label: lib.label || libId, folders, editable: true })
  }

  return tree
})

/** Flat check: any templates available? */
export const hasTemplates = computed(() => templateTree.value.length > 0)

/** Get list of editable folder IDs (the program templates). */
export const editableFolders = computed(() => {
  const folders = []
  for (const lib of templateTree.value) {
    if (lib.editable) {
      for (const f of lib.folders) {
        folders.push({ id: f.id, label: f.label, libraryId: lib.id })
      }
    }
  }
  return folders
})

/** Id of the editable library (the program's templates folder), or '' if there is none. */
export const editableLibraryId = computed(() => {
  const lib = templateTree.value.find(l => l.editable)
  return lib ? lib.id : ''
})

// ── Loading ─────────────────────────────────────────────────────────────────

/** Kept for compatibility: the built-in templates are bundled, nothing to load. */
export async function loadTemplateManifest() {
  templatesLoaded.value = true
}

/**
 * Set the program's template library (sent by Python with the widget configuration, and again after every
 * change through save/rename/delete).
 * @param {object} manifest - { libraryId: { label, folders: {...} } }, templates carry their YAML
 */
export function applyManifestUpdate(manifest) {
  programTemplateManifest.value = manifest || {}
}

/**
 * The YAML content of a template entry.
 * @param {object} template - Template entry from a manifest ({ id, label, file, yaml })
 * @returns {Promise<string>} YAML string
 */
export async function fetchTemplateYaml(template) {
  if (typeof template.yaml === 'string') return template.yaml
  throw new Error(`Template '${template.id}' has no content`)
}
