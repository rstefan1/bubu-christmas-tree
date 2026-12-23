"""Bubu seen from the side, for the climb in the trees.

  blender -b -P poses.py -- <pose> <turn in degrees> [samples] [percent of the size]

The light comes from the upper left and is warm, as the lights of the tree; the right side gets the cool
light of the window, like every ornament of tools/paint.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy

import bubu
import rig

rig.PITCH = math.radians(5)


def lights():
    world = bpy.data.worlds.new('dusk')
    bpy.context.scene.world = world
    world.use_nodes = True
    back = world.node_tree.nodes['Background']
    back.inputs['Color'].default_value = (.62, .60, .72, 1)
    back.inputs['Strength'].default_value = .75
    rig.area('key', (-50, -60, 62), (0, 0, 6), 30, 105000, (1, .88, .72))
    rig.area('window', (70, 10, 40), (0, 0, 6), 40, 60000, (.62, .80, 1))
    rig.area('rim', (-20, 80, 60), (0, 0, 8), 30, 90000, (1, .78, .5))


def stand(parts):
    pass


def leap(parts):
    """In the air: nose up, feet spread."""
    parts['root'].rotation_euler[0] = math.radians(-14)
    for item in parts['root'].children:
        if item.name.startswith('leg'):
            item.rotation_euler[0] += math.radians(-24 if item.location.y > 0 else 20)
            item.location.z -= .7


POSES = {'stand': stand, 'leap': leap}


def main():
    words = rig.arguments()
    pose, turn = words[0], float(words[1])
    samples = int(words[2]) if len(words) > 2 else 64
    rig.reset()
    parts = bubu.build(density=float(os.environ.get('RENDER_FUR', 1)))
    parts['root'].rotation_mode = 'XYZ'
    POSES[pose](parts)
    parts['root'].rotation_euler[2] = math.radians(turn)
    rig.camera()
    lights()
    rig.crop(-13, 13, -3, 17)
    bpy.context.scene.render.resolution_percentage = int(words[3]) if len(words) > 3 else 100
    rig.render('tree/%s-%d' % (pose, turn), samples)


main()
