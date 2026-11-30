import {BabylonBilbo} from "./bilbo/bilbo.js";
import {BabylonFrodo} from "./frodo/frodo.js";
import {BabylonBox, BabylonWall, BabylonWall_Fancy} from "./box/box.js";
import {BabylonFloorInstanced, BabylonSimpleFloor} from "./floor/floor.js";
import {BabylonCircleDrawing, BabylonLineDrawing, BabylonPathDrawing, BabylonPointsDrawing, BabylonRectangleDrawing} from "./drawings";
import {ArucoStatic} from "./static/static";
import {ClusterTool} from "./clustertool/clustertool";
import {BabylonLaserLine} from "./laser/laser.js";
import {BabylonCylinder} from "./cylinder/cylinder.js";
import {BabylonSphere} from "./sphere/sphere.js";
import {BabylonLedTileFloor} from "./floor/led_tile_floor.js";
import {BabylonPath3D, BabylonQuadrotor, BabylonRingGate} from "./aerial/aerial.js";

export let BABYLON_OBJECT_MAPPINGS = {
    'bilbo': BabylonBilbo,
    'bilbo_simple': null,
    'frodo': BabylonFrodo,
    'box': BabylonBox,
    'floor': BabylonFloorInstanced,
    'floor_simple': BabylonSimpleFloor,
    'wall': BabylonWall,
    'wall_fancy': BabylonWall_Fancy,
    "rectangle_drawing": BabylonRectangleDrawing,
    "circle_drawing": BabylonCircleDrawing,
    "line_drawing": BabylonLineDrawing,
    "path_drawing": BabylonPathDrawing,
    "points_drawing": BabylonPointsDrawing,
    'static': ArucoStatic,
    'clustertool': ClusterTool,
    'laser_line': BabylonLaserLine,
    'cylinder': BabylonCylinder,
    'sphere': BabylonSphere,
    'led_tile_floor': BabylonLedTileFloor,
    'quadrotor': BabylonQuadrotor,
    'ring_gate': BabylonRingGate,
    'path3d': BabylonPath3D,
}
/**
 * Register a 3D object class for a type name, so projects can add their own objects without editing the table
 * above. The type must match the `type` of the Python class (derived from BabylonObject).
 */
export function registerBabylonObject(type, object_class) {
    if (BABYLON_OBJECT_MAPPINGS[type] && BABYLON_OBJECT_MAPPINGS[type] !== object_class) {
        console.warn(`registerBabylonObject: replacing the class registered for type "${type}"`);
    }
    BABYLON_OBJECT_MAPPINGS[type] = object_class;
}
