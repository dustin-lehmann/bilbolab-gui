# Button

![Button](../images/widgets/Button.gif)

A clickable tile with a text label, optional icons and an optional background image. It tells Python about single, double and long clicks.

Category: [Buttons](../Widget-Reference.md#buttons)  
Import: `from bilbolab_gui.widgets import Button`

## Example

```python
from bilbolab_gui.widgets import Button

start = Button(widget_id='start', text='Start', color=[0.15, 0.45, 0.2])
page.add(start, row=1, column=1, width=6, height=2)
start.callbacks.click.register(lambda *args, **kwargs: robot.start())
start.updateConfig(text='Running', color=[0.2, 0.35, 0.55])
```

## Arguments

| Argument | Meaning |
|---|---|
| `widget_id` | Widget id; a UUID is generated if None. Also used as the label when text is None. |
| `text` | Label text; sets config 'text'. Defaults to widget_id. |
| `callback` | Optional function registered on callbacks.click with discard_inputs=True, so it is called with no arguments. |
| `**kwargs` | Any option from ButtonConfig (see options). |

## Options

Passed as keyword arguments, changed later with `widget.updateConfig(option=value)`. Options every widget has are on [Common options](Common-Options.md).

| Option | Default | Meaning |
|---|---|---|
| `color` | `[0.2, 0.2, 0.2]` | Background color of the button. CSS color string or RGB(A) list 0-1 (Python default [0.2, 0.2, 0.2]). |
| `font_size` | `10` | Label font size in pt. Only applied when text_position is 'center'; 'top' and 'bottom' use a fixed 9pt from the CSS. |
| `icon` | `''` (browser) | Main icon shown centered behind the label. Inserted as raw HTML (an emoji, a symbol or an <svg>/<img> string); its font size is auto-fitted to the button. |
| `image` | — | Background image URL or data/base64 URI drawn behind the label. It only shrinks to fit and is never upscaled. null means no image. |
| `image_height` | `'100%'` (browser) | Maximum height of the background image relative to the button, as a CSS length (default '100%'). |
| `image_opacity` | `1` (browser) | Opacity of the background image, 0-1 (default 1). |
| `image_width` | `'100%'` (browser) | Maximum width of the background image relative to the button, as a CSS length (default '100%'). |
| `text` | `''` | Label text. It is HTML-escaped, so it shows as plain text. |
| `text_color` | `[1, 1, 1, 0.8]` | Label color. CSS color string or RGB(A) list 0-1 (Python default [1, 1, 1, 0.8]). |
| `text_position` | `'center'` (browser) | Vertical position of the label: 'center' \| 'top' \| 'bottom' (default 'center'). |
| `top_icon` | `''` (browser) | Small icon in a top corner of the button. Raw HTML string, shown at 80 % opacity. |
| `top_icon_alignment` | `'right'` (browser) | Corner of the top icon: 'left' \| 'right' (default 'right'). |
| `top_icon_size` | `10` (browser) | Size of the top icon in pt (default 10). |
| `visible` | `True` (browser) | false hides the button (display: none). Default true. |

<details><summary>Accepted, but without an effect in the current code</summary>

| Option | Default | Note |
|---|---|---|
| `adjust_icon_size` | `True` (browser) | No effect found in the code. The icon is always auto-fitted to the button on resize, whatever this is set to. |
| `icon_size` | `40` (browser) | No effect found in the code. It is written to the CSS variable --icon-size, but the CSS rules that would use it are commented out. |

</details>

## Callbacks and events

Register a function with `widget.callbacks.<name>.register(f)`, or wait for the same thing with `widget.events.<name>.wait()` (see [Callbacks, events and bindings](../Callbacks-and-Bindings.md)).

| Name | When | Arguments |
|---|---|---|
| `click` | On a single left click or a single tap. The browser waits 200 ms (clicks) or 300 ms (taps) to rule out a double click, and a click that ends a long press is ignored. | Keyword arguments button=<Button>, sender=<client>. A function given as the constructor's callback= gets no arguments. |
| `doubleClick` | On a mouse double click or a double tap within 300 ms. No click is fired in that case. | button=<Button>, sender=<client> (keywords). |
| `first_built` | — | — |
| `longClick` | When the left mouse button or a touch is held for 800 ms. | button=<Button>, sender=<client> (keywords). |
| `rightClick` | Never in practice. The JS handleRightClick() that would send this event is never called, because a right click opens the context menu and tooltip instead. | button=<Button>, sender=<client> (keywords). |

## Methods and properties

| | |
|---|---|
| `text (attribute)` | The label given at construction. Changing it does not update the GUI; use updateConfig(text=...) for that. |

## Good to know

- updateConfig() only changes options that are already in the config. Frontend-only options left at None (icon, image, visible, ...) are not in the config, so updateConfig(icon=...) is silently ignored unless the option was passed to the constructor.
- Right-click handlers on callbacks.rightClick never fire. Use context-menu items instead.
- Touch input calls preventDefault on touchstart and touchend, so the browser does not fire a click or scroll from a gesture that starts on the button.

---
Source: `bilbolab_gui/lib/objects/python/buttons.py`. This page is generated by `tools/widget_docs.py`; edit the descriptions in `tools/widget_descriptions.json`.
