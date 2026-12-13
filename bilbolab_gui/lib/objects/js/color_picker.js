// === COLOR PICKER WIDGET =============================================================================================
// Python side: lib/objects/python/color_picker.py. The wheel, box and slider controls are iro.js components
// (https://iro.js.org); this class lays them out to fit the widget and keeps them in sync.
//
// The colour is held as HSV (h 0..360, s and v 0..100, iro's convention), so the hue survives grey colours.
// Python sees [r, g, b] floats from 0 to 1.
import iro from '@jaames/iro';
import {Widget} from "../objects.js";

const MODE_LABELS = {wheel: 'Wheel', box: 'Box', sliders: 'Sliders'};

// rows of the slider mode: label, iro slider type, maximum of the number field, how to read/write the colour
const SLIDER_ROWS = [
    {key: 'r', label: 'R', sliderType: 'red', max: 255},
    {key: 'g', label: 'G', sliderType: 'green', max: 255},
    {key: 'b', label: 'B', sliderType: 'blue', max: 255},
    {key: 'h', label: 'H', sliderType: 'hue', max: 360},
    {key: 's', label: 'S', sliderType: 'saturation', max: 100},
    {key: 'v', label: 'V', sliderType: 'value', max: 100},
];

const clamp = (x, lo, hi) => Math.min(hi, Math.max(lo, x));

function rgbFloatsToHsv(rgb) {
    const [r, g, b] = (rgb || [1, 1, 1]).map(c => clamp(Number(c) || 0, 0, 1) * 255);
    return iro.Color.rgbToHsv({r, g, b});
}

function hsvToRgbFloats(hsv) {
    const {r, g, b} = iro.Color.hsvToRgb(hsv);
    return [r, g, b].map(c => Math.round(c / 255 * 10000) / 10000);
}

function hsvToHex(hsv) {
    const {r, g, b} = iro.Color.hsvToRgb(hsv);
    return '#' + [r, g, b].map(c => Math.round(c).toString(16).padStart(2, '0')).join('');
}

function parseHex(text) {
    let s = String(text || '').trim().replace(/^#/, '');
    if (/^[0-9a-f]{3}$/i.test(s)) s = s.split('').map(c => c + c).join('');
    if (!/^[0-9a-f]{6}$/i.test(s)) return null;
    return [0, 2, 4].map(i => parseInt(s.slice(i, i + 2), 16) / 255);
}

export class ColorPickerWidget extends Widget {
    constructor(id, data = {}) {
        super(id, data);
        const defaults = {
            title: '',
            value: [1, 1, 1],
            swatches: null,
            max_updates_per_second: 10,
            mode: 'wheel',
            modes: ['wheel', 'box', 'sliders'],
        };
        this.configuration = {...defaults, ...this.configuration};

        this.hsv = rgbFloatsToHsv(this.configuration.value);
        this.pickers = [];          // iro pickers of the current mode: [{picker, row?}]
        this._builtFor = null;      // mode and size the pickers were built for
        this._dragging = false;
        this._lastSent = 0;
        this._trailingTimer = null;

        this.element = this.initializeElement();
        this.configureElement(this.element);
        this.assignListeners(this.element);
    }

    /* === ELEMENT ================================================================================================== */
    initializeElement() {
        const el = document.createElement('div');
        el.id = this.id;
        el.classList.add('widget', 'colorPicker');

        el.innerHTML = `
            <div class="cp__head">
                <span class="cp__title"></span>
                <div class="cp__modes" role="tablist"></div>
            </div>
            <div class="cp__body"></div>
            <div class="cp__foot">
                <div class="cp__preview" title="Current colour"></div>
                <input class="cp__hex" type="text" spellcheck="false" maxlength="7" aria-label="Hex colour">
                <div class="cp__swatches"></div>
            </div>`;
        this.titleEl = el.querySelector('.cp__title');
        this.modesEl = el.querySelector('.cp__modes');
        this.body = el.querySelector('.cp__body');
        this.preview = el.querySelector('.cp__preview');
        this.hexInput = el.querySelector('.cp__hex');
        this.swatchesEl = el.querySelector('.cp__swatches');

        this.hexInput.addEventListener('change', () => this._onHexInput());
        this.hexInput.addEventListener('keydown', e => {
            if (e.key === 'Enter') this.hexInput.blur();
            if (e.key === 'Escape') {
                this.hexInput.value = hsvToHex(this.hsv);
                this.hexInput.blur();
            }
        });
        return el;
    }

    configureElement(element) {
        super.configureElement(element);
        const c = this.configuration;

        this.titleEl.textContent = c.title || '';
        this.titleEl.hidden = !c.title;

        // mode buttons
        const modes = (c.modes || []).filter(m => MODE_LABELS[m]);
        if (!modes.includes(c.mode)) c.mode = modes[0] || 'wheel';
        this.modesEl.innerHTML = '';
        this.modesEl.hidden = modes.length < 2;
        this.element.toggleAttribute('data-single-mode', modes.length < 2);
        for (const mode of modes) {
            const button = document.createElement('button');
            button.type = 'button';
            button.className = 'cp__mode';
            button.textContent = MODE_LABELS[mode];
            button.dataset.mode = mode;
            button.setAttribute('role', 'tab');
            button.addEventListener('click', () => this.setMode(mode));
            this.modesEl.appendChild(button);
        }

        // swatches
        this.swatchesEl.innerHTML = '';
        const swatches = Array.isArray(c.swatches) ? c.swatches : [];
        this.swatchesEl.hidden = swatches.length === 0;
        for (const swatch of swatches) {
            const button = document.createElement('button');
            button.type = 'button';
            button.className = 'cp__swatch';
            const hsv = rgbFloatsToHsv(swatch);
            const hex = hsvToHex(hsv);
            button.style.background = hex;
            button.title = hex;
            button.addEventListener('click', () => {
                this.hsv = rgbFloatsToHsv(swatch);
                this._render();
                this._sendNow();
            });
            this.swatchesEl.appendChild(button);
        }

        this.element.dataset.mode = c.mode;
        this._builtFor = null;   // rebuild the pickers at the next layout
        this._render();
        this.resize();
    }

    getElement() {
        return this.element;
    }

    /* === CALLED FROM PYTHON ======================================================================================= */
    /** picker.value = [r, g, b] */
    setValue(value) {
        if (this._dragging) return;   // the user is moving a handle; their colour wins
        const hsv = rgbFloatsToHsv(value);
        if (hsvToHex(hsv) === hsvToHex(this.hsv)) return;
        this.hsv = hsv;
        this.configuration.value = value;
        this._render();
    }

    update(data) {
        this.setValue(data);
    }

    updateConfig(data) {
        this.configuration = {...this.configuration, ...data};
        if (data && data.value !== undefined) this.hsv = rgbFloatsToHsv(data.value);
        this.configureElement(this.element);
    }

    setMode(mode) {
        if (!MODE_LABELS[mode]) return;
        this.configuration.mode = mode;
        this.element.dataset.mode = mode;
        this._builtFor = null;
        this.resize();
        this._render();
    }

    /* === LAYOUT =================================================================================================== */
    resize() {
        if (!this.body) return;
        const w = Math.floor(this.body.clientWidth);
        const h = Math.floor(this.body.clientHeight);
        if (w <= 0 || h <= 0) return;
        const mode = this.configuration.mode;
        const key = `${mode}:${w}x${h}`;
        if (key === this._builtFor) return;
        const rebuild = !this._builtFor || !this._builtFor.startsWith(mode + ':');
        this._builtFor = key;

        if (mode === 'sliders') this._layoutSliders(w, h, rebuild);
        else this._layoutArea(mode, w, h, rebuild);
    }

    _borderColor() {
        const value = getComputedStyle(this.element).getPropertyValue('--t-line-strong').trim();
        return value || 'rgba(255, 255, 255, 0.25)';
    }

    /** Wheel + value slider, or box + hue slider, side by side or stacked, whichever gives the larger area. */
    _layoutArea(mode, w, h, rebuild) {
        const thickness = clamp(Math.round(Math.min(w, h) * 0.1), 12, 24);
        const margin = clamp(Math.round(thickness * 0.5), 6, 12);
        const handleRadius = clamp(Math.round(thickness * 0.36), 5, 8);

        // the area left for the wheel/box in both arrangements
        const sideBySide = {w: w - thickness - margin, h: h};
        const stacked = {w: w, h: h - thickness - margin};
        const score = a => mode === 'wheel' ? Math.min(a.w, a.h) : a.w * a.h;
        const horizontal = score(sideBySide) >= score(stacked);
        const area = horizontal ? sideBySide : stacked;

        let options, layout;
        if (mode === 'wheel') {
            const size = Math.max(40, Math.floor(Math.min(area.w, area.h)));
            options = {width: size};
            layout = [
                {component: iro.ui.Wheel, options: {}},
                {component: iro.ui.Slider, options: {sliderType: 'value', sliderSize: thickness}},
            ];
        } else {
            const bw = Math.max(40, Math.floor(area.w));
            const bh = Math.max(30, Math.floor(area.h));
            options = {width: bw};
            layout = [
                {component: iro.ui.Box, options: {boxHeight: bh}},
                // the slider runs along the box: its length is the box height side by side, the box width stacked
                {component: iro.ui.Slider, options: {sliderType: 'hue', sliderSize: thickness, width: horizontal ? bh : bw}},
            ];
        }
        options = {
            ...options, layout, handleRadius, margin,
            layoutDirection: horizontal ? 'horizontal' : 'vertical',
            borderWidth: 1, borderColor: this._borderColor(), padding: 2,
        };
        this.body.dataset.direction = horizontal ? 'horizontal' : 'vertical';

        if (rebuild || this.pickers.length !== 1) {
            this._clearPickers();
            const host = document.createElement('div');
            host.className = 'cp__area';
            this.body.appendChild(host);
            const picker = new iro.ColorPicker(host, {...options, display: 'flex', color: {...this.hsv}});
            this._wirePicker(picker);
            this.pickers = [{picker}];
        } else {
            this.pickers[0].picker.setOptions(options);
        }
    }

    /** One row per channel: label, iro slider, number field. */
    _layoutSliders(w, h, rebuild) {
        const gap = 3;
        const rowHeight = clamp(Math.floor((h - gap * (SLIDER_ROWS.length - 1)) / SLIDER_ROWS.length), 10, 26);
        const thickness = Math.max(8, rowHeight - 2);
        const labelWidth = 12, numberWidth = clamp(Math.round(w * 0.16), 32, 40), colGap = 6;
        const length = Math.max(40, w - labelWidth - numberWidth - 2 * colGap);
        const handleRadius = clamp(Math.round(thickness * 0.36), 3, 7);
        const options = {width: length, sliderSize: thickness, handleRadius, borderWidth: 1, borderColor: this._borderColor()};

        this.body.dataset.direction = 'vertical';
        this.body.style.setProperty('--cp-row-height', `${rowHeight}px`);
        this.body.style.setProperty('--cp-number-width', `${numberWidth}px`);

        if (rebuild || this.pickers.length !== SLIDER_ROWS.length) {
            this._clearPickers();
            const grid = document.createElement('div');
            grid.className = 'cp__sliders';
            this.body.appendChild(grid);
            for (const row of SLIDER_ROWS) {
                const label = document.createElement('span');
                label.className = 'cp__label';
                label.textContent = row.label;
                const host = document.createElement('div');
                host.className = 'cp__slider';
                const number = document.createElement('input');
                number.className = 'cp__number';
                number.type = 'text';
                number.inputMode = 'numeric';
                number.setAttribute('aria-label', row.label);
                number.addEventListener('change', () => this._onNumberInput(row, number));
                number.addEventListener('keydown', e => {
                    if (e.key === 'Enter') number.blur();
                });
                grid.append(label, host, number);

                const picker = new iro.ColorPicker(host, {
                    ...options, color: {...this.hsv},
                    layout: [{component: iro.ui.Slider, options: {sliderType: row.sliderType}}],
                });
                this._wirePicker(picker);
                this.pickers.push({picker, row, number});
            }
            this._render();
        } else {
            for (const {picker} of this.pickers) picker.setOptions(options);
        }
    }

    _clearPickers() {
        // the pickers only listen on their own elements, so removing the elements is enough
        this.pickers = [];
        this.body.innerHTML = '';
    }

    _wirePicker(picker) {
        const onStart = () => {
            this._dragging = true;
        };
        const onChange = (color) => {
            this.hsv = {...color.hsv};
            this._render(picker);
            this._sendThrottled();
        };
        const onEnd = (color) => {
            this._dragging = false;
            this.hsv = {...color.hsv};
            this._render(picker);
            this._sendNow();
        };
        picker.on('input:start', onStart);
        picker.on('input:change', onChange);
        picker.on('input:end', onEnd);
    }

    /* === STATE → DOM ============================================================================================== */
    /** Show this.hsv everywhere, except in the picker the change came from. */
    _render(source = null) {
        const hex = hsvToHex(this.hsv);
        const rgb = iro.Color.hsvToRgb(this.hsv);
        this.configuration.value = hsvToRgbFloats(this.hsv);
        this.element.style.setProperty('--cp-color', hex);
        if (this.preview) this.preview.title = hex;
        if (this.hexInput && document.activeElement !== this.hexInput) this.hexInput.value = hex;

        for (const entry of this.pickers) {
            if (entry.picker !== source) entry.picker.color.hsv = {...this.hsv};
            if (entry.number && document.activeElement !== entry.number) {
                const k = entry.row.key;
                const v = (k in rgb) ? rgb[k] : this.hsv[k];
                entry.number.value = String(Math.round(v));
            }
        }
        for (const button of this.modesEl.children) {
            const active = button.dataset.mode === this.configuration.mode;
            button.classList.toggle('is-active', active);
            button.setAttribute('aria-selected', String(active));
        }
    }

    /* === INPUT FIELDS ============================================================================================= */
    _onHexInput() {
        const rgb = parseHex(this.hexInput.value);
        if (!rgb) {
            this.hexInput.value = hsvToHex(this.hsv);
            this.accept(false);
            return;
        }
        this.hsv = rgbFloatsToHsv(rgb);
        this._render();
        this._sendNow();
    }

    _onNumberInput(row, input) {
        const n = Number(String(input.value).replace(',', '.'));
        if (!Number.isFinite(n)) {
            this._render();
            return;
        }
        const value = clamp(n, 0, row.max);
        if (row.key in {r: 1, g: 1, b: 1}) {
            const rgb = iro.Color.hsvToRgb(this.hsv);
            rgb[row.key] = value;
            this.hsv = iro.Color.rgbToHsv(rgb);
        } else {
            this.hsv = {...this.hsv, [row.key]: value};
        }
        input.blur();
        this._render();
        this._sendNow();
    }

    /* === SENDING ================================================================================================== */
    _send() {
        this._lastSent = Date.now();
        this.callbacks.get('event').call({
            id: this.id,
            event: 'color_change',
            data: {value: hsvToRgbFloats(this.hsv)},
        });
    }

    _sendNow() {
        if (this._trailingTimer) {
            clearTimeout(this._trailingTimer);
            this._trailingTimer = null;
        }
        this._send();
    }

    /** At most max_updates_per_second while dragging; the last colour is always sent (trailing call). */
    _sendThrottled() {
        const interval = 1000 / (Number(this.configuration.max_updates_per_second) || 10);
        const since = Date.now() - this._lastSent;
        if (since >= interval) {
            this._sendNow();
        } else if (!this._trailingTimer) {
            this._trailingTimer = setTimeout(() => {
                this._trailingTimer = null;
                this._send();
            }, interval - since);
        }
    }

    destroy() {
        if (this._trailingTimer) clearTimeout(this._trailingTimer);
        this.pickers = [];
        super.destroy();
    }
}
