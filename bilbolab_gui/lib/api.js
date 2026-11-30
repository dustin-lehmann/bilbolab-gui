/**
 * The public JavaScript API of bilbolab-gui, for your own widgets and 3D objects.
 *
 *     import {Widget, registerWidget, getColor} from 'bilbolab-gui';
 *
 * Everything exported here stays available under this name; other modules of the package can change.
 * See the wiki page "Your own widgets".
 */

// --- widgets ---------------------------------------------------------------------------------------------------------
export {Widget} from './objects/objects.js';
export {registerWidget} from './objects/mapping.js';
export {ButtonWidget} from './objects/js/buttons.js';
export {DigitalNumberWidget, TextWidget} from './objects/js/text.js';

// --- helpers ---------------------------------------------------------------------------------------------------------
export {getColor, getFittingFontSizeSingleContainer} from './helpers.js';

// --- 3D objects ------------------------------------------------------------------------------------------------------
export {BabylonObject} from '../babylon/lib/objects.js';
export {registerBabylonObject} from '../babylon/lib/objects/mapping.js';
export {coordinatesToBabylon, getBabylonColor3, getBabylonColor, loadTexture} from '../babylon/lib/babylon_utils.js';
