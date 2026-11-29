"""
Events
======

A procedure that waits for the person: press Start, set the speed to at least 80, then confirm or abort.

With callbacks alone this takes a state variable and a function per step. With events the procedure is written
from top to bottom, the way one would describe it, and it stops at each step until what it waits for happens:

    start.events.click.wait()
    speed.events.value_changed.wait(predicate=lambda flags, data: data >= 80, timeout=20)
    wait_for_events(OR(confirm.events.click, abort.events.click))

Every widget has `widget.events.<name>` for each of its callbacks `widget.callbacks.<name>`.

Run from the root of the repository:
    python -m examples.events.events_example
"""

import threading
import time

from bilbolab_gui import GUI, Category, Page, getHostIP
from bilbolab_gui.events import Event, EventFlag, wait_for_events, OR, TIMEOUT
from bilbolab_gui.widgets import Button, SliderWidget, TextWidget, StatusWidget, StatusWidgetElement

GREEN, RED, BLUE, GREY = [0.15, 0.45, 0.2], [0.5, 0.15, 0.15], [0.2, 0.35, 0.55], [0.27, 0.28, 0.32]
WAITING, DONE, FAILED, IDLE = [0.85, 0.7, 0.15], [0.1, 0.7, 0.2], [0.9, 0.2, 0.2], [0.45, 0.45, 0.45]


def main():
    gui = GUI(id='events', host=getHostIP(), run_js=True)
    category = Category(id='main', name='Events', icon='E')
    gui.addCategory(category)
    page = Page(id='procedure', name='Procedure')
    category.addPage(page)

    instruction = TextWidget(widget_id='instruction', text='Press Start', font_size=16)
    start = Button(widget_id='start', text='Start', color=GREEN)
    speed = SliderWidget(widget_id='speed', title='Speed', min_value=0, max_value=100, increment=1, value=20,
                         continuousUpdates=True)
    confirm = Button(widget_id='confirm', text='Confirm', color=BLUE)
    abort = Button(widget_id='abort', text='Abort', color=RED)
    steps = StatusWidget(widget_id='steps', elements={
        'start': StatusWidgetElement(label='1  Press Start', color=IDLE, status=''),
        'speed': StatusWidgetElement(label='2  Speed to 80 or more (20 s)', color=IDLE, status=''),
        'decide': StatusWidgetElement(label='3  Confirm or abort', color=IDLE, status=''),
    })
    page.add(instruction, row=1, column=1, width=24, height=2)
    page.add(start, row=3, column=1, width=6, height=3)
    page.add(speed, row=3, column=7, width=12, height=3)
    page.add(confirm, row=3, column=19, width=6, height=3)
    page.add(abort, row=6, column=19, width=6, height=3)
    page.add(steps, row=6, column=1, width=18, height=5)

    # An event of your own: other parts of a program can wait for it or react to it, like for a widget's.
    finished = Event(id='finished', flags=EventFlag('result', str))
    finished.on(lambda data, *args, **kwargs: gui.print(f'Procedure finished after {data:.1f} s',
                                                         color=[0.6, 0.85, 0.65]))

    def show(step: str, color, status: str, text: str):
        steps.elements[step].color = color
        steps.elements[step].status = status
        steps.updateConfig()
        instruction.updateConfig(text=text)

    def procedure():
        while True:
            for step in steps.elements:
                show(step, IDLE, '', 'Press Start')

            # 1. stop here until the button is pressed
            show('start', WAITING, 'waiting', 'Press Start')
            start.events.click.wait()
            began = time.time()
            show('start', DONE, 'done', 'Move the speed to 80 or more')

            # 2. wait for a value that fits, but not forever
            show('speed', WAITING, 'waiting', 'Move the speed to 80 or more')
            value, _ = speed.events.value_changed.wait(predicate=lambda flags, data: data >= 80, timeout=20)
            if value is TIMEOUT:
                show('speed', FAILED, 'too slow', 'That took more than 20 seconds. Starting over.')
                time.sleep(2.5)
                continue
            show('speed', DONE, f'{value:.0f}', 'Confirm or abort')

            # 3. whichever of two things happens first
            show('decide', WAITING, 'waiting', 'Confirm or abort')
            _, match = wait_for_events(OR(confirm.events.click, abort.events.click))
            if match.caused_by(confirm.events.click):
                show('decide', DONE, 'confirmed', 'Confirmed. Starting over in a moment.')
                finished.set(data=time.time() - began, flags={'result': 'confirmed'})
            else:
                show('decide', FAILED, 'aborted', 'Aborted. Starting over in a moment.')
                finished.set(data=time.time() - began, flags={'result': 'aborted'})
            time.sleep(2.5)

    gui.start()
    threading.Thread(target=procedure, daemon=True).start()
    while True:
        time.sleep(1)


if __name__ == '__main__':
    main()
