# Callbacks and bindings

## Callbacks

What a person does in the browser reaches Python as a callback:

```python
def on_speed(value, *args, **kwargs):
    robot.set_speed(float(value))

slider.callbacks.value_changed.register(on_speed)
```

Write callbacks with `*args, **kwargs` at the end: widgets pass further information (the widget itself, the
client that sent it) that you can ignore. Callbacks run in a thread of the GUI, not in your main loop, so
keep them short or hand the work over.

| Widget | Callbacks |
|---|---|
| `Button` | `click`, `doubleClick`, `longClick`, `rightClick` |
| `MultiStateButton` | `click` (and the others of a button) |
| sliders, dial, `InputWidget` | `value_changed` |
| `MultiSelectWidget` | `selection_changed` |
| `CheckboxWidget` | `changed` |
| `JoystickWidget` | `position_changed(x, y)` |
| `StateMachineWidget` | `mode_clicked(widget, mode_id)` |
| `ParameterTable` | `applied(changes)` |
| table cells | `update_request(value)` |
| map | `map.events.click`, `double_click`, `right_click`, `long_press`, each with `{'x': ..., 'y': ...}` |

## Bindings

Many widgets only mirror a value in your program. Instead of a callback in one direction and an assignment
in the other, bind them:

```python
gain_slider.bind(controller.settings, 'gain')                       # both ways
speed_number.bind(robot, 'speed', direction='to_widget')            # show only
pitch_number.bind(robot, 'pitch', direction='to_widget', rate=10,
                  to_widget=lambda rad: round(math.degrees(rad), 1))   # convert on the way
voltage_number.bind(lambda: battery.read_voltage())                 # a function as the source
```

- The target can be an object with an attribute, a dict with a key, or a function.
- `direction` is `'both'`, `'to_widget'` or `'to_target'`.
- `rate` is how often the target is looked at for changes, in Hz. One thread serves all bindings.
- Two widgets bound to the same attribute follow each other, and so does a `ParameterTable` on the same
  object after `table.refresh()`.

Bindings and callbacks work side by side: a bound slider still calls `value_changed`.
