/**
 * The logo of the page: the one given in Python (GUI option 'logo_path', App option 'logo'), else BILBOLab's.
 * The browser tab icon likewise (GUI option 'icon_path'), else BILBO's from the HTML.
 * Python passes them in runtime-config.js (built front end) or as VITE_LOGO / VITE_ICON (development server).
 */
const DEFAULT_LOGO = new URL('./symbols/bilbolab_logo.png', import.meta.url).href;

export function customLogo() {
    const runtime = window.__BILBOLAB_GUI__ || {};
    return runtime.logo || import.meta.env.VITE_LOGO || null;
}

export function logoUrl() {
    return customLogo() || DEFAULT_LOGO;
}

export function customIcon() {
    const runtime = window.__BILBOLAB_GUI__ || {};
    return runtime.icon || import.meta.env.VITE_ICON || null;
}

/** Use the icon given in Python for the browser tab (keeps the HTML's icon when there is none). */
export function applyIcon() {
    const icon = customIcon();
    if (!icon) return;
    document.querySelectorAll('link[rel~="icon"]').forEach(link => link.remove());
    const link = document.createElement('link');
    link.rel = 'icon';
    link.href = icon;
    document.head.appendChild(link);
}
