# Looks

There are three looks, for the desktop page and the app alike:

| Look | Address | |
|---|---|---|
| dark | `?theme=modern` | the default |
| light | `?theme=light` | the same design on a light ground |
| original | `?theme=legacy` | the first look of the framework, written by hand in CSS and JavaScript |

The choice is remembered in the browser. The app also offers it in its settings sheet.

The dark and light looks are one stylesheet (`lib/styles/theme-modern.css`, with `theme-light.css` changing
its colours) layered over the original stylesheets, which are unchanged. Screenshots of the original look
are in [`legacy-look/`](legacy-look/README.md).

## Colours of your widgets

Colours are RGB or RGBA lists with values from 0 to 1: `color=[0.2, 0.35, 0.55]`. In the dark and light looks
a widget's colour is used as a tint over a neutral tile, so a page of many coloured buttons stays calm; in
the original look it is the fill.
