/**
 * Highlight frame (see lib/highlight.py): a coloured frame with a soft inner glow over an element.
 * Used by the category frame (gui.js applyHighlight) and by every widget (Widget.setHighlight).
 * highlight = {color: [r, g, b] (0..1 or 0..255), label, pulse, width, strength (0..1)} or null.
 */

/** A frame element to put inside a positioned container (it covers the container: inset 0). */
export function createHighlightFrame(className = '') {
    const frame = document.createElement('div');
    frame.className = `gui-highlight ${className}`.trim();
    const label = document.createElement('div');
    label.className = 'gui-highlight__label';
    frame.appendChild(label);
    return frame;
}

/** Show the highlight on a frame from createHighlightFrame, or hide it (null). */
export function renderHighlight(frame, highlight) {
    if (!frame) return;
    if (!highlight || !highlight.color) {
        frame.classList.remove('on', 'pulse');
        return;
    }
    const color = highlight.color.slice(0, 3);
    const scale = color.some(v => v > 1) ? 1 : 255;
    const [r, g, b] = color.map(v => Math.round(v * scale));
    frame.style.setProperty('--hl-rgb', `${r}, ${g}, ${b}`);
    frame.style.setProperty('--hl-width', `${highlight.width || 2}px`);
    frame.style.setProperty('--hl-strength', `${highlight.strength ?? 1}`);
    const label = frame.querySelector('.gui-highlight__label');
    if (label) {
        label.textContent = highlight.label || '';
        label.style.display = highlight.label ? '' : 'none';
    }
    frame.classList.add('on');
    frame.classList.toggle('pulse', !!highlight.pulse);
}
