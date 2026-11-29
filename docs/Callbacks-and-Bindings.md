# Callbacks, events and bindings

Three ways to connect widgets to your program:

| | Use it when |
|---|---|
| **Callbacks** | something should happen each time: a click starts the motor |
| **Events** | your program should wait for something, or react to a combination: "continue when Start is pressed, or after 30 seconds" |
| **Bindings** | a widget simply mirrors a value: a slider for a gain, a number for a speed |

They work side by side on the same widget.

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

## Events

An event is something that happens and that a program can wait for. Every widget has one event per callback,
under the same name: `button.callbacks.click` and `button.events.click`.

![A procedure that waits for the person at each step](images/events.png)

### Waiting

```python
start.events.click.wait()                          # stop here until Start is pressed
data, match = start.events.click.wait(timeout=30)  # ... or until 30 seconds have passed
if data is TIMEOUT:
    gui.print('Nobody pressed Start')
```

`wait` returns the data of the event and a description of what matched. The data is what the callback would
get: the value for `value_changed`, `[x, y]` for a joystick, nothing for a click. After a timeout the data
is the constant `TIMEOUT`.

This turns a procedure into code that reads from top to bottom:

```python
from bilbolab_gui.events import wait_for_events, OR, TIMEOUT

def procedure():
    start.events.click.wait()
    value, _ = speed.events.value_changed.wait(predicate=lambda flags, data: data >= 80, timeout=20)
    if value is TIMEOUT:
        return 'too slow'
    _, match = wait_for_events(OR(confirm.events.click, abort.events.click))
    return 'confirmed' if match.caused_by(confirm.events.click) else 'aborted'

threading.Thread(target=procedure, daemon=True).start()      # not in a callback: it would block the GUI
```

Run a procedure that waits in a thread of its own, as above.

### Filtering

A predicate decides which occurrences count. It gets the flags and the data of the event:

```python
speed.events.value_changed.wait(predicate=lambda flags, data: data >= 80)
```

### Combining

```python
from bilbolab_gui.events import wait_for_events, on_events, AND, OR

wait_for_events(OR(confirm.events.click, abort.events.click), timeout=60)      # whichever comes first
wait_for_events(AND(left_ready.events.click, right_ready.events.click))        # both, in any order
wait_for_events(OR(AND(a.events.click, b.events.click), abort.events.click))   # they nest

data, match = wait_for_events(OR(confirm.events.click, abort.events.click))
match.caused_by(abort.events.click)                                            # which one it was
```

### Reacting

`on` registers a function, like a callback, with options a callback does not have:

```python
handle = slider.events.value_changed.on(update_plot, max_rate=5)      # at most five calls per second
button.events.click.on(first_press, once=True)                        # only the next time
handle.stop()                                                         # unsubscribe

on_events(AND(armed.events.click, start.events.click), launch)        # a function for a combination
```

### Other things that have events

- The **map**: `the_map.events.click`, `double_click`, `right_click`, `long_press`, `middle_click`, each with
  `{'x': ..., 'y': ...}` in metres.
- Pages of the **app**: `page.events.open`.

### Events of your own

The same mechanism is there for your program. An event can carry data and **flags**, small labels to filter
by:

```python
from bilbolab_gui.events import Event, EventFlag, pred_flag_equals

lap_done = Event(id='lap_done', flags=EventFlag('robot', str))

lap_done.set(data={'time': 12.4}, flags={'robot': 'bilbo1'})                  # where it happens
data, _ = lap_done.wait(predicate=pred_flag_equals('robot', 'bilbo1'), timeout=60)   # where it is awaited
lap_done.on(lambda data, *args, **kwargs: gui.print(f"Lap in {data['time']} s"))
```

A group of events that belong to an object:

```python
from bilbolab_gui.events import event_definition

@event_definition
class RobotEvents:
    started: Event
    stopped: Event
    lap_done: Event = Event(flags=[EventFlag('robot', str)])

class Robot:
    def __init__(self):
        self.events = RobotEvents()
```

Try it:

```bash
python -m examples.events.events_example
```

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

Bindings, callbacks and events work side by side: a bound slider still calls `value_changed` and sets
`slider.events.value_changed`.
