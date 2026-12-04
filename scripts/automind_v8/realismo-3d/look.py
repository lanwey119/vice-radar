"""Original procedural PBR look for the latch insert; no image files required."""

import math
import bpy
from mathutils import Vector


def _material(name, base, metallic, roughness):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*base, 1)
    m.use_nodes = True
    pbr = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    pbr.inputs['Metallic'].default_value = metallic
    pbr.inputs['Roughness'].default_value = roughness
    pbr.inputs['Base Color'].default_value = (*base, 1)
    return m, pbr


def _node(m, kind, name):
    n = m.node_tree.nodes.new(kind)
    n.label = name
    return n


def _link(m, a, dest):
    m.node_tree.links.new(a, dest)


def _mapping(m, factors):
    g = _node(m, 'ShaderNodeNewGeometry', 'Physical scene units')
    s = _node(m, 'ShaderNodeVectorMath', 'Grain direction')
    s.operation = 'MULTIPLY'
    s.inputs[1].default_value = factors
    _link(m, g.outputs['Position'], s.inputs[0])
    return s.outputs['Vector']


def _noise(m, vector, scale, detail, roughness=0.57):
    n = _node(m, 'ShaderNodeTexNoise', 'Uneven surface')
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail
    n.inputs['Roughness'].default_value = roughness
    _link(m, vector, n.inputs['Vector'])
    return n.outputs['Fac']


def _ramp(m, source, low, high, ends=(0.2, 0.8)):
    r = _node(m, 'ShaderNodeValToRGB', 'Surface range')
    for el, val, pos in zip(r.color_ramp.elements, (low, high), ends):
        rgb = (val, val, val) if isinstance(val, (float, int)) else val
        el.color = (*rgb, 1)
        el.position = pos
    _link(m, source, r.inputs['Fac'])
    return r.outputs['Color']


def _bump(m, source, pbr, distance, strength):
    b = _node(m, 'ShaderNodeBump', 'Micro relief')
    b.inputs['Distance'].default_value = distance
    b.inputs['Strength'].default_value = strength
    _link(m, source, b.inputs['Height'])
    _link(m, b.outputs['Normal'], pbr.inputs['Normal'])


def _metal(name, base, dark, clean, rough_low, rough_high, brush):
    m, p = _material(name, base, 1, (rough_low+rough_high)/2)
    if 'Anisotropic IOR Level' in p.inputs:
        p.inputs['Anisotropic IOR Level'].default_value = 0.17
    patina = _noise(m, _mapping(m, (1, 1, 1)), 104, 3.2)
    _link(m, _ramp(m, patina, dark, clean, (0.22, 0.71)), p.inputs['Base Color'])
    _link(m, _ramp(m, patina, rough_high, rough_low), p.inputs['Roughness'])
    grain = _noise(m, _mapping(m, brush), 250, 1.4)
    _bump(m, grain, p, 0.00010, 0.23)
    return m


def materials():
    """Return six assignable materials. Exposed door wood is grained vertically."""
    brass = _metal('Latch | tarnished yellow brass', (0.53, 0.34, 0.13),
                   (0.16, 0.092, 0.034), (0.73, 0.49, 0.19), .24, .52, (5, 5, .15))
    iron = _metal('Hardware | patinated steel', (.23, .246, .24),
                  (.08, .086, .083), (.35, .39, .39), .31, .56, (.18, 5, 5))
    nickel = _metal('Fasteners | brushed nickel', (.49, .49, .45),
                    (.23, .24, .23), (.63, .65, .61), .19, .40, (4, 4, .45))

    wood, p = _material('Door | warm aged walnut', (.115, .052, .026), 0, .35)
    scale = _mapping(wood, (12, 12, 0.20))
    grain = _noise(wood, scale, 10.7, 3.1)
    _link(wood, _ramp(wood, grain, (.032, .012, .006), (.27, .114, .048), (.26, .76)), p.inputs['Base Color'])
    _link(wood, _ramp(wood, grain, .45, .30), p.inputs['Roughness'])
    _bump(wood, _noise(wood, scale, 39, 2), p, .00070, .29)
    p.inputs['Coat Weight'].default_value = .10
    p.inputs['Coat Roughness'].default_value = .38

    paint, p = _material('Jamb | worn olive gray enamel', (.11, .13, .107), 0, .48)
    co = _mapping(paint, (1, 1, 1))
    wear = _noise(paint, co, 46, 2.8)
    _link(paint, _ramp(paint, wear, (.049, .044, .035), (.14, .154, .127), (.23, .65)), p.inputs['Base Color'])
    _link(paint, _ramp(paint, wear, .59, .39), p.inputs['Roughness'])
    _bump(paint, _noise(paint, co, 780, 1.6), p, .00017, .24)

    dark, p = _material('Room | dusty charcoal blue', (.035, .044, .048), 0, .72)
    mottled = _noise(dark, _mapping(dark, (1, 1, 1)), 13, 2.6)
    _link(dark, _ramp(dark, mottled, (.017, .024, .027), (.052, .06, .062)), p.inputs['Base Color'])
    return dict(brass=brass, iron=iron, wood=wood, paint=paint, dark=dark, nickel=nickel)


def _area(scene, name, xyz, target, energy, color, size, size_y):
    d = bpy.data.lights.new(name, 'AREA')
    d.energy = energy
    d.color = color
    d.shape = 'RECTANGLE'
    d.size = size
    d.size_y = size_y
    o = bpy.data.objects.new(name, d)
    scene.collection.objects.link(o)
    o.location = xyz
    o.rotation_euler = (Vector(target)-o.location).to_track_quat('-Z', 'Y').to_euler()
    return o


def lights(scene):
    """Practical-inspired broad reflections and soft cool lift at a real meter scale."""
    world = bpy.data.worlds.new('Night room | restrained ambient')
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = (.20, .25, .31, 1)
    bg.inputs['Strength'].default_value = .16
    scene.world = world
    hardware = (.31, -.04, 1.20)
    # Aim a broad emitter across the camera axis: a warm specular strip, not a flashlight spot.
    _area(scene, 'Practical | warm grazed key', (-.59, -.95, 1.91), hardware, 84,
          (1, .77, .54), .40, .78)
    _area(scene, 'Hall bounce | cooler soft lift', (.74, -1.05, 1.36), hardware, 41,
          (.67, .79, 1), .64, .75)
    _area(scene, 'Upper edge | restricted neutral', (-.18, -.43, 2.11), hardware, 21,
          (1, .89, .78), .32, .21)
