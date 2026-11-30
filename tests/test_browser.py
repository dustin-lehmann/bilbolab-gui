"""
Browser test: builds widgets on a page, drives a headless Chrome over them like a person would, and checks what
arrives in Python. Needs Chrome; uses the built front end (bilbolab_gui/dist).

    python tests/test_browser.py
"""
import dataclasses
import os
import sys
import time

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
os.environ.setdefault('BILBOLAB_GUI_FRONTEND', 'built')

from cdp import Browser  # noqa: E402
from bilbolab_gui import GUI, Category, Page, getHostIP  # noqa: E402
from bilbolab_gui import widgets as W  # noqa: E402
from bilbolab_gui.layout import Tabs, Collapsible  # noqa: E402
from bilbolab_gui.plots import LinePlotWidget  # noqa: E402

seen = {}


def log(name):
    def f(*args, **kwargs):
        seen.setdefault(name, []).append((args, kwargs))
    return f


# === THE PAGE =========================================================================================================
host = getHostIP() or 'localhost'
gui = GUI(id='t', host=host, run_js=True)
cat = Category(id='c', name='Test')
gui.addCategory(cat)
page = Page(id='p', name='P')
cat.addPage(page)

classic = W.ClassicSliderWidget(widget_id='classic', title='C', value=20, continuousUpdates=False)
classic.callbacks.value_changed.register(log('classic'))
slider = W.SliderWidget(widget_id='slider', title='S', min_value=0, max_value=100, value=50)
slider.callbacks.click.register(log('slider_click'))
joy = W.JoystickWidget('joy', title='J')
joy.callbacks.position_changed.register(log('joy'))
joy.callbacks.long_click.register(log('joy_long'))
button = W.Button(widget_id='button', text='B')
button.callbacks.rightClick.register(log('right'))
msb = W.MultiStateButton(id='msb', states=['A', 'B'], title='M')
msb.callbacks.doubleClick.register(log('msb_double'))
msb.callbacks.indicatorClick.register(log('msb_dot'))
confirm = W.ConfirmButton(widget_id='confirm', text='Go', confirm_text='Sure?')
confirm.callbacks.click.register(log('confirm'))
dial = W.RotaryDialWidget(widget_id='dial', title='D', min_value=0, max_value=100, value=50)
dial.callbacks.value_changed.register(log('dial'))
select = W.MultiSelectWidget(widget_id='select', options={1: {'label': 'One'}, 2: {'label': 'Two'}})
select.callbacks.selection_changed.register(log('select'))
text = W.TextWidget(widget_id='text', text='hello')
text.callbacks.first_built.register(log('first_built'))

table = W.Table(widget_id='table')
table.add_column(W.TextColumn(id='name', title='Name', width=0.4))
table.add_column(W.CheckboxColumn(id='on', title='On', width=0.3))
row = table.make_row(name='r1', on=False)

tabs = Tabs('tabs')
tab_children = [W.TextWidget(widget_id=f'tab{i}', text=f'Tab {i}') for i in range(2)]
for i, child in enumerate(tab_children):
    tabs.add(child, title=f'T{i}')
tabs.callbacks.changed.register(log('tabs'))

plot = LinePlotWidget(widget_id='plot', plot_config={'title': 'Before', 'legend_position': 'top'})

layout = [(classic, 1, 1, 10, 2), (slider, 3, 1, 10, 2), (joy, 1, 12, 6, 6), (button, 5, 1, 5, 2),
          (msb, 7, 1, 5, 3), (confirm, 5, 6, 5, 2), (dial, 7, 6, 5, 5), (select, 12, 1, 10, 2), (text, 10, 1, 5, 2),
          (table, 1, 19, 12, 4), (tabs, 5, 19, 12, 4), (plot, 9, 19, 12, 6)]
for widget, r, c, w, h in layout:
    page.add(widget, row=r, column=c, width=w, height=h)
gui.start()

# === THE BROWSER ======================================================================================================
b = Browser(width=1600, height=1000, port=9361)
failures = []


def check(name, ok, detail=''):
    print(f"{'ok  ' if ok else 'FAIL'} {name} {detail}")
    if not ok:
        failures.append(name)


def rect(widget_id):
    r = b.js(f"""(() => {{ const e = [...document.querySelectorAll('[id]')].find(e => e.id.endsWith('/{widget_id}')
        && e.getBoundingClientRect().width > 0); if (!e) return null;
        const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }})()""")
    assert r, f'{widget_id} not found on the page'
    return r


def at(widget_id, fx, fy):
    x, y, w, h = rect(widget_id)
    return x + fx * w, y + fy * h


def wait_for(name, n=1, timeout=3.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if len(seen.get(name, [])) >= n:
            return True
        time.sleep(0.05)
    return False


try:
    b.goto(f'http://{host}:8400/gui', wait=6)
    b.js("""(() => { window.__errors = []; const e = console.error.bind(console);
        console.error = (...a) => { window.__errors.push(a.map(String).join(' ')); e(...a); };
        window.addEventListener('error', ev => window.__errors.push(ev.message)); return 1; })()""")
    b.js("""(() => { const x = [...document.querySelectorAll('button')].find(e => /use this instance/i.test(e.textContent));
        if (x) x.click(); return 1; })()""")
    time.sleep(1)

    # ClassicSlider: still draggable after a config change
    classic.updateConfig(title='Changed')
    time.sleep(0.5)
    x, y, w, h = b.js("""(() => { const t = [...document.querySelectorAll('.csSliderContainer')].find(e => e.offsetParent)
        .getBoundingClientRect(); return [t.x, t.y, t.width, t.height]; })()""")
    b.drag(x + 0.2 * w, y + h / 2, x + 0.8 * w, y + h / 2)
    check('classic slider drags after updateConfig', wait_for('classic'), str(classic.value))

    # Slider: a tap is a click
    b.click(*at('slider', 0.3, 0.5))
    check('slider tap fires click', wait_for('slider_click'))

    # Joystick: still draggable after a config change, release position reaches Python, long press
    joy.updateConfig(title='Changed')
    time.sleep(0.5)
    cx, cy = at('joy', 0.5, 0.5)
    b.drag(cx, cy, cx + 40, cy - 40, hold=0.1)
    check('joystick drags after updateConfig', wait_for('joy'),
          str([a for a, _ in seen.get('joy', [])][:2]))
    b.mouse('mousePressed', cx, cy)
    time.sleep(0.8)
    b.mouse('mouseReleased', cx, cy)
    check('joystick long click', wait_for('joy_long'))

    # Button right click
    bx, by = at('button', 0.5, 0.5)
    b.click(bx, by, button='right')
    b.click(1590, 990)   # closes the context menu again
    check('button right click', wait_for('right'))

    # MultiStateButton: double click, dots rebuilt after the states change, one indicatorClick per click
    msb.updateConfig(states=['A', 'B', 'C'])
    time.sleep(0.5)
    dots = b.js("[...document.querySelectorAll('.msbIndicator')].filter(e => e.offsetParent).length")
    check('multi-state dots follow the states', dots == 3, f'{dots} dots')
    mx, my = at('msb', 0.5, 0.4)
    b.mouse('mousePressed', mx, my)
    b.mouse('mouseReleased', mx, my)
    b.mouse('mousePressed', mx, my, clicks=2)
    b.mouse('mouseReleased', mx, my, clicks=2)
    check('multi-state double click', wait_for('msb_double'))
    d = b.js("""(() => { const r = [...document.querySelectorAll('.msbIndicator')].filter(e => e.offsetParent)[1]
        .getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })()""")
    msb.updateConfig(title='again')
    time.sleep(0.4)
    b.click(*d)
    time.sleep(0.4)
    check('multi-state dot click sent once', len(seen.get('msb_dot', [])) == 1, f"{len(seen.get('msb_dot', []))}x")

    # ConfirmButton: a fast pair arms, a later click confirms
    cx, cy = at('confirm', 0.5, 0.5)
    b.mouse('mousePressed', cx, cy)
    b.mouse('mouseReleased', cx, cy)
    b.mouse('mousePressed', cx, cy, clicks=2)
    b.mouse('mouseReleased', cx, cy, clicks=2)
    time.sleep(0.4)
    armed = b.js("!!document.querySelector('.confirmButton.is-armed')")
    check('confirm button: a double click arms but does not confirm', armed and not seen.get('confirm'),
          f"armed={armed} confirmed={len(seen.get('confirm', []))}x")
    time.sleep(0.4)
    b.click(cx, cy)
    check('confirm button: the next click confirms', wait_for('confirm'))

    # RotaryDial: vertical drag, after a config change
    dial.updateConfig(dialColor=[0.9, 0.3, 0.3])
    time.sleep(0.5)
    dx, dy = at('dial', 0.5, 0.5)
    b.drag(dx, dy, dx, dy - 60)
    check('dial turns with an upward drag after updateConfig', wait_for('dial') and dial.value > 50, str(dial.value))

    # MultiSelect with int keys
    select.value = 2
    time.sleep(0.4)
    shown = b.js("""(() => { const e = [...document.querySelectorAll('[id]')].find(e => e.id.endsWith('/select'));
        return e ? e.textContent : ''; })()""")
    check('multi-select shows an int value', 'Two' in shown, repr(shown.strip()[:40]))

    # TextWidget: a title added later shows
    text.updateConfig(title='Now with title')
    time.sleep(0.4)
    check('text widget shows a title added later', 'now with title' in b.js("document.body.innerText").lower())

    # Table: a checkbox cell sends its edit
    if True:
        row['on'].callbacks.update_request.register(log('cell'))
        boxes = b.js("""(() => { const l = [...document.querySelectorAll('.table-cell-checkbox label, .table-cell-checkbox input')]
            .find(e => e.offsetParent); if (!l) return null; const r = l.getBoundingClientRect();
            return [r.x + r.width / 2, r.y + r.height / 2]; })()""")
        if boxes:
            b.click(*boxes)
            check('table checkbox cell sends its edit', wait_for('cell'))
        else:
            check('table checkbox cell found', False)

    # Tabs: switching fires changed
    t1 = b.js("""(() => { const t = [...document.querySelectorAll('*')].filter(e => e.children.length === 0
        && e.textContent.trim() === 'T1' && e.getBoundingClientRect().width > 0).pop();
        const r = t.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })()""")
    b.click(*t1)
    check('tabs fire changed', wait_for('tabs'))

    # LinePlot: plot_config is used, set_title applies live
    plot.plot.add_y_axis('y', min=0, max=1)
    plot.plot.set_title('After')
    time.sleep(1.0)
    title = b.js("""(() => { const p = [...document.querySelectorAll('canvas')].map(c => c.__lineplot).find(p => p);
        const o = p?.chart?.options?.plugins; return o ? [o.title.text, o.legend.position] : null; })()""")
    check('line plot: plot_config and live title', title == ['After', 'top'], str(title))

    check('first_built fires in Python', wait_for('first_built'))

    # Alt+G shows the grid cells
    b.js("document.activeElement && document.activeElement.blur(); 1")
    b.send('Input.dispatchKeyEvent', type='rawKeyDown', modifiers=1, code='KeyG', key='g', windowsVirtualKeyCode=71)
    b.send('Input.dispatchKeyEvent', type='keyUp', modifiers=1, code='KeyG', key='g', windowsVirtualKeyCode=71)
    time.sleep(0.3)
    check('Alt+G shows the grid', b.js("document.body.classList.contains('show-grid')"))

    errors = b.js("window.__errors")
    check('no errors in the browser console', not errors, str(errors)[:300])
finally:
    b.close()
    gui.close() if hasattr(gui, 'close') else None

print('\nbrowser test', 'passed' if not failures else f'FAILED: {failures}')
os._exit(1 if failures else 0)
