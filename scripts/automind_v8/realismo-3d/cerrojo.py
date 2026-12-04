import bpy, math, sys, os, importlib
from pathlib import Path
from mathutils import Vector
from types import SimpleNamespace
D=Path(os.environ.get('REAL3D_DIR',Path.cwd())).resolve()
sys.path.insert(0,str(D))
S=bpy.context.scene
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
S.render.engine='CYCLES';S.cycles.device='CPU'
S.cycles.samples=8;S.cycles.use_denoising=False
S.cycles.max_bounces=4;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=2
S.cycles.transmission_bounces=0;S.cycles.transparent_max_bounces=2
if '--eevee' in sys.argv:
    S.render.engine='BLENDER_EEVEE_NEXT'
    S.eevee.taa_render_samples=4
S.render.resolution_x=432;S.render.resolution_y=768;S.render.resolution_percentage=100
S.render.fps=16;S.frame_start=1;S.frame_end=96
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
S.render.image_settings.compression=8
S.view_settings.exposure=-.44
S.render.use_motion_blur=False
def cube(n,p,d,m,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p)
    o=bpy.context.object;o.name=n;o.dimensions=d
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(m)
    if bevel:
        b=o.modifiers.new('Physical micro bevel','BEVEL');b.width=bevel;b.segments=3
        b=o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL');b.keep_sharp=True;b.weight=45
    return o
def cyl(n,p,radius,depth,m,axis='Z'):
    rot={'Z':(0,0,0),'X':(0,math.pi/2,0),'Y':(math.pi/2,0,0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=radius,depth=depth,rotation=rot,location=p)
    o=bpy.context.object;o.name=n;o.data.materials.append(m)
    for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
    b=o.modifiers.new('Machined soft edge','BEVEL');b.width=min(radius*.075,depth*.13);b.segments=3
    b=o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL');b.keep_sharp=True
    return o
def loc_parent(o,p):
    bpy.context.view_layer.update()
    w=o.matrix_world.copy()
    o.parent=p;o.matrix_world=w
def empty(n,p):
    o=bpy.data.objects.new(n,None);S.collection.objects.link(o);o.location=p;return o
def color(n,col,rough=.45,met=0):
    m=bpy.data.materials.new(n);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1)
    p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=met
    return m
def area(n,p,target,power,kelvin,size):
    from colorsys import hsv_to_rgb
    l=bpy.data.lights.new(n,'AREA');l.energy=power;l.color=kelvin;l.size=size
    o=bpy.data.objects.new(n,l);S.collection.objects.link(o);o.location=p
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    return o
if (D/'look.py').is_file():
    import look
    m=look.materials()
else:
    m={k:color(k,c,r,t) for k,c,r,t in [
    ('brass',(.50,.29,.12),.29,.87),('iron',(.15,.16,.17),.43,.78),
    ('wood',(.23,.12,.064),.51,.02),('paint',(.15,.19,.16),.52,0),('dark',(.018,.022,.028),.63,0),('nickel',(.36,.34,.29),.24,.93)]}
door=empty('Door HINGE · at left stile',(-.51,0,0))
for o in [
 cube('Aged solid oak slab',(0,0,1.05),(1.008,.085,2.1),m['wood'],.004),
 cube('Recessed raised panel upper',(-.128,-.045,1.44),(.642,.022,.63),m['wood'],.018),
 cube('Recessed raised panel lower',(-.128,-.046,.52),(.642,.021,.64),m['wood'],.018),
 cube('Vertical oak lock stile',(.375,-.050,1.05),(.247,.032,2.066),m['wood'],.008)
]:loc_parent(o,door)
for x in [-.468,-.447,.185,.210]:
 for z in [.54,1.45]:
    loc_parent(cube('Millwork trim',(x,-.062,z),(.011,.013,.686),m['wood'],.003),door)
for z in [1.08,1.11,1.79,1.81,.18,.20,.88,.90]:
    loc_parent(cube('Raised panel edge',(-.128,-.06,z),(.653,.016,.009),m['wood'],.003),door)
cube('Wall left',(-1.5,.04,1.25),(1.8,.29,2.5),m['paint'],.009)
cube('Wall right',(1.37,.11,1.25),(1.54,.37,2.5),m['paint'],.006)
cube('Door outer jamb',(.564,.01,1.07),(.086,.192,2.14),m['paint'],.004)
cube('Right stepped architrave',(.636,-.127,1.07),(.086,.055,2.14),m['paint'],.007)
cube('Casing small bevel',(.596,-.148,1.07),(.023,.026,2.14),m['paint'],.005)
cube('Inset weather seal',(.507,.007,1.07),(.009,.051,2.14),m['dark'],.002)
cube('Far hall floor',(0,.79,-.062),(2.3,1.9,.12),m['dark'],.008)
cube('Far hall wall',(0,1.29,1.30),(2.8,.13,2.75),m['paint'],.008)
cube('Far hall wall return',(.63,.78,1.30),(.10,1.16,2.75),m['paint'],.008)
cube('Far doorway side strip',(.54,1.21,1.30),(.075,.052,2.2),m['wood'],.007)
cube('Far hall floor trim',(0,1.16,.145),(2,.04,.16),m['dark'],.008)
c=SimpleNamespace(scene=S,door=door,mat=m,cube=cube,cyl=cyl)
if (D/'geometry.py').is_file():
    import geometry
    parts=geometry.build(c)
else:
    moving=empty('Bolt slide',(.28,-.076,1.19))
    loc_parent(cyl('Brass bolt',(.36,-.087,1.19),.013,.29,m['brass'],'X'),moving)
    pp=cube('Metal back plate',(.31,-.069,1.19),(.285,.020,.082),m['brass'],.007)
    parts={'bolt':moving,'knob':None,'door_parts':[moving,pp]}
for o in parts['door_parts']:
    o.location.y-=.020
    loc_parent(o,door)
for o in parts.get('strike_parts',[]):
    o.location.y-=.025
c.bolt=parts['bolt'];c.knob=parts.get('knob')
bpy.ops.object.camera_add(location=(.19,-1.23,1.33))
c.cam=bpy.context.object;S.camera=c.cam
if (D/'look.py').is_file():look.lights(S)
else:
    if S.world is None:S.world=bpy.data.worlds.new('World')
    S.world.use_nodes=True;S.world.node_tree.nodes.get('Background').inputs[1].default_value=.06
    area('Warm reflection key',(-.45,-1.1,1.9),(.33,-.04,1.20),67,(1,.69,.45),.70)
    area('Cool foreground return',(.64,-1.22,1.66),(.3,-.08,1.18),26,(.55,.70,1),.85)
    area('Low far practical',(.28,.65,1.28),(.44,-.01,1.19),20,(.80,.93,1),.36)
for o in S.objects:
    if o.type=='LIGHT' and 'cooler' in o.name:
        o.data.energy*=.68
    if o.type=='LIGHT' and 'warm' in o.name:
        o.data.energy*=.78
practical=color('Far corridor | tungsten practical',(.28,.071,.016),.63,0)
pbr=practical.node_tree.nodes.get('Principled BSDF')
pbr.inputs['Emission Color'].default_value=(1,.38,.085,1)
pbr.inputs['Emission Strength'].default_value=1.2
cube('Vertical warm reveal beyond gap',(.407,.74,1.31),(.051,.020,.86),practical,.004)
area('Raking light in far hall',(.525,.52,1.65),(.44,.19,1.16),12,(1,.57,.30),.22)
if (D/'motion.py').is_file():
    import motion
    motion.configure(c)
    c.cam.data.lens=38
else:
    c.cam.data.lens=48;c.cam.data.sensor_fit='VERTICAL'
    t=Vector((.35,-.061,1.19))
    c.cam.rotation_euler=(t-Vector(c.cam.location)).to_track_quat('-Z','Y').to_euler()
    dx=c.bolt.location.x
    for f,x in ((1,dx),(32,dx),(53,dx-.080),(96,dx-.080)):
        c.bolt.location.x=x;c.bolt.keyframe_insert(data_path='location',frame=f)
    for f,r in ((1,0),(60,0),(96,-.16)):
        door.rotation_euler.z=r;door.keyframe_insert(data_path='rotation_euler',frame=f)
if '--frame' in sys.argv:
    i=sys.argv.index('--frame');f=int(sys.argv[i+1])
    if '--full' in sys.argv:S.render.resolution_x=720;S.render.resolution_y=1280;S.cycles.samples=38
    S.frame_set(f);S.render.filepath=str(D/(f'eevee-{f}.png' if '--eevee' in sys.argv else f'prueba-{f}.png'))
    bpy.ops.render.render(write_still=True)
elif '--save' in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=str(D/'cerrojo.blend'))
else:
    S.render.filepath=str(D/'frames'/'cerrojo-')
    bpy.ops.render.render(animation=True)
