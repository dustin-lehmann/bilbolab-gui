// The JavaScript half of the beacon, a 3D object. The Python half is beacon.py.
import {BabylonObject, registerBabylonObject, getBabylonColor3} from 'bilbolab-gui';
import {MeshBuilder, StandardMaterial} from '@babylonjs/core';

const PULSE = 1.2;      // seconds per pulse of the ring

class Beacon extends BabylonObject {
    constructor(id, babylon, payload = {}) {
        super(id, babylon, payload);
        this.config = {color: [1.0, 0.8, 0.1], height: 0.4, ...this.config};
        this.data = {x: 0, y: 0, active: true, ...this.data};
        this.buildObject();
    }

    buildObject() {
        const {color, height} = this.config;
        // meshes hang on this.root, which carries the position; in Babylon, y is up
        this.material = new StandardMaterial(`${this.id}_mat`, this.scene);
        this.material.diffuseColor = getBabylonColor3(color);

        this.pole = MeshBuilder.CreateCylinder(`${this.id}_pole`, {height, diameter: 0.025}, this.scene);
        this.pole.position.y = height / 2;
        this.pole.material = this.material;
        this.pole.parent = this.root;

        this.light = MeshBuilder.CreateSphere(`${this.id}_light`, {diameter: 0.08, segments: 16}, this.scene);
        this.light.position.y = height;
        this.lightMaterial = new StandardMaterial(`${this.id}_light_mat`, this.scene);
        this.light.material = this.lightMaterial;
        this.light.parent = this.root;

        this.ring = MeshBuilder.CreateTorus(`${this.id}_ring`, {diameter: 0.22, thickness: 0.012, tessellation: 48},
            this.scene);
        this.ring.position.y = 0.006;
        this.ringMaterial = new StandardMaterial(`${this.id}_ring_mat`, this.scene);
        this.ringMaterial.emissiveColor = getBabylonColor3(color);
        this.ringMaterial.disableLighting = true;      // the ring glows in its own colour
        this.ring.material = this.ringMaterial;
        this.ring.parent = this.root;

        for (const mesh of [this.pole, this.light, this.ring]) mesh.isPickable = false;
        if (this.scene.shadowGenerator) this.scene.shadowGenerator.addShadowCaster(this.pole, true);

        // the ring grows and fades, once per PULSE, while the beacon is active
        this.time = 0;
        this.observer = this.scene.onBeforeRenderObservable.add(() => {
            this.time += this.scene.getEngine().getDeltaTime() / 1000;
            const k = (this.time % PULSE) / PULSE;
            const scale = this.data.active ? 1 + 2.5 * k : 1;
            this.ring.scaling.set(scale, 1, scale);
            this.ringMaterial.alpha = this.data.active ? 1 - k : 0.2;
        });

        this.onBuilt();
        this.update(this.data);
    }

    // data from Python: beacon.set(x=..., active=...) sends getData()
    update(data) {
        this.data = {...this.data, ...data};
        this.setPosition([this.data.x, this.data.y, 0]);
        const color = getBabylonColor3(this.config.color);
        this.lightMaterial.emissiveColor = this.data.active ? color : color.scale(0.15);
        this.lightMaterial.diffuseColor = this.data.active ? color : color.scale(0.3);
    }

    highlight(state) {}
    dim(state) {}
    onMessage(message) {}

    delete() {
        this.scene.onBeforeRenderObservable.remove(this.observer);
        for (const mesh of [this.pole, this.light, this.ring]) mesh.dispose();
        for (const material of [this.material, this.lightMaterial, this.ringMaterial]) material.dispose();
    }
}

registerBabylonObject('example_beacon', Beacon);     // the same name as `type` of the Python class
