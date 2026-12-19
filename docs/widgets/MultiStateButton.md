# MultiStateButton

![MultiStateButton](../images/widgets/MultiStateButton.gif)

A button that shows one of a fixed list of named states, with a row of indicator dots (one per state). Python owns the current state, and a click only reports the press.

Category: [Buttons](../Widget-Reference.md#buttons)  
Import: `from bilbolab_gui.widgets import MultiStateButton`

## Example

```python
from bilbolab_gui.widgets import MultiStateButton

mode = MultiStateButton(id='mode', states=['OFF', 'ON', 'AUTO'], title='Mode',
                        color=[[0.3, 0.3, 0.33], [0.15, 0.45, 0.2], [0.2, 0.35, 0.55]])
page.add(mode, row=1, column=1, width=6, height=3)

def next_state(button, *args, **kwargs):        # a click does not change the state by itself
    states = button.states
    button.updateConfig(state=states[(states.index(button.state) + 1) % len(states)])

mode.callbacks.click.register(next_state)
```

## Arguments

| Argument | Meaning |
|---|---|
| `id` | Widget id. |
| `states` | List of unique strings, the state names. Raises ValueError if they are not strings or not unique. |
| `current_state` | Initial state as an index (int) or a state name (str). Default 0. |
| `config` | Ignored. Use keyword arguments instead. |
| `**kwargs` | Options from MultiStateButtonConfig. If color is a list of lists, it must have one entry per state, or a ValueError is raised. |

## Options

Passed as keyword arguments, changed later with `widget.updateConfig(option=value)`. Options every widget has are on [Common options](Common-Options.md).

| Option | Default | Meaning |
|---|---|---|
| `color` | `[0.2, 0.2, 0.2]` | Background color. Either a single color (CSS string or RGB(A) list 0-1) or a list with one color per state, picked by state_index modulo the list length. |
| `font_size` | `14` (browser) | Upper limit in px for the auto-fitted font of the state label (default 14). The label shrinks to fit, down to 3 px. |
| `state` | `''` (browser) | Set internally. The current state name is sent from Python's state property, and the JS also derives it from states[state_index]. |
| `state_index` | `0` (browser) | Set internally from the Python state/state_index properties. Index of the current state; the JS clamps it to the valid range. |
| `states` | `[]` (browser) | Set internally from the constructor's states list. The indicator dots are built from it once, when the element is created. |
| `text_color` | `'#fff'` (browser) | Text color of the title and state label. CSS string or RGB(A) list 0-1 (JS default '#fff'). |
| `title` | `''` (browser) | Small title text above the state label. Set once when the element is created; later changes are not shown. |
| `visible` | `True` (browser) | false hides the button. Setting it back to true later does not show it again (there is no else branch). |

<details><summary>Accepted, but without an effect in the current code</summary>

| Option | Default | Note |
|---|---|---|
| `text` | `''` (browser) | Shown instead of the current state name when set, e.g. a passing state that has no dot ('Connecting'). The dots still mark `state_index`. Empty: the state name. |
| `title_font_size` | `14` (browser) | No effect found in the code. The title font is auto-fitted up to 100 px instead. |

</details>

## Callbacks and events

Register a function with `widget.callbacks.<name>.register(f)`, or wait for the same thing with `widget.events.<name>.wait()` (see [Callbacks, events and bindings](../Callbacks-and-Bindings.md)).

| Name | When | Arguments |
|---|---|---|
| `click` | On a left click on the button (not on an indicator dot). The state does not change automatically. | button=<MultiStateButton>, state=<current state name>, index=<current state index> (keywords). |
| `doubleClick` | On a double click. | button=<MultiStateButton>, state=<current state name>, index=<current state index> (keywords). |
| `first_built` | Once, when a browser shows the widget for the first time (it is built while visible). | No arguments. |
| `indicatorClick` | When an indicator dot is clicked. The state does not change automatically. | button=<MultiStateButton>, state=<clicked state name>, index=<clicked dot's index> (keywords). |
| `longClick` | When the button is held for 0.8 s; the release that follows is not a click. | button=<MultiStateButton>, state=<current state name>, index=<current state index> (keywords). |
| `rightClick` | On a right click (the context menu opens as well). | button=<MultiStateButton>, state=<current state name>, index=<current state index> (keywords). |
| `state` | When the state or state_index property is set to a different value. | button=<MultiStateButton>, state=<new state name>, index=<new state index> (keywords). |

## Methods and properties

| | |
|---|---|
| `state (property, settable)` | Current state name. Setting it to an unknown name raises ValueError; a change fires callbacks.state and updates the GUI. |
| `state_index (property, settable)` | Current state index. Setting it wraps the value modulo len(states); a change fires callbacks.state and updates the GUI. |
| `states (attribute)` | The list of state names. |
| `getStateByIndex(index)` | Returns the state name at index modulo len(states). |
| `increaseIndex()` | Moves to the next state, wrapping around (the same as state_index += 1). |

## Good to know

- Clicks do not cycle the state. To get a toggle, register e.g. callbacks.click.register(lambda button, **_: button.increaseIndex()).
- fontSize and textColor are accepted as other spellings of font_size and text_color.

---
Source: `bilbolab_gui/lib/objects/python/buttons.py`. This page is generated by `tools/widget_docs.py`; edit the descriptions in `tools/widget_descriptions.json`.
