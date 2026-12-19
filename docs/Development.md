# Working on the framework

## Layout of the repository

```
bilbolab_gui/              the package, and at the same time the front-end project
  gui.py, app.py           the desktop GUI and the phone app (Python)
  gui.js, app.js           the same two on the browser side
  gui.html, app.html       their pages
  design.py, designer.py   layout files, the generated program, and the Python side of the layout editor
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
python tests/test_exit.py      # the shutdown callbacks, with real signals; add the path of another exit.py
                               # (e.g. BilboLab's core/utils/exit.py) to check that the two cooperate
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

## The layout editor

`design.py` reads a layout file and builds the GUI (`populate`, `place`), connects functions by name and
generates the program. `designer.py` is the editor: the layout stays a structure of dicts and lists; the browser
(`lib/designer/designer.js`, loaded only when Python calls the GUI's `design` function) sends each change as an
action, `Editor` applies it and rebuilds the widgets whose entry changed, then sends the layout back. The palette
is `GROUPS` in `designer.py`, with `NEW` (the options a new widget starts with) and `SIZES`.

The pictures in the palette are `lib/designer/thumbs/<Type>.png`, one frame of each animation of the widget
reference: `ffmpeg -ss 2.5 -i docs/images/widgets/<Type>.gif -frames:v 1 -vf "scale='min(240,iw)':-1" <Type>.png`.
A type without a picture shows its initials.

`bilbolab_gui/widget_descriptions.json` is the copy of the option texts that ships for the editor's tooltips;
`tools/widget_docs.py` writes it. `python tests/test_design.py` covers everything but the browser.

## Widgets from outside the package

Projects add widgets and 3D objects without changing the package (see [Your own widgets](Your-Own-Widgets.md)).
How it works:

- `vite.config.js` reads `BILBOLAB_GUI_EXTENSIONS`, a JSON list of entry files. The pages (`gui.js`, `app.js`,
  `babylon-popup.js`) import `virtual:bilbolab-gui-extensions`, which the config turns into an import of each
  of them; without extensions it is empty, so the shipped `dist` contains none.
- `'bilbolab-gui'` is an alias for `lib/api.js`, the public JavaScript API. Keep its names stable.
- Bare imports in files outside the package folder are resolved as if made from inside it, so extensions get
  the same copies of the libraries.
- `bilbolab_gui/frontend.py` builds (`python -m bilbolab_gui.frontend build`) and prepares the project for the
  development server; `utils/js/frontend.py` serves a built folder (`GUI(frontend=...)`) or runs Vite with the
  extensions (`GUI(frontend_extensions=...)`).
- The logo reaches the page as a data URI in `runtime-config.js` (built) or `VITE_LOGO` (Vite);
  `lib/branding.js` reads it.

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
