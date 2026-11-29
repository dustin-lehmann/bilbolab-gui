# Terminal and commands

The desktop page has a terminal at the bottom. It shows what your program prints and runs commands that you
define in Python. The same commands appear in the [phone and tablet app](Phone-and-Tablet-App.md) as a list
to tap.

![The terminal: output, the hints row, and the input line with the current set](images/terminal-output.png)

From top to bottom: the output, a row of hints (what can be typed next) with the buttons of the terminal on
the right, and the input line. The orange badges in front of the input show the set you are in, here
`mission` below the root `~`.

## Printing

```python
gui.print('Controller started')
gui.print('Battery low', color=[0.95, 0.7, 0.3])        # RGB, 0 to 1
```

## Defining commands

A command is a Python function with a name, a description and its arguments. Commands are grouped in
**command sets**, which can contain further sets, like folders.

```python
from bilbolab_gui.cli import CLI, CommandSet, Command, CommandArgument

def cmd_status():
    return f'mode {robot.mode}, speed {robot.speed:.2f} m/s'

def cmd_goto(x: float, y: float, speed: float = 0.5, slow: bool = False):
    robot.go_to(x, y, speed * (0.5 if slow else 1.0))
    return f'Driving to ({x:.2f}, {y:.2f})'

root = CommandSet(name='root', description='My commands')
root.addCommand(Command(name='status', function=cmd_status, description='What the robot is doing'))

mission = CommandSet(name='mission', description='Where to drive')
mission.addCommand(Command(name='goto', function=cmd_goto, description='Drive to a point', arguments=[
    CommandArgument(name='x', type=float, short_name='x', description='x in metres'),
    CommandArgument(name='y', type=float, short_name='y', description='y in metres'),
    CommandArgument(name='speed', type=float, short_name='s', optional=True, default=0.5,
                    description='Speed in m/s'),
    CommandArgument(name='slow', type=bool, is_flag=True, optional=True, default=False, short_name='w',
                    description='Half speed')]))
root.addChild(mission)

cli = CLI(id='cli', root=root, allow_set_change=True)
gui.cli_terminal.setCLI(cli)
```

`allow_set_change=True` lets the person move into a set (type `mission`, then only `goto ...`). Without it,
commands are always given from the root.

### Arguments

| Field | Meaning |
|---|---|
| `name` | the long name, written `--name value` |
| `type` | `float`, `int`, `str` or `bool`; the text is converted before your function is called |
| `short_name` | a short form, written `-s value` |
| `optional`, `default` | an argument that may be left out, and its value then |
| `is_flag` | a switch without a value: present means `True` |
| `array_size` | a list of that many values, written `[1,0.5,0]` |
| `description` | shown in the hints, the help and the app |

The argument names are the parameter names of your function.

### What a command returns

In the phone app, what the function returns is printed as the result, and an exception is shown as an error.
In the desktop terminal a command prints by itself, with `gui.print(...)`. A small wrapper covers both:

```python
import functools

def printed(function):
    @functools.wraps(function)
    def wrapper(*args, **kwargs):
        result = function(*args, **kwargs)
        if result:
            gui.print(str(result))
        return result
    return wrapper

root.addCommand(Command(name='status', function=printed(cmd_status), description='What the robot is doing'))
```

### Slow commands

A command runs in the thread that received it. Give a command that takes long `execute_in_thread=True`, so
the terminal stays usable while it runs. `command.callbacks.completed` is called with the return value when a
command has finished, in either case:

```python
tour = Command(name='tour', function=cmd_tour, execute_in_thread=True, description='Visit the four corners')
tour.callbacks.completed.register(lambda result, *args, **kwargs: gui.print(f'Tour: {result}'))
```

### Adding commands later

Sets and commands can be added while the GUI runs, for example when a robot connects; the terminal and the
app update. A set can be taken out again with `removeChild`.

```python
mission.addCommand(Command(name='dock', function=cmd_dock, description='Drive to the charger'))

robot_set = CommandSet(name='bilbo2', description='Commands of the robot that just connected')
root.addChild(robot_set)
root.removeChild('bilbo2')
```

### Running a command from Python

```python
cli.runCommand('mission goto -x 1.5 -y 1', from_root=True)
```

## Writing commands in the terminal

All of these call `cmd_goto(1.5, 1.0, ...)` from above:

```
mission goto -x 1.5 -y 1                     short names
mission goto --x 1.5 --y 1 --speed 0.8       long names
mission goto 1.5 1                           by position, in the order the arguments are defined
mission goto 1.5 -2.5 0.3                    negative numbers are fine by position
mission goto -x 1.5 -y 1 --slow              a flag
mission goto -x 1.5 -y 1 --slow 0            a flag switched off explicitly
```

Other kinds of values:

```
say -t "hello there" -n 2                    text with spaces goes in quotes
mission tools led -c [1,0.5,0]               a list
```

Moving between sets:

```
mission            enter the set "mission"; from then on:  goto 1.5 1
tools              enter a set inside it
..                 one set up
~                  back to the root
~ status           run a root command without leaving the current set
.. goto 3 3        run a command of the set above
```

A wrong line does nothing and says why: `Argument 'y' was not provided`, or `Invalid command string` for a
name that does not exist.

## Help while typing

![Hints for the arguments of a command](images/terminal-arguments.png)

- The **hints row** shows what fits next: sets in orange and commands in blue, then the arguments of the
  command you are typing, green for those that are needed and grey for optional ones. A click on a hint
  writes it into the input; **Option+click** on a set enters it.
- **Tab** completes what you are typing.
- **↑** and **↓** go through the commands used in the current set. **Shift+↑** searches the history of all
  sets and shows the path; **Option+↑** goes through everything. **Tab** or **Enter** accepts a suggestion,
  **→** accepts it letter by letter, **Esc** leaves the history.
- A tap on **Option** jumps into the input line, and out of it again.
- **Esc** clears the input.
- `clear` empties the output, `ch` clears the history.
- Output can be selected with the mouse and copied.

### The buttons

| Button | |
|---|---|
| **✕** | clear the input |
| **?** | help: keys, symbols and the special commands |
| **gear** | settings of the terminal |
| **folder** | the command browser |
| **arrows** | open the terminal in its own, larger window; it takes the output along |
| **bin** | clear the output |

### The command browser

The folder button lists every set and command with its arguments and description, and a field to filter
them. A click on a command writes it into the input line with the path from where you are; a click on a set
name goes there.

![The command browser](images/terminal-browser.png)

### The help

![The help of the terminal](images/terminal-help.png)

## A complete example

```bash
python -m examples.cli.cli_example
```

The showcase (`python -m examples.showcase.showcase_example`) has three sets with nested ones:
`mission` (`goto`, `add`, `home`, `patrol`, `tour`), `world` (`shuffle`, `obstacles`, and the set `camera`)
and `robot` (`settings`, `set`, `reset`).

## On a phone

Give the app the same `CLI` object and the commands become a list to tap, with a form for the arguments:

```python
app.setCLI(cli)
```

See [Phone and tablet app](Phone-and-Tablet-App.md).
