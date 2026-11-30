// The JavaScript half of the gauge widget. The Python half is gauge.py.
import {Widget, registerWidget, getColor} from 'bilbolab-gui';

const ARC = 'M 12 68 A 48 48 0 0 1 108 68';     // a half circle, left to right

class Gauge extends Widget {
    constructor(id, config = {}) {
        super(id, config);
        // defaults for anything Python did not send
        this.configuration = {title: '', min_value: 0, max_value: 100, value: 0, unit: '',
                              color: [0.3, 0.65, 0.95], ...this.configuration};
        this.element = this.initializeElement();
        this.configureElement(this.element);
        this.assignListeners(this.element);
    }

    initializeElement() {
        const element = document.createElement('div');
        element.id = this.id;
        element.classList.add('widget', 'highlightable', 'example-gauge');
        element.innerHTML = `
            <svg viewBox="0 0 120 84" preserveAspectRatio="xMidYMid meet">
                <path class="track" d="${ARC}"/>
                <path class="bar" d="${ARC}" pathLength="100"/>
                <text class="value" x="60" y="60"></text>
                <text class="title" x="60" y="80"></text>
            </svg>`;
        return element;
    }

    getElement() {
        return this.element;
    }

    // apply the configuration: called when built and after every updateConfig from Python
    configureElement(element) {
        super.configureElement(element);
        this.element.querySelector('.bar').style.stroke = getColor(this.configuration.color);
        this.element.querySelector('.title').textContent = this.configuration.title;
        this.draw();
    }

    assignListeners(element) {
        super.assignListeners(element);
        // tell Python: arrives in handleEvent() of the Python class
        element.addEventListener('click', () => this.callbacks.get('event').call({
            id: this.id, event: 'gauge_click', data: {value: this.configuration.value},
        }));
    }

    // a value from Python (gauge.value = 42 calls sendUpdate({'value': 42}))
    update(data) {
        if (data && data.value !== undefined) {
            this.configuration.value = data.value;
            this.draw();
        }
    }

    // gauge.updateConfig(title=..., color=...) in Python
    updateConfig(config) {
        this.configuration = {...this.configuration, ...config};
        this.configureElement(this.element);
    }

    draw() {
        const {value, min_value, max_value, unit} = this.configuration;
        const share = Math.max(0, Math.min(1, (value - min_value) / ((max_value - min_value) || 1)));
        this.element.querySelector('.bar').style.strokeDasharray = `${share * 100} 100`;
        this.element.querySelector('.value').textContent = `${Number(value).toFixed(0)}${unit ? ' ' + unit : ''}`;
    }
}

// the look; it could as well be a .css file imported here
const style = document.createElement('style');
style.textContent = `
    .example-gauge { display: flex; align-items: center; justify-content: center; cursor: pointer; }
    .example-gauge svg { width: 100%; height: 100%; }
    .example-gauge path { fill: none; stroke-width: 9; stroke-linecap: round; }
    .example-gauge .track { stroke: rgba(255, 255, 255, 0.1); }
    .example-gauge .bar { transition: stroke-dasharray 0.25s ease; }
    .example-gauge text { fill: currentColor; text-anchor: middle; font-family: inherit; }
    .example-gauge .value { font-size: 17px; font-weight: 600; }
    .example-gauge .title { font-size: 8px; opacity: 0.7; letter-spacing: 0.08em; text-transform: uppercase; }
`;
document.head.appendChild(style);

registerWidget('example_gauge', Gauge);     // the same name as `type` of the Python class
