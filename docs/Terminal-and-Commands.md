# Terminal and commands

The desktop page has a terminal at the bottom. It shows what your program prints with `gui.print(...)` and
runs commands you define.

## Defining commands

```python
from bilbolab_gui.cli import CLI, CommandSet, Command, CommandArgument

def cmd_goto(x: float, y: float, speed: float = 0.5, slow: bool = False):
    robot.go_to(x, y, speed * (0.5 if slow else 1.0))
    return f'Driving to ({x:.2f}, {y:.2f})'        # what a command returns is shown in the app

root = CommandSet(name='root', description='My commands')
root.addCommand(Command(name='status', function=cmd_status, description='What the robot is doing'))

mission = CommandSet(name='mission', description='Where to drive')
mission.addCommand(Command(name='goto', function=cmd_goto, description='Drive to a point', arguments=[
    CommandArgument(name='x', type=float, short_name='x', description='x in metres'),
    CommandArgument(name='y', type=float, short_name='y', description='y in metres'),
    CommandArgument(name='speed', type=float, short_name='s', optional=True, default=0.5),
    CommandArgument(name='slow', type=bool, is_flag=True, optional=True, default=False)]))
root.addChild(mission)

cli = CLI(id='cli', root=root, allow_set_change=True)
gui.cli_terminal.setCLI(cli)
```

- A **command set** groups commands and can contain further sets.
- An **argument** has a type, an optional short name and default, and can be a flag (`--slow`) or a list
  (`array_size=3`, written `[1,0.5,0]`).
- `execute_in_thread=True` on a command keeps a slow command from blocking the terminal.

## Using the terminal

```
mission goto -x 1.5 -y 1 --slow
```

- Typing the name of a set enters it; the chips above the input line show where you are and what is there.
- **Tab** completes; **Esc** or a tap on **Option** goes one set up.
- The **?** button opens the help of the current set, the **folder** button a browser of all sets and
  commands. Clicking a command there writes it into the input line, with the path from where you are.
- The **enlarge** button opens the terminal in its own window.
- Output can be selected and copied.

## On a phone

The same `CLI` object makes the commands available in the [phone and tablet app](Phone-and-Tablet-App.md),
as a list to tap and a form for the arguments.
