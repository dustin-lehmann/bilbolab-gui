/**
 * The logo of the page: the one given in Python (GUI option 'logo_path', App option 'logo'), else BILBOLab's.
 * Python passes it in runtime-config.js (built front end) or as VITE_LOGO (development server).
 */
const DEFAULT_LOGO = new URL('./symbols/bilbolab_logo.png', import.meta.url).href;

export function customLogo() {
    const runtime = window.__BILBOLAB_GUI__ || {};
    return runtime.logo || import.meta.env.VITE_LOGO || null;
}

export function logoUrl() {
    return customLogo() || DEFAULT_LOGO;
}
