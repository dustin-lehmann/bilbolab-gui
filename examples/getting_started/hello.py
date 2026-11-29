"""
Hello
=====

The smallest useful GUI: a button, a slider and a number. It shows the three things nearly every page does:
put widgets on the grid, react to them with callbacks, and write values back from Python.

Run from the root of the repository:
    python -m examples.getting_started.hello

Then open the address it prints.
"""

import time

from bilbolab_gui import GUI, Category, Page, getHostIP
from bilbolab_gui.widgets import Button, SliderWidget, DigitalNumberWidget


def main():
    gui = GUI(id='hello', host=getHostIP(), run_js=True)

    # navigation: a category in the sidebar, a page in it
    category = Category(id='main', name='Main', icon='M')
    gui.addCategory(category)
    page = Page(id='home', name='Home')
    category.addPage(page)

    # widgets go on a grid of 50 columns and 18 rows
    button = Button(widget_id='hello', text='Say hello', color=[0.2, 0.35, 0.55])
    speed = SliderWidget(widget_id='speed', title='Speed', min_value=0, max_value=100, increment=1, value=40,
                         continuousUpdates=True)
    number = DigitalNumberWidget(widget_id='doubled', title='Twice the speed', value=80, min_value=0, max_value=200,
                                 increment=1)
    page.add(button, row=1, column=1, width=8, height=3)
    page.add(speed, row=1, column=9, width=14, height=3)
    page.add(number, row=1, column=23, width=8, height=3)

    # the browser reports to Python through callbacks; Python writes back by setting values
    button.callbacks.click.register(lambda *args, **kwargs: gui.print('Hello from Python'))

    def on_speed(value, *args, **kwargs):
        number.value = 2 * float(value)

    speed.callbacks.value_changed.register(on_speed)

    gui.start()
    while True:
        time.sleep(1)


if __name__ == '__main__':
    main()
