"""Bubu seen from the side, for the climb in the trees: every frame of her movements.

  blender -b -P poses.py -- <first> <step> [samples] [percent of the size]

Renders the frames first, first + step, ... of FRAMES, so that several processes can share the work.
The light comes from the upper left and is warm, as the lights of the tree; the right side gets the cool
light of the window, like every ornament of tools/paint.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy
from mathutils import Euler, Vector

import bubu
import rig

rig.PITCH = math.radians(5)
SIDE = 46       # how much she turns away from the camera


def lights():
    world = bpy.data.worlds.new('dusk')
    bpy.context.scene.world = world
    world.use_nodes = True
    back = world.node_tree.nodes['Background']
    back.inputs['Color'].default_value = (.66, .62, .70, 1)
    back.inputs['Strength'].default_value = .9
    rig.area('key', (-50, -60, 62), (0, 0, 6), 30, 115000, (1, .88, .74))
    rig.area('window', (70, 10, 40), (0, 0, 6), 40, 60000, (.66, .82, 1))
    rig.area('rim', (-20, 80, 60), (0, 0, 8), 30, 90000, (1, .78, .5))


def add_wings(root):
    """Two thin wings that open over the shell; hidden until they are needed."""
    skin = rig.material('wing', rig.hexa('#fff3dc'), .25)
    skin.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .62
    vein = rig.material('vein', rig.hexa('#c9a36a'), .5)
    wings = []
    for side in (-1, 1):
        hinge = bpy.data.objects.new('hinge', None)
        bpy.context.scene.collection.objects.link(hinge)
        hinge.parent = root
        hinge.location = (side * 1.3, .2, 10.3)
        rig.ball('wing', (side * 4.6, 2.6, 0), (4.9, 2.7, .10), skin, hinge, rotation=(0, 0, math.radians(side * 24)))
        for turn in (10, 26, 42):
            a = math.radians(turn)
            rig.tube('vein', [(0, 0, .1), (side * 4 * math.cos(a), 4 * math.sin(a), .14), (side * 7.6 * math.cos(a), 7.0 * math.sin(a), .1)], .07, vein, hinge)
        wings.append((side, hinge))
    return wings


class Doll:
    def __init__(self):
        self.parts = bubu.build(density=float(os.environ.get('RENDER_FUR', 1)))
        self.root = self.parts['root']
        self.wings = add_wings(self.root)
        self.legs = [item for item in self.root.children if item.name.startswith('leg')]
        self.eyes = [item for item in self.parts['face'].children if item.name.startswith('eye')]
        self.rest = {item.name: (item.location.copy(), item.rotation_euler.copy(), item.scale.copy()) for item in self.legs + self.eyes + [self.root, self.parts['face']]}

    def pose(self, turn=SIDE, lift=0, nose=0, lean=0, steps=None, spread=0, wings=None, blink=False, look=0):
        """`nose` tips the nose up, `steps` is the phase of the walk (0..1), `spread` opens the feet."""
        for item in self.legs + self.eyes + [self.root, self.parts['face']]:
            item.location, item.rotation_euler, item.scale = (value.copy() for value in self.rest[item.name])
        self.root.rotation_euler = Euler((math.radians(-nose), math.radians(lean), math.radians(turn)), 'XYZ')
        self.root.location.z = lift
        self.parts['face'].rotation_euler.z += math.radians(look)
        for item in self.legs:
            side, row = (1 if item.location.x > 0 else -1), round((item.location.y + 4.4) / 6)
            if steps is not None:
                # Three feet move at a time, as real ladybugs do.
                phase = 2 * math.pi * (steps + (.5 if (row + (side > 0)) % 2 else 0))
                item.location.y += 1.9 * math.cos(phase)
                item.location.z += max(0, 1.9 * math.sin(phase))
                item.rotation_euler.x += math.radians(-26 * math.sin(phase))
            if spread:
                item.location.z -= .9 * spread
                item.location.x += side * .5 * spread
                item.rotation_euler.x += math.radians((24 if row == 0 else -26 if row == 2 else 0) * spread)
                item.rotation_euler.y += math.radians(side * 22 * spread)
        for side, hinge in self.wings:
            for part in hinge.children:
                part.hide_render = wings is None
            hinge.rotation_euler = (math.radians(-12), math.radians(-side * (wings or 0)), 0)
        if blink:
            for eye in self.eyes:
                eye.scale.z *= .16


FRAMES = {
    'stand': {}, 'blink': dict(blink=True),
    **{'run%d' % k: dict(steps=k / 6, lift=.35 + .35 * math.cos(4 * math.pi * k / 6), nose=2) for k in range(6)},
    'up': dict(nose=17, spread=1), 'fall': dict(nose=-9, spread=1),
    'glide0': dict(nose=5, spread=.8, wings=42), 'glide1': dict(nose=5, spread=.8, wings=12), 'glide2': dict(nose=5, spread=.8, wings=-16),
    'slide': dict(nose=13, spread=.5, lean=-3), 'joy': dict(nose=10, spread=1, turn=30, blink=True),
    'front': dict(turn=14), 'front-blink': dict(turn=14, blink=True),
}


def main():
    words = rig.arguments()
    first, step = int(words[0]), int(words[1])
    samples = int(words[2]) if len(words) > 2 else 40
    rig.reset()
    doll = Doll()
    rig.camera()
    lights()
    rig.crop(-15, 15, -5, 20)
    bpy.context.scene.render.resolution_percentage = int(words[3]) if len(words) > 3 else 28
    for name in list(FRAMES)[first::step]:
        doll.pose(**FRAMES[name])
        rig.render('tree/' + name, samples)


if __name__ == '__main__':
    main()
