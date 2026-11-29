"""
Events: things that happen, to react to, wait for, and combine.

    from bilbolab_gui.events import Event, EventFlag, wait_for_events, on_events, AND, OR, TIMEOUT

    button.events.click.wait(timeout=30)                # every widget has events, one per callback
    the_map.events.double_click.on(go_there)            # the map reports clicks as events
    done = Event(id='done', flags=EventFlag('robot', str))      # and you can make your own
"""
from bilbolab_gui.utils.events import (Event, EventFlag, EventContainer, event_definition, wait_for_events,
                                       on_events, AND, OR, TIMEOUT, pred_flag_equals, pred_flag_in,
                                       pred_flag_contains, pred_data_equals, pred_data_in,
                                       pred_data_dict_key_equals)

__all__ = ['Event', 'EventFlag', 'EventContainer', 'event_definition', 'wait_for_events', 'on_events', 'AND', 'OR',
           'TIMEOUT', 'pred_flag_equals', 'pred_flag_in', 'pred_flag_contains', 'pred_data_equals', 'pred_data_in',
           'pred_data_dict_key_equals']
