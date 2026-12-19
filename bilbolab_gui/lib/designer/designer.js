/*
 * The layout editor: a panel next to the GUI and an overlay on the open page.
 *
 * Python (bilbolab_gui/designer.py) owns the layout. This side shows the state it is sent and sends each change
 * back as a small action ({event: 'design', action: 'move', pointer: [...], ...}); it never changes the layout
 * itself. A pointer is the way to an entry in the layout data, e.g. ['categories', 0, 'pages', 1, 'widgets', 3].
 */
import './designer.css';

const GRID_KEYS = ['row', 'column', 'width', 'height'];
const RESERVED = ['id', 'type', ...GRID_KEYS, 'place', 'bind', 'widgets', 'extra'];
const HANDLES = ['nw', 'n', 'ne', 'e', 'se', 's', 'sw', 'w'];
// The fixed areas around the pages, as keys of the layout: the bottom areas and the top bar of a category
const AREAS = ['bottom_group', 'headbar'];
const AREA_NAMES = {bottom_group: 'Bottom area', headbar: 'Top bar'};
const LAST_PAGE_KEY = 'bilbolab_gui_design_page';

let instance = null;

export function getDesigner(gui) {
    if (!instance) instance = new Designer(gui);
    return instance;
}

/* Small helper to build elements: h('div', {class: 'x', onclick: fn}, child, 'text') */
function h(tag, attributes = {}, ...children) {
    const element = document.createElement(tag);
    for (const [key, value] of Object.entries(attributes || {})) {
        if (value === null || value === undefined || value === false) continue;
        if (key.startsWith('on')) element.addEventListener(key.slice(2), value);
        else if (key === 'class') element.className = value;
        else if (key === 'value') element.value = value;
        else if (key === 'checked' || key === 'disabled' || key === 'selected') element[key] = !!value;
        else element.setAttribute(key, value);
    }
    for (const child of children.flat(Infinity)) {
        if (child === null || child === undefined || child === false) continue;
        element.append(child instanceof Node ? child : document.createTextNode(String(child)));
    }
    return element;
}

const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

/* A picture of each widget for the palette: thumbs/<Type>.png, cut from the animations of the widget reference */
const THUMBNAILS = Object.fromEntries(Object.entries(
    import.meta.glob('./thumbs/*.png', {eager: true, query: '?url', import: 'default'})
).map(([path, url]) => [path.split('/').pop().replace('.png', ''), url]));

const ICONS = {
    chevron: '<path d="M6 4l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
    folder: '<path d="M1.5 4.2c0-.7.5-1.2 1.2-1.2h3l1.4 1.5h6.2c.7 0 1.2.5 1.2 1.2v6.1c0 .7-.5 1.2-1.2 1.2H2.700c-.7 0-1.200-.5-1.200-1.200z" fill="currentColor" opacity=".85"/>',
    page: '<path d="M3.500 1.800h6l3 3v9.400h-9z" fill="none" stroke="currentColor" stroke-width="1.200" stroke-linejoin="round"/><path d="M9.500 1.800v3h3" fill="none" stroke="currentColor" stroke-width="1.200" stroke-linejoin="round"/>',
    widget: '<rect x="3" y="4.500" width="10" height="7" rx="1.600" fill="none" stroke="currentColor" stroke-width="1.200"/>',
    box: '<rect x="2.500" y="2.500" width="11" height="11" rx="1.600" fill="none" stroke="currentColor" stroke-width="1.200"/><path d="M8 2.500v11M2.500 8h11" stroke="currentColor" stroke-width="1"/>',
    area: '<rect x="1.800" y="3" width="12.400" height="10" rx="1.500" fill="none" stroke="currentColor" stroke-width="1.200"/><path d="M1.800 9.500h12.400" stroke="currentColor" stroke-width="1.200"/>',
    plus: '<path d="M8 3.500v9M3.500 8h9" stroke="currentColor" stroke-width="1.700" stroke-linecap="round"/>',
    pagePlus: '<path d="M3 1.800h5l3 3V8M3 1.800v12.400h4.500" fill="none" stroke="currentColor" stroke-width="1.200" stroke-linejoin="round"/><path d="M12 10v5M9.500 12.500h5" stroke="currentColor" stroke-width="1.500" stroke-linecap="round"/>',
    folderPlus: '<path d="M1.500 4.200c0-.7.5-1.200 1.200-1.200h3l1.400 1.500h6.200c.7 0 1.200.5 1.200 1.200V8M1.500 4.200v7.900c0 .7.5 1.200 1.200 1.200H8" fill="none" stroke="currentColor" stroke-width="1.200" stroke-linejoin="round"/><path d="M12 10v5M9.500 12.500h5" stroke="currentColor" stroke-width="1.500" stroke-linecap="round"/>',
    trash: '<path d="M3 4.500h10M6.500 4.500V3h3v1.500M4.500 4.500l.6 8.500h5.800l.6-8.500" fill="none" stroke="currentColor" stroke-width="1.200" stroke-linecap="round" stroke-linejoin="round"/>',
};

function icon(name, className = '') {
    const element = document.createElement('span');
    element.className = `design-svg ${className}`;
    element.innerHTML = `<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">${ICONS[name] || ''}</svg>`;
    return element;
}

const shortType = (type) => String(type).replace(/Widget$/, '').replace(/_/g, ' ').trim();

function show(value) {
    if (value === null || value === undefined) return '';
    return typeof value === 'string' ? value : JSON.stringify(value);
}

function colorToHex(value) {
    if (!Array.isArray(value) || value.length < 3 || value.some(v => typeof v !== 'number')) return null;
    const scale = value.slice(0, 3).some(v => v > 1) ? 1 : 255;
    return '#' + value.slice(0, 3).map(v => Math.max(0, Math.min(255, Math.round(v * scale)))
        .toString(16).padStart(2, '0')).join('');
}

function hexToColor(hex) {
    return [1, 3, 5].map(i => Math.round(parseInt(hex.slice(i, i + 2), 16) / 255 * 100) / 100);
}


class Designer {

    constructor(gui) {
        this.gui = gui;
        this.state = null;
        this.catalog = [];
        this.types = {};
        this.selected = null;       // pointer of the selected widget, page or category
        this.preview = false;       // true: the overlay is off, the widgets can be used
        this.allOptions = false;
        this.optionFilter = '';
        this.paletteFilter = '';
        this.overlayKey = '';
        this.drag = null;
        this.lastPage = null;       // uid of the page that was open last; kept over a reload of the page
        try { this.lastPage = window.sessionStorage.getItem(LAST_PAGE_KEY); } catch (e) { /* no storage */ }
        this.tab = 'widgets';       // what the lower part of the panel shows: 'widgets' or 'properties'
        this.folded = new Set();    // tree entries the user closed, and pages the user opened ('+' in front)
        this.renaming = null;       // pointer of the tree entry whose name is being typed
        this.dragType = null;       // palette entry being dragged onto the page

        document.documentElement.classList.add('design-mode');
        this.panel = h('aside', {class: 'design-panel'});
        this.head = h('div', {class: 'design-head'});
        this.tree = h('div', {class: 'design-tree'});
        this.tabs = h('div', {class: 'design-tabs'});
        this.body = h('div', {class: 'design-body'});
        this.panel.append(this.head, this.tree, this.tabs, this.body);
        document.body.appendChild(this.panel);
        window.dispatchEvent(new Event('resize'));

        window.addEventListener('keydown', this.onKeyDown.bind(this), true);
        window.setInterval(() => this.watchPage(), 300);
    }

    /* === STATE ==================================================================================================== */
    update(state) {
        if (state.catalog) {
            this.catalog = state.catalog;
            this.types = Object.fromEntries(this.catalog.map(entry => [entry.type, entry]));
        } else if (!this.catalog.length) {
            this.send('hello');
        }
        if (state.reload) {            // options of the GUI changed, which the page only reads when it loads
            window.location.reload();
            return;
        }
        this.state = state;
        this.selected = state.select && this.exists(state.select) ? state.select : null;
        if (this.selected) {
            this.showPageOf(this.selected);
        } else if (this.lastPage && state.pages[this.lastPage]) {
            // the GUI was rebuilt (undo, a new page): go back to the page that was open
            const page = this.currentPage();
            if (!page || page.id !== this.lastPage) this.showPageOf(state.pages[this.lastPage]);
        }
        this.render();
    }

    send(action, payload = {}) {
        this.gui.websocket.send({
            type: 'event', id: this.gui.id,
            data: {event: 'design', action: action, select: this.selected, ...payload},
        });
    }

    get(pointer) {
        let node = this.state ? this.state.data : null;
        for (const key of pointer || []) {
            if (node === null || node === undefined) return null;
            node = node[key];
        }
        return node === undefined ? null : node;
    }

    kind(pointer) {
        if (!pointer || !pointer.length) return null;
        if (AREAS.includes(pointer[pointer.length - 1])) return 'area';
        if (pointer.length < 2) return null;
        const key = pointer[pointer.length - 2];
        return key === 'pages' ? 'page' : key === 'categories' ? 'category' : 'widget';
    }

    /* An area can be selected before it has widgets, so it exists if the entry it belongs to does */
    exists(pointer) {
        return this.kind(pointer) === 'area' ? this.get(pointer.slice(0, -1)) !== null : this.get(pointer) !== null;
    }

    /* The page an entry belongs to, as a pointer; null for a category and for what is in an area */
    pageOf(pointer) {
        const index = (pointer || []).lastIndexOf('pages');
        return index < 0 ? null : pointer.slice(0, index + 2);
    }

    /* The area an entry is in: {owner: pointer of the category ([] for the GUI), area: key}, or null */
    areaOf(pointer) {
        const index = (pointer || []).findIndex(key => AREAS.includes(key));
        return index < 0 ? null : {owner: pointer.slice(0, index), area: pointer[index]};
    }

    /* [rows, columns] of an area; null for the bottom area of a category that has none yet */
    areaSize(owner, area) {
        if (area === 'headbar') return this.state.areas.headbar;
        if (!owner.length) return this.state.areas.bottom;
        const category = this.get(owner);
        return category && category.bottom_group_size ? category.bottom_group_size : null;
    }

    pageUid(pagePointer) {
        const found = Object.entries(this.state.pages).find(([, pointer]) => same(pointer, pagePointer));
        return found ? found[0] : null;
    }

    currentPage() {
        const category = this.gui.category;
        return category && category.page ? category.page : null;
    }

    currentPagePointer() {
        const page = this.currentPage();
        return page && this.state ? this.state.pages[page.id] || null : null;
    }

    showPageOf(pointer) {
        let pagePointer = this.pageOf(pointer);
        if (!pagePointer) {
            // something in the top bar or bottom area of a category: any page of that category shows it
            const area = this.areaOf(pointer);
            if (!area || !area.owner.length) return;
            const current = this.currentPagePointer();
            if (current && same(current.slice(0, area.owner.length), area.owner)
                && current.length === area.owner.length + 2) return;
            pagePointer = [...area.owner, 'pages', 0];
        }
        const uid = this.pageUid(pagePointer);
        const page = this.currentPage();
        if (uid && (!page || page.id !== uid)) {
            try {
                this.gui.setPage(uid);
            } catch (e) {
                console.warn('Designer: cannot show page', uid, e);
            }
        }
    }

    /* The user picked something: show it, and its properties */
    select(pointer, showProperties = true) {
        this.selected = pointer;
        if (pointer) {
            this.showPageOf(pointer);
            if (showProperties) this.tab = 'properties';
        }
        this.render();
    }

    /* The path of ids of a widget, as Python names it: main/home/start, main/bottom/stop, bottom/battery */
    pathOf(pointer) {
        const ids = [];
        for (let i = 0; i + 1 < pointer.length; i += 2) {
            if (pointer[i] === 'bottom_group') ids.push('bottom');
            if (pointer[i] === 'headbar') ids.push('headbar');
            const entry = this.get(pointer.slice(0, i + 2));
            if (entry && entry.id !== undefined) ids.push(String(entry.id));
        }
        return ids.join('/');
    }

    /* How the parent of a widget places it: {grid: [rows, columns]} or {place: [...option names]} */
    placementOf(pointer) {
        const owner = pointer.slice(0, -2);
        const key = pointer[pointer.length - 2];
        if (AREAS.includes(key)) return {grid: this.areaSize(owner, key) || [1, 1]};
        if (key !== 'widgets') return {};
        if (this.kind(owner) === 'page') return {grid: this.gridOf(owner)};
        const entry = this.get(owner);
        const type = entry ? this.types[entry.type] : null;
        if (!type) return {};
        if (type.container === 'grid') return {grid: [entry.rows || 1, entry.columns || 1]};
        return {place: type.place || []};
    }

    gridOf(pagePointer) {
        const page = this.get(pagePointer);
        return page && page.grid_size ? page.grid_size : this.state.grid;
    }

    /* === PANEL ==================================================================================================== */
    render() {
        if (!this.state) return;
        const focused = document.activeElement && this.panel.contains(document.activeElement)
            ? document.activeElement.dataset.key : null;
        const scroll = this.body.scrollTop, treeScroll = this.tree.scrollTop;

        this.renderHead();
        this.renderTree();
        this.tabs.replaceChildren(
            h('button', {class: 'design-tab' + (this.tab === 'widgets' ? ' active' : ''),
                onclick: () => { this.tab = 'widgets'; this.render(); }}, 'Widgets'),
            h('button', {class: 'design-tab' + (this.tab === 'properties' ? ' active' : ''),
                onclick: () => { this.tab = 'properties'; this.render(); }}, 'Properties'));
        this.body.replaceChildren(this.tab === 'widgets' ? this.renderPalette() : this.renderProperties());
        this.body.scrollTop = scroll;
        this.tree.scrollTop = treeScroll;
        if (focused) {
            const element = this.panel.querySelector(`[data-key="${CSS.escape(focused)}"]`);
            if (element) element.focus();
        }
        this.renderOverlay();
    }

    renderHead() {
        const state = this.state;
        const message = state.error ? h('div', {class: 'design-message error'}, state.error)
            : state.note ? h('div', {class: 'design-message'}, state.note) : null;
        this.head.replaceChildren(
            h('div', {class: 'design-title'}, 'Layout editor',
                h('span', {class: 'design-file'}, state.file),
                state.dirty ? h('span', {class: 'design-dirty', title: 'Changes that are not saved yet'}, '●') : null),
            h('div', {class: 'design-toolbar'},
                h('button', {class: 'primary', disabled: !state.dirty, title: 'Save the layout file (Ctrl/Cmd+S)',
                    onclick: () => this.send('save')}, 'Save'),
                h('button', {disabled: !state.can_undo, title: 'Undo (Ctrl/Cmd+Z)',
                    onclick: () => this.send('undo')}, 'Undo'),
                h('button', {disabled: !state.can_redo, title: 'Redo (Ctrl/Cmd+Shift+Z)',
                    onclick: () => this.send('redo')}, 'Redo'),
                h('button', {class: this.preview ? 'on' : '', title: 'Try the widgets instead of arranging them',
                    onclick: () => { this.preview = !this.preview; this.render(); }}, 'Preview')),
            h('label', {class: 'design-check', title: 'Saving also writes <name>.py with a function per widget ' +
                    'to fill in, and <name>_ui.py for autocompletion. Functions you wrote are never changed.'},
                h('input', {type: 'checkbox', checked: state.generate,
                    onchange: (e) => this.send('options', {generate: e.target.checked})}),
                'Write the Python files when saving'),
            message || '',
        );
    }

    /* --- the tree: categories as folders, their pages, and the widgets on each page --- */
    isOpen(pointer, kind, isCurrent) {
        const key = JSON.stringify(pointer);
        if (kind === 'page') return isCurrent ? !this.folded.has(key) : this.folded.has('+' + key);
        return !this.folded.has(key);
    }

    toggle(pointer, kind, isCurrent) {
        const key = JSON.stringify(pointer);
        const flag = kind === 'page' && !isCurrent ? '+' + key : key;
        if (this.folded.has(flag)) this.folded.delete(flag); else this.folded.add(flag);
        this.render();
    }

    renderTree() {
        const current = this.currentPagePointer();
        const rows = [];

        const action = (name, title, onclick) => h('button', {
            class: 'design-act', title: title,
            onclick: (e) => { e.stopPropagation(); onclick(); },
        }, icon(name));

        const row = ({pointer, depth, kind, iconName, name, renameKey, note = '', children = false,
                         isCurrent = false, actions = []}) => {
            const open = children && this.isOpen(pointer, kind, isCurrent);
            const renaming = same(pointer, this.renaming);
            const label = renaming
                ? h('input', {
                    type: 'text', class: 'design-rename', value: name, 'data-key': 'rename', spellcheck: 'false',
                    onclick: (e) => e.stopPropagation(),
                    onkeydown: (e) => {
                        if (e.key === 'Enter') e.target.blur();
                        if (e.key === 'Escape') { this.renaming = null; this.render(); }
                    },
                    onblur: (e) => {
                        if (!same(pointer, this.renaming)) return;
                        this.renaming = null;
                        if (e.target.value.trim() && e.target.value !== name) {
                            this.selected = pointer;
                            this.send('set', {pointer, key: renameKey, value: e.target.value.trim(), keep_empty: true});
                        } else {
                            this.render();
                        }
                    },
                })
                : h('span', {class: 'design-name', title: renameKey ? 'Double-click to rename' : null}, name);
            rows.push(h('div', {
                    class: `design-row is-${kind}` + (same(pointer, this.selected) ? ' selected' : '')
                        + (isCurrent ? ' current' : ''),
                    style: `padding-left: ${4 + depth * 14}px`,
                    onclick: () => this.select(pointer),
                    ondblclick: () => { if (!renameKey) return; this.renaming = pointer; this.render();
                        const input = this.tree.querySelector('.design-rename'); if (input) { input.focus(); input.select(); } },
                },
                h('span', {
                    class: 'design-twist' + (open ? ' open' : '') + (children ? '' : ' none'),
                    onclick: (e) => { e.stopPropagation(); if (children) this.toggle(pointer, kind, isCurrent); },
                }, children ? icon('chevron') : ''),
                icon(iconName, 'design-kind-icon'), label,
                note && !renaming ? h('span', {class: 'design-note'}, note) : '',
                h('span', {class: 'design-acts'}, actions)));
            return open;
        };

        const widgets = (pointer, depth) => {
            (this.get(pointer) || []).forEach((spec, i) => {
                const here = [...pointer, i];
                const type = this.types[spec.type];
                const container = !!(type && type.container);
                const open = row({
                    pointer: here, depth, kind: 'widget', iconName: container ? 'box' : 'widget', name: spec.id,
                    renameKey: 'id', note: shortType(spec.type), children: (spec.widgets || []).length > 0,
                    actions: [action('trash', 'Delete', () => this.send('delete', {pointer: here}))],
                });
                if (open) widgets([...here, 'widgets'], depth + 1);
            });
        };

        const area = (owner, key, depth, note) => {
            const here = [...owner, key];
            const size = this.areaSize(owner, key);
            const count = (this.get(here) || []).length;
            const open = row({
                pointer: here, depth, kind: 'area', iconName: 'area', name: AREA_NAMES[key], renameKey: null,
                note: size ? note : 'off', children: count > 0,
            });
            if (open) widgets(here, depth + 1);
        };

        const categories = (pointer, depth) => {
            (this.get(pointer) || []).forEach((category, i) => {
                const here = [...pointer, i];
                const open = row({
                    pointer: here, depth, kind: 'category', iconName: 'folder', name: category.name || category.id,
                    renameKey: 'name', children: true,
                    actions: [
                        action('pagePlus', 'Add a page to this category', () => this.send('add_page', {pointer: here})),
                        action('folderPlus', 'Add a category inside this one',
                            () => this.send('add_category', {pointer: here})),
                        action('trash', 'Delete this category', () => this.send('delete', {pointer: here})),
                    ],
                });
                if (!open) return;
                (category.pages || []).forEach((page, j) => {
                    const pagePointer = [...here, 'pages', j];
                    const isCurrent = same(pagePointer, current);
                    const count = (page.widgets || []).length;
                    const pageOpen = row({
                        pointer: pagePointer, depth: depth + 1, kind: 'page', iconName: 'page',
                        name: page.name || page.id, renameKey: 'name', children: count > 0, isCurrent,
                        note: isCurrent ? '' : (count ? String(count) : ''),
                        actions: [action('trash', 'Delete this page', () => this.send('delete', {pointer: pagePointer}))],
                    });
                    if (pageOpen) widgets([...pagePointer, 'widgets'], depth + 2);
                });
                area(here, 'headbar', depth + 1, '');
                area(here, 'bottom_group', depth + 1, '');
                categories([...here, 'categories'], depth + 1);
            });
        };
        categories(['categories'], 0);
        area([], 'bottom_group', 0, 'on every page');

        this.tree.replaceChildren(
            h('div', {class: 'design-tree-head'}, 'Pages',
                h('button', {class: 'design-act always', title: 'Add a category to the sidebar',
                    onclick: () => this.send('add_category', {pointer: []})}, icon('folderPlus'))),
            h('div', {class: 'design-tree-rows'},
                rows.length ? rows : h('div', {class: 'design-hint'}, 'No categories yet. Add one with the button above.')));
    }

    /* --- palette: a picture of every widget; click it, or drag it onto the page --- */
    /* Where a widget goes that is clicked in the palette: {pointer, area?, name}, or null */
    addTarget() {
        const selected = this.selected ? this.get(this.selected) : null;
        const kind = this.kind(this.selected);
        if (selected && kind === 'widget') {
            const type = this.types[selected.type];
            if (type && type.container) return {pointer: this.selected, name: selected.id};
        }
        const area = this.selected ? this.areaOf(this.selected) : null;
        if (area) {
            if (!this.areaSize(area.owner, area.area)) return null;
            const owner = area.owner.length ? this.get(area.owner) : null;
            return {pointer: area.owner, area: area.area,
                name: `the ${AREA_NAMES[area.area].toLowerCase()}` + (owner ? ` of "${owner.name || owner.id}"` : '')};
        }
        const pagePointer = this.selected && this.pageOf(this.selected) || this.currentPagePointer();
        const page = pagePointer ? this.get(pagePointer) : null;
        return page ? {pointer: pagePointer, name: `the page "${page.name || page.id}"`} : null;
    }

    renderPalette() {
        const target = this.addTarget();
        const filter = this.paletteFilter.toLowerCase();
        const groups = [];
        for (const entry of this.catalog) {
            if (filter && !entry.type.toLowerCase().includes(filter)
                && !(entry.summary || '').toLowerCase().includes(filter)) continue;
            let group = groups.find(g => g.name === entry.group);
            if (!group) groups.push(group = {name: entry.group, entries: []});
            group.entries.push(entry);
        }
        const card = (entry) => {
            const thumbnail = THUMBNAILS[entry.type];
            return h('button', {
                    class: 'design-card', title: entry.summary || entry.type, disabled: !target, draggable: 'true',
                    onclick: () => this.send('add_widget', {pointer: target.pointer, area: target.area,
                        type: entry.type}),
                    ondragstart: (e) => {
                        this.dragType = entry;
                        e.dataTransfer.effectAllowed = 'copy';
                        e.dataTransfer.setData('text/plain', entry.type);
                    },
                    ondragend: () => { this.dragType = null; this.clearGhost(); },
                },
                h('span', {class: 'design-thumb'}, thumbnail
                    ? h('img', {src: thumbnail, alt: '', draggable: 'false'})
                    : h('span', {class: 'design-thumb-text'}, shortType(entry.type).slice(0, 2))),
                h('span', {class: 'design-card-name'}, shortType(entry.type)));
        };
        return h('div', {class: 'design-section'},
            h('input', {type: 'text', placeholder: 'Search widgets', value: this.paletteFilter,
                'data-key': 'palette-filter',
                oninput: (e) => { this.paletteFilter = e.target.value; this.render(); }}),
            h('div', {class: 'design-hint'}, target
                ? `Drag a widget to where it should go, or click it to add it to ${target.name}.`
                : 'Open a page of the layout first.'),
            groups.map(group => [
                h('div', {class: 'design-group'}, group.name),
                h('div', {class: 'design-cards'}, group.entries.map(card)),
            ]));
    }

    /* --- properties of the selection --- */
    field(label, key, value, {placeholder = '', title = '', isSet = true, keepEmpty = false, color = false} = {}) {
        const pointer = this.selected;
        const commit = (text) => this.send('set', {pointer, key, value: text, keep_empty: keepEmpty});
        const inputs = [];
        if (typeof value === 'boolean' || typeof placeholder === 'boolean') {
            inputs.push(h('select', {'data-key': `f-${key}`, onchange: (e) => commit(e.target.value)},
                h('option', {value: '', selected: typeof value !== 'boolean'},
                    typeof placeholder === 'boolean' ? `default (${placeholder})` : 'default'),
                h('option', {value: 'true', selected: value === true}, 'true'),
                h('option', {value: 'false', selected: value === false}, 'false')));
        } else {
            inputs.push(h('input', {
                type: 'text', value: show(value), placeholder: show(placeholder), 'data-key': `f-${key}`,
                spellcheck: 'false',
                onchange: (e) => commit(e.target.value),
                onkeydown: (e) => { if (e.key === 'Enter') e.target.blur(); },
            }));
            if (color) {
                const hex = colorToHex(value) || colorToHex(placeholder) || '#808080';
                inputs.push(h('input', {type: 'color', value: hex, title: 'Pick a color',
                    onchange: (e) => commit(JSON.stringify(hexToColor(e.target.value)))}));
            }
        }
        return h('div', {class: 'design-field' + (isSet ? ' set' : ''), title: title},
            h('label', {}, label), h('div', {class: 'design-inputs'}, inputs));
    }

    renderProperties() {
        const pointer = this.selected;
        const kind = this.kind(pointer);
        const spec = pointer ? (kind === 'area' ? this.get(pointer) || [] : this.get(pointer)) : null;
        if (!spec) {
            return h('div', {class: 'design-section'},
                h('div', {class: 'design-hint'}, 'Click a widget on the page, or an entry in the list above, to see '
                    + 'and change its properties.'));
        }
        if (kind === 'area') return this.renderAreaProperties(pointer);
        if (kind === 'category') return this.renderCategoryProperties(pointer, spec);
        if (kind === 'page') return this.renderPageProperties(pointer, spec);
        return this.renderWidgetProperties(pointer, spec);
    }

    renderAreaProperties(pointer) {
        const owner = pointer.slice(0, -1), key = pointer[pointer.length - 1];
        const size = this.areaSize(owner, key);
        const category = owner.length ? this.get(owner) : null;
        const where = category ? `the category "${category.name || category.id}"` : 'the GUI';
        const parts = [h('h3', {}, `${AREA_NAMES[key]} of ${where}`)];
        if (key === 'headbar') {
            parts.push(h('div', {class: 'design-hint'}, 'One row of 20 cells above the pages, shown while this '
                + 'category is open. Drag widgets from the Widgets tab into it.'));
        } else if (!size) {
            parts.push(h('div', {class: 'design-hint'}, 'This category has no bottom area yet. It appears next to '
                + 'the terminal while the category is open.'));
            parts.push(h('div', {class: 'design-actions'}, h('button', {class: 'primary',
                onclick: () => this.send('set_area', {pointer: owner, area: key, rows: 2, columns: 4})},
                'Give it a bottom area')));
        } else {
            parts.push(h('div', {class: 'design-hint'}, category
                ? 'Next to the terminal, shown while this category is open. Drag widgets from the Widgets tab into it.'
                : 'Next to the emergency button, the same on every page. Drag widgets from the Widgets tab into it.'));
            const input = (label, index) => h('div', {}, h('label', {}, label), h('input', {
                type: 'number', min: 1, value: size[index], 'data-key': `area-${label}`,
                onchange: (e) => {
                    const next = [...size];
                    next[index] = e.target.value;
                    this.send('set_area', {pointer: owner, area: key, rows: next[0], columns: next[1]});
                },
            }));
            parts.push(h('div', {class: 'design-field set'}, h('label', {}, 'cells'),
                h('div', {class: 'design-four'}, input('rows', 0), input('columns', 1))));
            parts.push(h('div', {class: 'design-hint'}, 'Changing the size loads the page again.'));
        }
        return h('div', {class: 'design-section'}, parts);
    }

    renderCategoryProperties(pointer, spec) {
        return h('div', {class: 'design-section'}, h('h3', {}, 'Category'),
            this.field('id', 'id', spec.id, {keepEmpty: true, title: 'Part of the path of every widget below'}),
            this.field('name', 'name', spec.name, {placeholder: spec.id, title: 'Text in the sidebar'}),
            this.field('icon', 'icon', spec.icon, {placeholder: '📁', title: 'A character or emoji, or an image path'}),
            h('div', {class: 'design-actions'},
                h('button', {onclick: () => this.send('add_page', {pointer})}, '+ Page'),
                h('button', {onclick: () => this.send('add_category', {pointer})}, '+ Sub-category'),
                h('button', {class: 'danger', onclick: () => this.send('delete', {pointer})}, 'Delete')));
    }

    renderPageProperties(pointer, spec) {
        return h('div', {class: 'design-section'}, h('h3', {}, 'Page'),
            this.field('id', 'id', spec.id, {keepEmpty: true}),
            this.field('name', 'name', spec.name, {placeholder: spec.id, title: 'Text on the tab'}),
            this.field('grid_size', 'grid_size', spec.grid_size, {
                placeholder: this.state.grid, isSet: !!spec.grid_size,
                title: 'Rows and columns of this page as [rows, columns]; empty for the default',
            }),
            h('div', {class: 'design-actions'},
                h('button', {class: 'danger', onclick: () => this.send('delete', {pointer})}, 'Delete page')));
    }

    renderWidgetProperties(pointer, spec) {
        const type = this.types[spec.type] || {options: [], main: [], events: [], summary: ''};
        const placement = this.placementOf(pointer);
        const parts = [h('h3', {}, String(spec.type),
            h('span', {}, h('button', {class: 'small', title: 'Duplicate (Ctrl/Cmd+D)',
                    onclick: () => this.send('duplicate', {pointer})}, 'Duplicate'), ' ',
                h('button', {class: 'small danger', title: 'Delete (Del)',
                    onclick: () => this.send('delete', {pointer})}, 'Delete')))];
        if (type.summary) parts.push(h('div', {class: 'design-hint'}, type.summary));
        parts.push(this.field('id', 'id', spec.id, {
            keepEmpty: true, title: 'The name of the widget in Python: ui.' + spec.id,
        }));

        if (placement.grid) {
            parts.push(h('div', {class: 'design-field set'}, h('label', {}, 'cells'),
                h('div', {class: 'design-four'}, GRID_KEYS.map(key => h('div', {},
                    h('label', {}, key),
                    h('input', {
                        type: 'number', min: 1, value: spec[key] ?? '', 'data-key': `f-${key}`,
                        onchange: (e) => this.send('set', {pointer, key, value: e.target.value}),
                    }))))));
        }
        for (const key of placement.place || []) {
            parts.push(this.field(key, `place.${key}`, (spec.place || {})[key], {
                isSet: (spec.place || {})[key] !== undefined,
                title: {size: 'Fixed size in px along the stack', grow: 'Share of the space that is left',
                    title: 'Text on the tab'}[key] || '',
            }));
        }
        parts.push(this.field('bind', 'bind', typeof spec.bind === 'object' ? spec.bind.target : spec.bind, {
            isSet: !!spec.bind, placeholder: 'e.g. controller.gain',
            title: 'A value of your program this widget stays in sync with, looked up by name when the GUI starts',
        }));

        // options: the ones that are set first, the rest on demand
        const known = Object.fromEntries(type.options.map(option => [option.name, option]));
        const setKeys = Object.keys(spec).filter(key => !RESERVED.includes(key));
        const option = (name) => {
            const info = known[name] || {default: null, description: ''};
            const value = spec[name];
            return this.field(name, name, value, {
                placeholder: info.default, isSet: value !== undefined, title: info.description,
                color: /color/i.test(name) && (Array.isArray(value ?? info.default) || (value ?? info.default) == null),
            });
        };
        // the important options of this type in their own order, then whatever else is set
        const main = (type.main || []).filter(name => !RESERVED.includes(name));
        const shown = [...main, ...setKeys.filter(key => !main.includes(key))];
        parts.push(h('div', {class: 'design-group'}, 'Options'));
        parts.push(shown.map(option));
        const rest = type.options.filter(o => !shown.includes(o.name) && !RESERVED.includes(o.name));
        if (rest.length) {
            parts.push(h('div', {class: 'design-actions'},
                h('button', {class: 'small' + (this.allOptions ? ' on' : ''),
                    onclick: () => { this.allOptions = !this.allOptions; this.render(); }},
                    this.allOptions ? 'Fewer options' : `More options (${rest.length})`)));
            if (this.allOptions) {
                const filter = this.optionFilter.toLowerCase();
                parts.push(h('input', {type: 'text', placeholder: 'Search options', value: this.optionFilter,
                    'data-key': 'option-filter', style: 'margin: 6px 0 4px',
                    oninput: (e) => { this.optionFilter = e.target.value; this.render(); }}));
                parts.push(rest.filter(o => !filter || o.name.toLowerCase().includes(filter)
                    || (o.description || '').toLowerCase().includes(filter)).map(o => option(o.name)));
            }
        }

        const handlers = (this.state.handlers || {})[this.pathOf(pointer)] || [];
        if (handlers.length) {
            parts.push(h('div', {class: 'design-group',
                title: 'A function with one of these names in your program is called when it happens'},
                'Functions in Python'));
            parts.push(h('div', {class: 'design-code'}, handlers.map(name => h('div', {}, `def ${name}(…)`))));
        }
        return h('div', {class: 'design-section'}, parts);
    }

    /* === OVERLAYS ================================================================================================= */
    /* The places that take widgets by cell and are on screen: the open page, the top bar and the bottom area of
       its category, the bottom area of the GUI. Each: {element, list (pointer of its list of widgets), size} */
    surfaces() {
        const list = [];
        const page = this.currentPage();
        const pagePointer = this.currentPagePointer();
        if (page && pagePointer) {
            list.push({element: page.grid, list: [...pagePointer, 'widgets'], size: this.gridOf(pagePointer),
                page: true});
            const owner = pagePointer.slice(0, -2);
            const category = this.gui.category;
            if (category && category.headbar && category.headbar.gridDiv) {
                list.push({element: category.headbar.gridDiv, list: [...owner, 'headbar'],
                    size: this.areaSize(owner, 'headbar')});
            }
            const size = this.areaSize(owner, 'bottom_group');
            if (size && category && category.bottom_group && category.bottom_group.gridDiv) {
                list.push({element: category.bottom_group.gridDiv, list: [...owner, 'bottom_group'], size});
            }
        }
        const bottom = this.gui.bottom_group;
        if (bottom && bottom.gridDiv) {
            list.push({element: bottom.gridDiv, list: ['bottom_group'], size: this.areaSize([], 'bottom_group')});
        }
        return list.filter(surface => surface.element && surface.element.isConnected);
    }

    watchPage() {
        if (!this.state || this.drag) return;
        const page = this.currentPage();
        const key = page ? page.id : '';
        const missing = !this.preview && this.surfaces()
            .some(surface => !surface.element.querySelector(':scope > .design-overlay'));
        if (key !== this.overlayKey || missing) this.render();
    }

    removeOverlay() {
        document.querySelectorAll('.design-overlay').forEach(element => element.remove());
        this.ghost = null;
    }

    renderOverlay() {
        this.removeOverlay();
        document.body.classList.toggle('show-grid', !this.preview);   // the cells of the grid, as with Alt+G
        const page = this.currentPage();
        this.overlayKey = page ? page.id : '';
        if (page && this.state.pages[page.id]) {
            this.lastPage = page.id;
            try { window.sessionStorage.setItem(LAST_PAGE_KEY, page.id); } catch (e) { /* no storage */ }
        }
        if (this.preview) return;
        for (const surface of this.surfaces()) this.renderSurface(surface);
    }

    renderSurface(surface) {
        const [rows, columns] = surface.size;
        const style = getComputedStyle(surface.element);
        if (style.position === 'static') surface.element.style.position = 'relative';
        const overlay = h('div', {class: 'design-overlay' + (surface.page ? '' : ' area')});
        overlay.style.gridTemplateRows = `repeat(${rows}, 1fr)`;
        overlay.style.gridTemplateColumns = `repeat(${columns}, 1fr)`;
        overlay.style.gap = style.gap;
        overlay.style.padding = style.padding;
        overlay.addEventListener('pointerdown', (e) => {
            if (e.target !== overlay) return;
            if (surface.page) { if (this.selected) this.select(null); }
            else this.select(surface.list, false);      // an area: what is added next goes here
        });
        // a widget dragged from the palette: show where it would go, add it there when dropped
        overlay.addEventListener('dragover', (e) => {
            if (!this.dragType) return;
            e.preventDefault();
            const rect = this.dropRect(e, overlay, surface);
            if (!this.ghost || this.ghost.parentElement !== overlay) {
                this.clearGhost();
                this.ghost = h('div', {class: 'design-ghost'});
                overlay.appendChild(this.ghost);
            }
            this.placeBox(this.ghost, rect);
            this.ghost.classList.toggle('invalid', !rect.valid);
            this.ghost.textContent = shortType(this.dragType.type);
            e.dataTransfer.dropEffect = rect.valid ? 'copy' : 'none';
        });
        overlay.addEventListener('dragleave', (e) => {
            if (!overlay.contains(e.relatedTarget)) this.clearGhost();
        });
        overlay.addEventListener('drop', (e) => {
            if (!this.dragType) return;
            e.preventDefault();
            const rect = this.dropRect(e, overlay, surface);
            const type = this.dragType.type;
            this.dragType = null;
            this.clearGhost();
            if (rect.valid) {
                const key = surface.list[surface.list.length - 1];
                this.send('add_widget', {pointer: surface.list.slice(0, -1), area: key === 'widgets' ? null : key,
                    type: type, row: rect.row, column: rect.column, width: rect.width, height: rect.height});
            }
        });

        (this.get(surface.list) || []).forEach((spec, index) => {
            if (!GRID_KEYS.every(key => Number.isFinite(spec[key]))) return;
            const pointer = [...surface.list, index];
            const box = h('div', {class: 'design-box' + (same(pointer, this.selected) ? ' selected' : '')},
                h('span', {class: 'design-tag'}, `${spec.id} · ${shortType(spec.type)}`),
                HANDLES.map(dir => h('span', {class: 'design-handle', 'data-dir': dir})));
            this.placeBox(box, spec);
            box.addEventListener('pointerdown', (e) => this.startDrag(e, overlay, box, pointer, spec, rows, columns));
            overlay.appendChild(box);
        });
        if (same(surface.list, this.selected)) overlay.classList.add('selected');
        surface.element.appendChild(overlay);
    }

    clearGhost() {
        if (this.ghost) this.ghost.remove();
        this.ghost = null;
    }

    /* Size of a cell of the overlay and where its first cell starts, in px */
    cellMetrics(overlay, rows, columns) {
        const bounds = overlay.getBoundingClientRect();
        const style = getComputedStyle(overlay);
        const gapX = parseFloat(style.columnGap) || 0, gapY = parseFloat(style.rowGap) || 0;
        const left = parseFloat(style.paddingLeft) || 0, top = parseFloat(style.paddingTop) || 0;
        const innerWidth = bounds.width - left - (parseFloat(style.paddingRight) || 0);
        const innerHeight = bounds.height - top - (parseFloat(style.paddingBottom) || 0);
        return {cellX: (innerWidth + gapX) / columns, cellY: (innerHeight + gapY) / rows,
            x0: bounds.left + left, y0: bounds.top + top};
    }

    /* Where a widget dragged from the palette would land: centred under the pointer, kept inside the surface */
    dropRect(event, overlay, surface) {
        const [rows, columns] = surface.size;
        const metrics = this.cellMetrics(overlay, rows, columns);
        const [w, h0] = this.dragType.size;
        // the sizes of the palette are meant for a page of 18 x 50 cells; the areas have few, large cells
        const width = surface.page ? Math.min(columns, Math.max(1, Math.round(w * columns / 50))) : 1;
        const height = surface.page ? Math.min(rows, Math.max(1, Math.round(h0 * rows / 18))) : 1;
        const column = Math.floor((event.clientX - metrics.x0) / metrics.cellX) + 1 - Math.floor(width / 2);
        const row = Math.floor((event.clientY - metrics.y0) / metrics.cellY) + 1 - Math.floor(height / 2);
        const rect = {
            row: Math.max(1, Math.min(rows - height + 1, row)),
            column: Math.max(1, Math.min(columns - width + 1, column)), width, height,
        };
        const others = (this.get(surface.list) || [])
            .filter(other => GRID_KEYS.every(key => Number.isFinite(other[key])));
        rect.valid = !others.some(o => rect.column < o.column + o.width && o.column < rect.column + rect.width
            && rect.row < o.row + o.height && o.row < rect.row + rect.height);
        return rect;
    }

    placeBox(box, rect) {
        box.style.gridArea = `${rect.row} / ${rect.column} / span ${rect.height} / span ${rect.width}`;
    }

    startDrag(event, overlay, box, pointer, spec, rows, columns) {
        if (event.button !== 0) return;
        event.preventDefault();
        event.stopPropagation();
        const {cellX, cellY} = this.cellMetrics(overlay, rows, columns);
        const others = (this.get(pointer.slice(0, -1)) || []).filter(other => other !== spec
            && GRID_KEYS.every(key => Number.isFinite(other[key])));
        const start = {row: spec.row, column: spec.column, width: spec.width, height: spec.height};
        const dir = event.target.dataset && event.target.dataset.dir || 'move';
        const tag = box.querySelector('.design-tag');
        const label = tag.textContent;

        this.drag = {rect: {...start}, valid: true, moved: false};
        box.setPointerCapture(event.pointerId);
        if (!same(pointer, this.selected)) {
            this.selected = pointer;
            document.querySelectorAll('.design-box.selected').forEach(other => other.classList.remove('selected'));
            box.classList.add('selected');
        }

        const onMove = (e) => {
            const dc = Math.round((e.clientX - event.clientX) / cellX);
            const dr = Math.round((e.clientY - event.clientY) / cellY);
            const rect = {...start};
            if (dir === 'move') {
                rect.column = Math.max(1, Math.min(columns - rect.width + 1, start.column + dc));
                rect.row = Math.max(1, Math.min(rows - rect.height + 1, start.row + dr));
            } else {
                if (dir.includes('e')) rect.width = Math.max(1, Math.min(columns - start.column + 1, start.width + dc));
                if (dir.includes('s')) rect.height = Math.max(1, Math.min(rows - start.row + 1, start.height + dr));
                if (dir.includes('w')) {
                    const shift = Math.max(1 - start.column, Math.min(start.width - 1, dc));
                    rect.column = start.column + shift;
                    rect.width = start.width - shift;
                }
                if (dir.includes('n')) {
                    const shift = Math.max(1 - start.row, Math.min(start.height - 1, dr));
                    rect.row = start.row + shift;
                    rect.height = start.height - shift;
                }
            }
            const valid = !others.some(o => rect.column < o.column + o.width && o.column < rect.column + rect.width
                && rect.row < o.row + o.height && o.row < rect.row + rect.height);
            this.drag.rect = rect;
            this.drag.valid = valid;
            this.drag.moved = this.drag.moved || !same(rect, start);
            this.placeBox(box, rect);
            box.classList.toggle('invalid', !valid);
            tag.textContent = `row ${rect.row}, column ${rect.column} · ${rect.width} × ${rect.height}`;
        };

        const onUp = () => {
            box.removeEventListener('pointermove', onMove);
            box.removeEventListener('pointerup', onUp);
            box.removeEventListener('pointercancel', onUp);
            const drag = this.drag;
            this.drag = null;
            tag.textContent = label;
            if (drag.moved && drag.valid && !same(drag.rect, start)) {
                this.send('move', {pointer, ...drag.rect});     // the answer redraws everything
            } else {
                if (!drag.moved) this.tab = 'properties';       // a plain click: show what was clicked
                this.render();
            }
        };

        box.addEventListener('pointermove', onMove);
        box.addEventListener('pointerup', onUp);
        box.addEventListener('pointercancel', onUp);
    }

    /* === KEYBOARD ================================================================================================= */
    onKeyDown(e) {
        if (!this.state) return;
        const target = e.target;
        const typing = target && (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA'
            || target.tagName === 'SELECT' || target.isContentEditable);
        const mod = e.metaKey || e.ctrlKey;
        const handled = () => { e.preventDefault(); e.stopPropagation(); };

        if (mod && e.code === 'KeyS') {
            handled();
            if (typing) target.blur();
            window.setTimeout(() => this.send('save'), typing ? 150 : 0);  // let a field being edited commit first
            return;
        }
        if (typing) return;

        if (mod && e.code === 'KeyZ') {
            handled();
            this.send(e.shiftKey ? 'redo' : 'undo');
            return;
        }
        if (e.key === 'Escape' && this.selected) {
            handled();
            this.select(null);
            this.tab = 'widgets';
            this.render();
            return;
        }
        if (this.preview || !this.selected || this.kind(this.selected) !== 'widget') return;
        const pointer = this.selected;
        const spec = this.get(pointer);
        if (!spec) return;

        if (mod && e.code === 'KeyD') {
            handled();
            this.send('duplicate', {pointer});
        } else if (e.key === 'Delete' || e.key === 'Backspace') {
            handled();
            this.send('delete', {pointer});
        } else if (e.key.startsWith('Arrow') && GRID_KEYS.every(key => Number.isFinite(spec[key]))) {
            handled();
            const [dr, dc] = {ArrowUp: [-1, 0], ArrowDown: [1, 0], ArrowLeft: [0, -1], ArrowRight: [0, 1]}[e.key];
            const change = e.shiftKey
                ? {width: Math.max(1, spec.width + dc), height: Math.max(1, spec.height + dr)}
                : {row: Math.max(1, spec.row + dr), column: Math.max(1, spec.column + dc)};
            this.send('move', {pointer, ...change});
            Object.assign(spec, change);    // so that the next key press continues from here; the answer corrects it
        }
    }
}
