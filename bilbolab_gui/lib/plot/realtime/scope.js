/**
 * Scope: a live plot whose data the user picks (Python: lib/plot/realtime/scope.py).
 *
 * Toolbar (top left): sources panel, pause, time window. The panel lists the sources the application registered,
 * grouped and searchable, with live values; ticking one plots it. Below the list: y range per unit, time window,
 * clear, reset. All changes go to Python, which owns the selection and sends the new state to every browser.
 * Each browser also keeps the selection in localStorage and offers it again after the application restarts.
 */
import "./scope.css";
import {getColor} from "../../helpers.js";
import {RT_Plot_Widget} from "./rt_plot.js";

const ICON_SOURCES = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 6h10M4 12h16M4 18h7"/><circle cx="17" cy="6" r="2"/><circle cx="14" cy="18" r="2"/></svg>';
const ICON_PAUSE = '<svg viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/></svg>';
const ICON_PLAY = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M7 5l12 7-12 7z"/></svg>';

const STORE_PREFIX = 'scope:';

export class ScopeWidget extends RT_Plot_Widget {
    constructor(id, payload = {}) {
        super(id, payload);
        const scope = payload.scope || {};
        this.sources = scope.sources || [];
        this.state = scope.state || {selected: [], ranges: {}, window: 10, units: [], windows: [5, 10, 30, 60]};
        this.values = {};
        this.paused = false;
        this.panelOpen = false;
        this.filter = '';

        this.element.classList.add('scope');
        this._buildToolbar();
        this._buildPanel();
        this._buildEmptyHint();
        this._render();
        // after the constructor: only then the parent listens to this widget's events
        setTimeout(() => this._restoreSaved(), 0);
    }

    // === CALLED FROM PYTHON ==========================================================================================
    setSources(sources) {
        this.sources = sources || [];
        this._renderList();
    }

    setState(state) {
        if (!state) return;
        this.state = state;
        this._save();
        this._render();
    }

    setValues(values) {
        this.values = values || {};
        if (this.panelOpen) this._renderValues();
    }

    // === UI ==========================================================================================================
    _send(event, data = {}) {
        this.callbacks.get('event').call({id: this.id, event, data});
    }

    _buildToolbar() {
        const bar = document.createElement('div');
        bar.className = 'scope__toolbar';

        this.sourcesButton = this._toolButton(ICON_SOURCES, 'Choose data', () => this._togglePanel());
        this.sourcesButton.classList.add('scope__tool--sources');
        this.pauseButton = this._toolButton(ICON_PAUSE, 'Pause', () => this._setPaused(!this.paused));
        this.windowButton = this._toolButton('', 'Time window (click: next)', () => {
            const windows = this.state.windows || [5, 10, 30, 60];
            const i = windows.indexOf(this.state.window);
            this._send('scope_window', {window: windows[(i + 1) % windows.length]});
        });
        this.windowButton.classList.add('scope__tool--text');
        bar.append(this.sourcesButton, this.pauseButton, this.windowButton);
        this.element.appendChild(bar);
    }

    _toolButton(html, title, onClick) {
        const b = document.createElement('button');
        b.className = 'scope__tool';
        b.type = 'button';
        b.title = title;
        b.innerHTML = html;
        b.addEventListener('click', (e) => {
            e.stopPropagation();
            onClick();
        });
        return b;
    }

    _buildEmptyHint() {
        this.emptyHint = document.createElement('button');
        this.emptyHint.type = 'button';
        this.emptyHint.className = 'scope__empty';
        this.emptyHint.innerHTML = `${ICON_SOURCES}<span>Choose data to plot</span>`;
        this.emptyHint.addEventListener('click', () => this._togglePanel(true));
        this.element.appendChild(this.emptyHint);
    }

    _buildPanel() {
        const panel = document.createElement('div');
        panel.className = 'scope__panel';
        panel.addEventListener('pointerdown', (e) => e.stopPropagation());
        panel.addEventListener('wheel', (e) => e.stopPropagation());

        const head = document.createElement('div');
        head.className = 'scope__panel-head';
        this.search = document.createElement('input');
        this.search.type = 'search';
        this.search.placeholder = 'Search data…';
        this.search.className = 'scope__search';
        this.search.addEventListener('input', () => {
            this.filter = this.search.value.trim().toLowerCase();
            this._renderList();
        });
        this.search.addEventListener('keydown', (e) => {
            e.stopPropagation();
            if (e.key === 'Escape') this._togglePanel(false);
        });
        const close = this._toolButton('×', 'Close', () => this._togglePanel(false));
        close.classList.add('scope__close');
        head.append(this.search, close);

        this.list = document.createElement('div');
        this.list.className = 'scope__list';

        this.settings = document.createElement('div');
        this.settings.className = 'scope__settings';

        panel.append(head, this.list, this.settings);
        this.panel = panel;
        this.element.appendChild(panel);
    }

    _togglePanel(open = !this.panelOpen) {
        if (open === this.panelOpen) return;
        this.panelOpen = open;
        this.panel.classList.toggle('open', open);
        this.element.classList.toggle('scope--panel-open', open);  // hides the maximize button under the panel
        this.sourcesButton.classList.toggle('active', open);
        this._send('scope_panel', {open});
        if (open) {
            this._renderList();
            this._renderSettings();
            setTimeout(() => this.search.focus({preventScroll: true}), 50);
        }
    }

    _setPaused(paused) {
        this.paused = paused;
        this.plot.setPaused?.(paused);
        this.pauseButton.innerHTML = paused ? ICON_PLAY : ICON_PAUSE;
        this.pauseButton.title = paused ? 'Resume' : 'Pause';
        this.pauseButton.classList.toggle('active', paused);
        this.element.classList.toggle('scope--paused', paused);
    }

    // === RENDER ======================================================================================================
    _render() {
        this.windowButton.textContent = `${this.state.window} s`;
        this.emptyHint.style.display = this.state.selected?.length ? 'none' : '';
        this.sourcesButton.dataset.count = this.state.selected?.length || '';
        this._renderList();
        this._renderSettings();
    }

    _renderList() {
        if (!this.list || !this.panelOpen) return;
        const selected = new Set(this.state.selected || []);
        const colors = this.state.colors || {};
        const f = this.filter;
        const groups = new Map();
        for (const s of this.sources) {
            const text = `${s.group} ${s.name} ${s.id} ${s.unit}`.toLowerCase();
            if (f && !f.split(/\s+/).every((w) => text.includes(w))) continue;
            const g = s.group || 'Other';
            if (!groups.has(g)) groups.set(g, []);
            groups.get(g).push(s);
        }
        this.list.innerHTML = '';
        this._valueCells = {};
        if (!groups.size) {
            const empty = document.createElement('div');
            empty.className = 'scope__none';
            empty.textContent = this.sources.length ? 'Nothing matches' : 'No data sources';
            this.list.appendChild(empty);
            return;
        }
        for (const [group, items] of groups) {
            const head = document.createElement('div');
            head.className = 'scope__group';
            const n = items.filter((s) => selected.has(s.id)).length;
            head.innerHTML = `<span>${escapeHtml(group)}</span><span class="scope__group-count">${n ? n : ''}</span>`;
            this.list.appendChild(head);
            for (const s of items) {
                const row = document.createElement('button');
                row.type = 'button';
                row.className = 'scope__row';
                const on = selected.has(s.id);
                row.classList.toggle('on', on);
                if (s.description) row.title = s.description;
                const color = on && colors[s.id] ? getColor(colors[s.id]) : '';
                row.innerHTML = `<span class="scope__check" style="${color ? `--c:${color}` : ''}"></span>`
                    + `<span class="scope__name">${escapeHtml(s.name)}</span>`
                    + `<span class="scope__unit">${escapeHtml(s.unit || '')}</span>`
                    + `<span class="scope__value"></span>`;
                row.addEventListener('click', () => this._send('scope_toggle', {id: s.id}));
                this._valueCells[s.id] = {cell: row.querySelector('.scope__value'), row, precision: s.precision};
                this.list.appendChild(row);
            }
        }
        this._renderValues();
    }

    _renderValues() {
        for (const [id, {cell, row, precision}] of Object.entries(this._valueCells || {})) {
            const v = this.values[id];
            const missing = v === null || v === undefined;
            cell.textContent = missing ? 'no data' : formatValue(v, precision);
            row.classList.toggle('missing', missing && id in this.values);
        }
    }

    _renderSettings() {
        if (!this.settings || !this.panelOpen) return;
        const s = this.settings;
        s.innerHTML = '';
        const units = this.state.units || [];
        if (units.length) {
            const title = document.createElement('div');
            title.className = 'scope__group';
            title.innerHTML = '<span>Y range</span>';
            s.appendChild(title);
            for (const unit of units) {
                const r = (this.state.ranges || {})[unit] || {};
                const row = document.createElement('div');
                row.className = 'scope__range';
                const label = document.createElement('span');
                label.className = 'scope__range-unit';
                label.textContent = unit || '–';
                const lo = this._numberInput(r.min, 'min');
                const hi = this._numberInput(r.max, 'max');
                const apply = () => this._send('scope_range', {unit, min: lo.value, max: hi.value});
                lo.addEventListener('change', apply);
                hi.addEventListener('change', apply);
                const auto = this._toolButton('auto', 'Automatic range', () => this._send('scope_range', {unit}));
                auto.classList.add('scope__auto');
                auto.classList.toggle('active', r.min == null && r.max == null);
                row.append(label, lo, hi, auto);
                s.appendChild(row);
                // which lines use this unit
                const names = document.createElement('div');
                names.className = 'scope__range-names';
                const colors = this.state.colors || {};
                for (const sid of this.state.selected || []) {
                    const src = this.sources.find((x) => x.id === sid);
                    if (!src || (src.unit || '') !== (unit || '')) continue;
                    const item = document.createElement('span');
                    item.className = 'scope__range-name';
                    item.innerHTML = `<i style="background:${colors[sid] ? getColor(colors[sid]) : 'currentColor'}"></i>`
                        + escapeHtml(src.label || src.name);
                    names.appendChild(item);
                }
                s.appendChild(names);
            }
        }
        const actions = document.createElement('div');
        actions.className = 'scope__actions';
        const windows = document.createElement('div');
        windows.className = 'scope__windows';
        for (const w of this.state.windows || []) {
            const b = this._toolButton(`${w} s`, `Show the last ${w} s`, () => this._send('scope_window', {window: w}));
            b.classList.add('scope__pill');
            b.classList.toggle('active', w === this.state.window);
            windows.appendChild(b);
        }
        const clear = this._toolButton('Clear', 'Clear the plotted lines', () => this.plot.clearData());
        const reset = this._toolButton('Reset', 'Back to the default selection', () => this._send('scope_reset'));
        clear.classList.add('scope__pill');
        reset.classList.add('scope__pill');
        actions.append(windows, clear, reset);
        s.appendChild(actions);
    }

    _numberInput(value, placeholder) {
        const input = document.createElement('input');
        input.type = 'number';
        input.step = 'any';
        input.placeholder = placeholder;
        input.className = 'scope__number';
        if (value !== null && value !== undefined) input.value = value;
        input.addEventListener('keydown', (e) => {
            e.stopPropagation();
            if (e.key === 'Enter') input.blur();
        });
        return input;
    }

    // === PERSISTENCE =================================================================================================
    _storeKey() {
        return STORE_PREFIX + this.id;
    }

    _save() {
        try {
            if (this.state.modified) {
                const {selected, ranges, window} = this.state;
                localStorage.setItem(this._storeKey(), JSON.stringify({selected, ranges, window}));
            } else {
                localStorage.removeItem(this._storeKey());
            }
        } catch {
            // storage unavailable: the selection just isn't kept
        }
    }

    _restoreSaved() {
        if (this.state.modified) return;
        let saved = null;
        try {
            saved = JSON.parse(localStorage.getItem(this._storeKey()) || 'null');
        } catch {
            saved = null;
        }
        if (saved && Array.isArray(saved.selected)) this._send('scope_restore', {state: saved});
    }
}

function formatValue(v, precision = 2) {
    const a = Math.abs(v);
    if (a !== 0 && (a >= 1e6 || a < 1e-3)) return v.toExponential(2);
    return v.toFixed(precision);
}

function escapeHtml(text) {
    return String(text ?? '').replace(/[&<>"']/g, (c) => ({
        '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
    })[c]);
}
