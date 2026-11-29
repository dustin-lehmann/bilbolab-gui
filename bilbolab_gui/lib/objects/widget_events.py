"""
Events for widgets.

Every widget reports what happens through callbacks (``button.callbacks.click``). The same things are available
as events, which can do what a callback cannot: a program can wait for them, combine them, and filter them.

    button.events.click.wait(timeout=30)                       # stop here until the button is pressed
    button.events.click.on(function, once=True)                # like a callback, with the options of events
    wait_for_events(OR(start.events.click, abort.events.click))

``widget.events.<name>`` exists for every callback ``widget.callbacks.<name>``. It is made the first time it is
asked for, so a widget whose events are never used costs nothing.

The data of the event is what the callback gets: the value for ``value_changed``, the position of a
joystick as ``[x, y]``, nothing for a click. See ``event_data`` below.
"""
from __future__ import annotations

from bilbolab_gui.utils.events import Event


def event_data(widget, args: tuple, kwargs: dict):
    """What a callback was called with, as the data of an event: without the widget itself and without the client."""
    values = [value for value in args if value is not widget]
    named = {key: value for key, value in kwargs.items()
             if key not in ('widget', 'sender', 'client') and value is not widget}
    if not named:
        return values[0] if len(values) == 1 else (values or None)   # one value, several as a list, or nothing
    if not values:
        return named
    return {'args': values, **named}


class WidgetEvents:
    """``widget.events``: one event per callback of the widget, made when first used."""

    def __init__(self, widget, own=None):
        object.__setattr__(self, '_widget', widget)
        object.__setattr__(self, '_events', {})
        object.__setattr__(self, '_own', own)  # events a widget class defines itself; they take precedence

    def __getattr__(self, name: str) -> Event:
        events = object.__getattribute__(self, '_events')
        if name in events:
            return events[name]
        own = object.__getattribute__(self, '_own')
        own_event = getattr(own, name, None) if own is not None and not name.startswith('_') else None
        if not isinstance(own_event, Event):
            own_event = None
        widget = object.__getattribute__(self, '_widget')
        container = getattr(getattr(widget, 'callbacks', None), name, None)
        if container is None or not hasattr(container, 'register'):
            if own_event is not None:
                events[name] = own_event
                return own_event
            available = ', '.join(sorted(self.names())) or 'none'
            raise AttributeError(f"{type(widget).__name__} '{widget.id}' has no event '{name}'. Available: {available}")

        # An event the widget class declares itself is used as it is, and fed from the callback of the same name.
        # Events are not deep-copied here: the data is small, and some callbacks pass objects that cannot be copied.
        event = own_event if own_event is not None else Event(id=name, copy_data_on_set=False)

        def forward(*args, **kwargs):
            event.set(event_data(widget, args, kwargs))

        container.register(forward)
        events[name] = event
        return event

    def names(self) -> list[str]:
        """The events this widget has."""
        callbacks = getattr(object.__getattribute__(self, '_widget'), 'callbacks', None)
        names = set() if callbacks is None else {
            name for name in dir(callbacks)
            if not name.startswith('_') and hasattr(getattr(callbacks, name, None), 'register')}
        own = object.__getattribute__(self, '_own')
        if own is not None:
            names |= {name for name in dir(own) if not name.startswith('_') and isinstance(getattr(own, name, None), Event)}
        return sorted(names)

    def __dir__(self):
        return self.names()
