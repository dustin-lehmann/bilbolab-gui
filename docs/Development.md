# Working on the framework

## Layout of the repository

```
bilbolab_gui/              the package, and at the same time the front-end project
  gui.py, app.py           the desktop GUI and the phone app (Python)
  gui.js, app.js           the same two on the browser side
  gui.html, app.html       their pages
  lib/                     widgets, layout, plots, map, terminal, styles: Python and JavaScript side by side
  babylon/                 the 3D scene
  cli/                     the command line library
  utils/                   helpers: callbacks, events, logging, websockets
  dist/                    the built front end that is shipped
  widgets.py, layout.py, plots.py, map.py, scene3d.py     the public modules
examples/
docs/
```

Each widget has a Python class (`lib/objects/python/`) and a JavaScript class (`lib/objects/js/`), connected
by a type name in `lib/objects/mapping.js`.

## The front end

People who use the package get the built front end in `bilbolab_gui/dist`, served by a small web server in
the Python process. To work on the JavaScript and CSS you want the development server with hot reload:

```bash
cd bilbolab_gui
npm install          # once; needs Node 18 or newer
```

As soon as `node_modules` exists, the package starts the Vite development server instead of serving `dist`.
`BILBOLAB_GUI_FRONTEND=built` or `=dev` forces one of the two.

After changing the front end, build it again and commit `dist`:

```bash
cd bilbolab_gui
npm run build
```

## Tests

```bash
python tests/test_smoke.py     # builds everything the documentation shows, without a browser
python tests/test_browser.py   # drives widgets in a headless Chrome and checks what arrives in Python
```

The browser test uses the built front end, so run `npm run build` first after changing JavaScript.

## Widget reference

The pages in `docs/widgets/` are generated; edit `tools/widget_descriptions.json` (what options and callbacks
mean) or `tools/widget_examples.py`, then:

```bash
python tools/widget_docs.py                  # writes docs/widgets/ and docs/Widget-Reference.md
python tools/record_widgets.py [Widget ...]  # records the animations (headless Chrome, ffmpeg)
python tools/publish_wiki.py <wiki clone>    # copies docs/ into a clone of the wiki
```

## Adding a widget

1. A Python class in `lib/objects/python/`, derived from `Widget`, with a config dataclass and a `type`.
2. A JavaScript class in `lib/objects/js/`, derived from `Widget` in `lib/objects/objects.js`.
3. Register the type in `lib/objects/mapping.js`.
4. Export the Python class in `bilbolab_gui/widgets.py`.

`lib/objects/python/timeline.py` with `lib/objects/js/extras.js` is a small complete example.

## Styles

The base stylesheets (`lib/styles/styles.css`, `widget-styles.css` and others) define the classic look.
The dark and light looks are layered on top in `theme-modern.css` and `theme-light.css` and only apply when
`<html data-theme="modern">` is set. A change to the dark or light look goes into the theme files, not the base stylesheets.
