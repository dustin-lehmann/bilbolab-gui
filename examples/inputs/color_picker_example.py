"""
Colour Picker Example
=====================

Shows the ColorPickerWidget in three sizes:
  - a large picker with swatches, starting in wheel mode
  - a small picker (10 x 8 cells) starting in box mode
  - a narrow picker that offers only the slider mode

Every change made in the browser is printed to the Python console and shown in a circle indicator.
Every few seconds Python sets the large picker to the next colour of a list, which does not call
value_changed (watch the console: nothing is printed for these).

Run from the root of the repository:
    python -m examples.inputs.color_picker_example
"""

import time

from bilbolab_gui.utils.network.network import getHostIP
from bilbolab_gui.gui import GUI, Category, Page
from bilbolab_gui.widgets import ColorPickerWidget, CircleIndicator, TextWidget

PRESETS = [[1, 0, 0], [1, 0.5, 0], [1, 1, 0], [0, 1, 0], [0, 1, 1], [0, 0, 1], [1, 0, 1], [1, 1, 1]]
PYTHON_COLORS = [[0.2, 0.4, 1.0], [0.9, 0.2, 0.3], [0.3, 0.8, 0.4], [1.0, 0.75, 0.1]]


def main():
    host = getHostIP()
    app = GUI(id='gui', host=host, run_js=True)

    category = Category(id='inputs', name='Inputs', icon='I')
    app.addCategory(category)

    page = Page(id='color', name='Colour Picker')
    category.addPage(page, position=1)

    # --- Large picker with swatches ------------------------------------------------------------------------------
    picker = ColorPickerWidget(widget_id='led_color', value=[1.0, 0.5, 0.0], title='Colour',
                               swatches=PRESETS, max_updates_per_second=10)
    page.addWidget(picker, row=1, column=1, width=16, height=12)

    # --- Small picker, box mode ----------------------------------------------------------------------------------
    small = ColorPickerWidget(widget_id='small_color', value=[0.2, 0.6, 0.9], title='Small', mode='box',
                              swatches=PRESETS[:4])
    page.addWidget(small, row=1, column=18, width=10, height=8)

    # --- Narrow picker, sliders only -----------------------------------------------------------------------------
    sliders = ColorPickerWidget(widget_id='slider_color', value=[0.5, 0.5, 0.5], title='Sliders only',
                                modes=['sliders'])
    page.addWidget(sliders, row=1, column=29, width=9, height=7)

    # --- Feedback ------------------------------------------------------------------------------------------------
    indicator = CircleIndicator(widget_id='led', color=picker.value, size=60)
    page.addWidget(indicator, row=10, column=18, width=4, height=3)

    label = TextWidget(widget_id='value_label', text=format_color(picker.value), font_size=12)
    page.addWidget(label, row=10, column=22, width=16, height=3)

    def on_change(value, *args, **kwargs):
        print(f'[color_picker] value_changed -> {format_color(value)}')
        indicator.updateConfig(color=value)
        label.updateConfig(text=format_color(value))

    picker.callbacks.value_changed.register(on_change)
    small.callbacks.value_changed.register(
        lambda value, *args, **kwargs: print(f'[color_picker] small -> {format_color(value)}'))
    sliders.callbacks.value_changed.register(
        lambda value, *args, **kwargs: print(f'[color_picker] sliders -> {format_color(value)}'))

    # --- Start ---------------------------------------------------------------------------------------------------
    app.start()

    # Set the large picker from Python every few seconds (does not call value_changed)
    i = 0
    while True:
        time.sleep(4)
        color = PYTHON_COLORS[i % len(PYTHON_COLORS)]
        i += 1
        picker.value = color
        indicator.updateConfig(color=color)
        label.updateConfig(text=f'{format_color(color)} (set from Python)')
        print(f'[color_picker] set from Python -> {format_color(picker.value)}')


def format_color(value) -> str:
    return '[' + ', '.join(f'{channel:.3f}' for channel in value) + ']'


if __name__ == '__main__':
    main()
