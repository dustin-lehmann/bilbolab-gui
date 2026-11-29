"""
bilbolab-gui: a web GUI framework for robots, experiments and lab setups, driven from Python.

    from bilbolab_gui import GUI, Category, Page
    from bilbolab_gui.widgets import Button, SliderWidget

    gui = GUI(id='demo', host='localhost', run_js=True)
    category = Category(id='main', name='Main')
    gui.addCategory(category)
    page = Page(id='home', name='Home')
    category.addPage(page)

    button = Button(widget_id='hello', text='Hello')
    page.add(button, row=1, column=1, width=6, height=2)
    button.callbacks.click.register(lambda *a, **kw: gui.print('Hello from Python'))
    gui.start()

Modules
    bilbolab_gui           GUI, Category, Page (desktop); App, Folder, FolderPage (phone and tablet)
    bilbolab_gui.widgets   every widget
    bilbolab_gui.layout    Grid, Stack, Tabs, Collapsible
    bilbolab_gui.cli       CLI, CommandSet, Command, CommandArgument
    bilbolab_gui.events    Event, wait_for_events, AND, OR: wait for what happens in the GUI, and events of your own
    bilbolab_gui.map       the 2D map and its objects
    bilbolab_gui.plots     realtime plot and line plot
    bilbolab_gui.scene3d   the 3D scene (BabylonJS) and its objects
"""

__version__ = '0.1.0'

from bilbolab_gui.gui import GUI, Category, Page
from bilbolab_gui.app import App, Folder, FolderPage
from bilbolab_gui.utils.network.network import getHostIP

__all__ = ['GUI', 'Category', 'Page', 'App', 'Folder', 'FolderPage', 'getHostIP', '__version__']
