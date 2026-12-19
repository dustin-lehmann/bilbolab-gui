"""
Highlight frame: a coloured frame with a soft inner glow over a part of the GUI, e.g. red while a robot is armed.

The same look for a whole category (Category.setHighlight: head bar, page tabs, pages) and for any widget or group
(Widget.setHighlight). The frame never blocks the mouse. In the browser: lib/highlight.js.
"""
from __future__ import annotations


def highlight_payload(color=None, label: str = '', pulse: bool = False, width: int = 2,
                      strength: float = 1.0) -> dict | None:
    """The highlight as sent to the browser; None (no colour) removes it.

    color: [r, g, b] 0..1 (or 0..255); label: small tag at the top edge, e.g. 'ARMED'; pulse: the glow breathes
    slowly; width: line width in px; strength: 0..1, how strong line and glow are (0.4 = a light tint)."""
    if color is None:
        return None
    return {'color': [float(c) for c in color][:3], 'label': label or '', 'pulse': bool(pulse), 'width': int(width),
            'strength': max(0.0, min(1.0, float(strength)))}
