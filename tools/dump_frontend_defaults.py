"""
Read the defaults every widget has in the browser (its JavaScript class) and write them to
tools/frontend_defaults.json. Needs a GUI running on this computer (any example) and Chrome.

    python tools/dump_frontend_defaults.py http://<host>:8400/gui
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from cdp import Browser

url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8400/gui'
browser = Browser()
try:
    browser.goto(url)
    result = browser.js('''(() => {
        const mapping = window.__BILBOLAB_GUI_WIDGETS__ || {};
        const plain = (value, depth = 0) => {
            if (value === null || ['string', 'number', 'boolean'].includes(typeof value)) return value;
            if (typeof value === 'function') return '<function>';
            if (depth > 3) return '<...>';
            if (Array.isArray(value)) return value.map(v => plain(v, depth + 1));
            if (typeof value === 'object') {
                const out = {};
                for (const [k, v] of Object.entries(value)) out[k] = plain(v, depth + 1);
                return out;
            }
            return String(value);
        };
        const out = {};
        for (const [type, cls] of Object.entries(mapping)) {
            try {
                const widget = new cls('doc_probe', {id: 'doc_probe', config: {}, data: {}});
                out[type] = {ok: true, config: plain(widget.configuration || widget.config || {})};
            } catch (e) {
                out[type] = {ok: false, error: String(e).slice(0, 200)};
            }
        }
        return out;
    })()''')
finally:
    browser.close()
path = os.path.join(os.path.dirname(__file__), 'frontend_defaults.json')
if not result:
    sys.exit(f'No widget classes found at {url}. Is a GUI running there? Nothing written.')
json.dump(result, open(path, 'w'), indent=1, sort_keys=True)
print(f'{sum(v["ok"] for v in result.values())} of {len(result)} widget classes read; written to {path}')
for k, v in result.items():
    if not v['ok']:
        print('  failed:', k, v['error'])
