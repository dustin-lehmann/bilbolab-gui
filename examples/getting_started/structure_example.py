"""
The parts of a GUI around the pages: categories (also nested), pages with their own grid, the bar on top of
a category, the bottom areas next to the terminal, and the emergency button.

    python -m examples.getting_started.structure_example
    python -m examples.getting_started.structure_example --no-emergency     # without the emergency button
"""
import sys
import time

from bilbolab_gui import GUI, Category, Page, getHostIP
from bilbolab_gui.widgets import (Button, TextWidget, BatteryIndicatorWidget, ConnectionIndicator,
                                  CircleIndicator, DigitalNumberWidget)

no_emergency = '--no-emergency' in sys.argv

gui = GUI(id='structure', host=getHostIP(), run_js=True, options={
    'enable_emergency_stop': not no_emergency,
    'bottom_group_size': [2, 4],           # the area next to the emergency button: 2 rows, 4 columns
    'category_bottom_group_size': [2, 4],  # makes room for an area that changes with the category
})

# === CATEGORIES AND PAGES =============================================================================================
robots = Category(id='robots', name='Robots', icon='🤖', bottom_group_size=[2, 4])
gui.addCategory(robots)

overview = Page(id='overview', name='Overview')                 # 18 rows x 50 columns, the default
robots.addPage(overview)
overview.add(TextWidget(widget_id='note', text='A page with the default grid: 18 x 50 cells', font_size=14),
             row=1, column=1, width=20, height=2)

coarse = Page(id='coarse', name='Coarse grid', grid_size=(4, 6))  # a page with its own grid
robots.addPage(coarse)
for i in range(6):
    coarse.add(Button(widget_id=f'b{i}', text=f'Cell {i + 1}', color=[0.2, 0.35, 0.55]),
               row=1 + i // 3, column=1 + 2 * (i % 3), width=2, height=1)

# A category inside a category: shown indented under its parent in the sidebar
bilbo1 = Category(id='bilbo1', name='BILBO 1', icon='1')
robots.addCategory(bilbo1)
drive = Page(id='drive', name='Drive')
bilbo1.addPage(drive)
drive.add(TextWidget(widget_id='hint', text='Pages of a sub-category', font_size=14), row=1, column=1, width=20,
          height=2)

settings = Category(id='settings', name='Settings', icon='⚙')
gui.addCategory(settings)
settings.addPage(Page(id='general', name='General'))

# === THE BAR ON TOP OF A CATEGORY =====================================================================================
# One row of 20 cells next to the page tabs, shown while the category is open
robots.headbar.addWidget(TextWidget(widget_id='fleet', text='Fleet: 3 robots', font_size=11), row=1, column=15,
                         width=4, height=1)

# === THE BOTTOM AREAS =================================================================================================
# gui.bottom_group: next to the emergency button, the same on every page and in every category
battery = BatteryIndicatorWidget(widget_id='battery', value=0.8, voltage=16.1, show='voltage')
link = ConnectionIndicator(widget_id='link')
gui.bottom_group.addWidget(battery, row=1, column=1, width=2, height=1)
gui.bottom_group.addWidget(link, row=1, column=3, width=1, height=1)
gui.bottom_group.addWidget(CircleIndicator(widget_id='ok', color=[0.2, 0.8, 0.3]), row=1, column=4, width=1,
                           height=1)
speed = DigitalNumberWidget(widget_id='speed', title='Speed', value=0, min_value=0, max_value=9.99,
                            increment=0.01, unit='m/s')
gui.bottom_group.addWidget(speed, row=2, column=1, width=4, height=1)

# category.bottom_group: shown while that category is open (needs category_bottom_group_size in the GUI options)
robots.bottom_group.addWidget(Button(widget_id='all_stop', text='Stop all robots', color=[0.5, 0.15, 0.15]),
                              row=1, column=1, width=4, height=2)


# === THE EMERGENCY BUTTON =============================================================================================
def on_emergency_stop(*args, **kwargs):
    print('Emergency stop pressed: stop everything here')


gui.callbacks.emergency_stop.register(on_emergency_stop)

gui.start()
t0 = time.time()
while True:
    speed.value = round(abs(2 * ((time.time() - t0) % 4 - 2)), 2)
    time.sleep(0.1)
