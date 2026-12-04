import bpy, math, sys
from mathutils import Vector
S=bpy.context.scene
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
C='--cycles' in sys.argv
S.render.engine='CYCLES' if C else 'BLENDER_EEVEE_NEXT'
if C:
 S.cycles.samples=6
 S.cycles.use_denoising=False
S.render.resolution_x=360
S.render.resolution_y=640
if '--hd' in sys.argv:
 S.render.resolution_x=720
 S.render.resolution_y=1280
S.render.resolution_percentage=100
S.render.fps=24
S.frame_start=1
S.frame_end=240
S.view_settings.view_transform='AgX'
S.world.color=(0.16,0.16,0.16)
if '--fast' in sys.argv:
 S.render.engine='BLENDER_WORKBENCH'
 d=S.display.shading
 d.light='STUDIO'
 d.studio_light='paint.sl'
 d.color_type='MATERIAL'
 d.show_shadows=True
 d.show_cavity=True
 d.cavity_type='BOTH'
 d.show_specular_highlight=True
 d.background_type='WORLD'
 S.display.render_aa='FXAA'
def mat(n,c,rough=.45,met=0,emit=0):
 m=bpy.data.materials.new(n)
 m.diffuse_color=(*c,1)
 m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*c,1)
 p.inputs['Roughness'].default_value=rough
 p.inputs['Metallic'].default_value=met
 p.inputs['Emission Color'].default_value=(*c,1)
 p.inputs['Emission Strength'].default_value=emit
 return m
def cube(n,p,d,m,b=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p)
 o=bpy.context.object
 o.name=n
 o.dimensions=d
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.data.materials.append(m)
 if b:
  B=o.modifiers.new('Machined edges','BEVEL')
  B.width=b
  B.segments=2
 return o
def orb(n,p,d,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,location=p)
 o=bpy.context.object
 o.name=n
 o.scale=d
 o.data.materials.append(m)
 return o
def txt(n,t,p,size,m):
 bpy.ops.object.text_add(location=p,rotation=(math.pi/2,0,0))
 o=bpy.context.object
 o.name=n
 o.data.body=t
 o.data.align_x='CENTER'
 o.data.align_y='CENTER'
 o.data.size=size
 o.data.materials.append(m)
 return o
def key(o,prop,f,v):
 setattr(o,prop,v)
 o.keyframe_insert(data_path=prop,frame=f)
def lamp(n,p,to,c,power,size):
 d=bpy.data.lights.new(n,'AREA')
 d.energy=power
 d.color=c
 d.size=size
 o=bpy.data.objects.new(n,d)
 S.collection.objects.link(o)
 o.location=p
 o.rotation_euler=(Vector(to)-o.location).to_track_quat('-Z','Y').to_euler()
 return o
S.render.resolution_x=720;S.render.resolution_y=1280;S.render.fps=24;S.frame_end=288
S.display.shading.shadow_intensity=.55
S.display.shading.cavity_ridge_factor=1.48
S.display.shading.cavity_valley_factor=1.16
amber=mat('Yellow raincoat',(.76,.38,.068))
warm=mat('Old green tile',(.082,.18,.16))
lines=mat('Tile grout',(.028,.065,.060))
cold=mat('Silvered reflected room',(.117,.209,.258))
trim=mat('Oxidized brass',(.43,.29,.12))
smoke=mat('Matte gray',(.108,.083,.093))
edge=mat('Edge',(.064,.091,.102))
boots=mat('Rubber boots',(.033,.037,.046))
face=mat('Copper skin',(.54,.234,.119))
hoodinner=mat('Shadow under hood',(.29,.11,.050))
darkcoat=mat('Impossible reflection',(.020,.036,.048))
bright=mat('Saturated cyan rim',(.30,.69,.74))
white=mat('Snowy print',(.82,.83,.76))
gray=mat('Dark reflective inner floor',(.078,.132,.170))
cube('Ground foundation',(0,-.8,-.12),(5.5,4.0,.22),lines)
for i in range(-9,10):
 for j in range(10):
  x=i*.34;y=-3.0+j*.34
  cube('Worn floor tile',(x,y,-.005),(.327,.327,.023),warm if (i+j)%3 else smoke)
cube('Left wall',(-1.95,.20,1.56),(2.32,.19,3.16),lines)
for i in range(8):
 for j in range(11):
  cube('Glazed tile',(-2.87+i*.279,.087,.138+j*.276),(.267,.028,.263),warm if (i+3*j)%7 else smoke,.006)
cube('Wall gap behind protagonist',(-.50,.138,1.51),(.61,.15,3.04),lines)
for i in range(2):
 for j in range(11):cube('Tile behind protagonist',(-.63+.27*i,.047,.14+.273*j),(.255,.026,.26),warm if (i+j)%6 else smoke,.006)
cube('Dark ceiling strip',(0,.154,3.18),(5.5,.20,.63),lines)
cube('Right wall',(1.98,.20,1.55),(1.54,.18,3.1),lines)
cube('Header',(.60,.17,2.88),(1.7,.18,.6),warm)
cube('Base',(.60,.17,.12),(1.7,.19,.25),lines)
cube('Mirror backing',(.61,1.10,1.44),(1.53,.09,2.38),cold)
for z in [.48,.91,1.34,1.77,2.2]:
 cube('Reflection tile line',(.61,1.043,z),(1.5,.018,.012),gray)
cube('Reflection floor',(.61,.65,.245),(1.50,1.19,.07),gray)
cube('Reflection ceiling',(.61,.56,2.602),(1.52,1.2,.09),gray)
for i in [-1,1]:
 x=.61+i*.78
 cube('Mirror stiles',(x,-.013,1.45),(.12,.25,2.45),trim,.026)
 cube('Mirror inner rim',(x-i*.06,-.154,1.45),(.032,.04,2.31),bright,.008)
for z in [.235,2.666]:
 cube('Mirror rim',(.61,-.015,z),(1.66,.25,.123),trim,.027)
 cube('Rim bright bar',(.61,-.153,z),(1.53,.026,.031),bright,.007)
def sliver(n,vv):
 m=bpy.data.meshes.new(n);m.from_pydata(vv,[],[(0,1,2,3)]);m.update()
 o=bpy.data.objects.new(n,m);S.collection.objects.link(o);o.data.materials.append(bright)
sliver('Light streak reflected in glass',[(.88,-.14,2.52),(.93,-.14,2.52),(.63,-.14,1.97),(.60,-.14,1.97)])
sliver('Lower glass streak',[(1.28,-.14,1.47),(1.30,-.14,1.47),(1.07,-.14,1.14),(1.05,-.14,1.14)])
for x,z in [(-1.45,2.48),(-1.45,2.31)]:
 cube('Ceramic switch',(x,.032,z),(.20,.15,.13),trim,.022)
cube('Light trough',(-.74,-.08,2.77),(.91,.18,.107),trim,.028)
cube('Bulb cover',(-.74,-.191,2.749),(.68,.09,.078),white,.023)
for z in [.52,.75,.98,1.21,1.44,1.67,1.9,2.13,2.36]:
 cube('Right wall seams',(1.51,.091,z),(.38,.022,.012),smoke)
def empty(n,p=(0,0,0),parent=None):
 o=bpy.data.objects.new(n,None);S.collection.objects.link(o);o.parent=parent;o.location=p;return o
def part(parent,n,p,d,m):
 o=orb(n,p,d,m);o.parent=parent
 for q in o.data.polygons:q.use_smooth=True
 return o
def puppet(name,coat,skin):
 o=empty(name)
 part(o,'coat torso',(0,0,1.29),(.233,.133,.326),coat)
 part(o,'hood',(0,.016,1.72),(.170,.148,.207),coat)
 part(o,'face',(0,-.102,1.72),(.119,.067,.137),skin)
 for x in [-.043,.043]:
  part(o,'eyes',(x,-.160,1.743),(.016,.006,.014),boots)
 for x in [-.09,.09]:
  part(o,'trouser leg',(x,0,.615),(.094,.082,.320),edge)
  part(o,'boot',(x,-.039,.306),(.105,.148,.075),boots)
 arms=[]
 for side in (-1,1):
  a=empty('Shoulder',(side*.245,0,1.45),o)
  part(a,'sleeve',(0,0,-.171),(.076,.070,.213),coat)
  part(a,'hand',(0,-.012,-.366),(.055,.041,.067),skin)
  arms.append(a)
 return o,arms
R,ra=puppet('Protagonist in real room',amber,face)
G,ga=puppet('Reflection behind mirror',amber,face)
D,da=puppet('Double in real room',darkcoat,edge)
def move(o,poses):
 for f,x,y,z in poses:key(o,'location',f,(x,y,z))
def rotate_arm(a, poses):
 for f,y,x in poses:key(a,'rotation_euler',f,(math.radians(x),math.radians(y),0))
move(R,[(1,-.82,-.324,-.24),(101,-.82,-.324,-.24),(164,-.97,-.46,-.24),(207,-.86,-.42,-.24),(216,-.86,-.42,-.24),(219,-3.8,0,-.24),(288,-3.8,0,-.24)])
move(G,[(1,.61,.46,0),(118,.61,.46,0),(180,.60,.24,0),(214,.60,.17,0),(223,.61,.51,0),(252,.58,.095,0),(288,.56,.056,0)])
move(D,[(1,-3.8,0,-.24),(216,-3.8,0,-.24),(219,-.86,-.42,-.24),(239,-.78,-.52,-.24),(288,-.83,-.69,-.24)])
rotate_arm(ra[1],[(1,12,10),(28,-103,8),(47,-107,10),(76,1,1),(102,2,1),(160,-10,5),(203,-35,31),(216,-43,32)])
rotate_arm(ga[0],[(1,-12,10),(28,103,8),(47,107,10),(76,1,1),(100,-2,1),(125,111,12),(153,116,31),(173,120,54),(205,118,76),(211,122,87),(216,120,81),(223,1,2),(251,91,36),(288,98,39)])
rotate_arm(ga[1],[(1,2,3),(211,1,3),(223,2,3),(245,-85,41),(270,-98,47),(288,-96,45)])
rotate_arm(da[1],[(1,0,0),(219,0,0),(256,-22,2),(288,-8,0)])
for f,a,b in [(1,13,-13),(75,15,-16),(170,22,-14),(213,17,-20),(227,18,-16),(288,11,-11)]:
 key(R,'rotation_euler',f,(0,0,math.radians(a)));key(G,'rotation_euler',f,(0,0,math.radians(b)))
bpy.ops.object.camera_add();cam=bpy.context.object;S.camera=cam;cam.data.lens=30
for f,p,t in [(1,(.03,-4.41,1.56),(.01,.12,1.50)),(87,(.16,-4.17,1.59),(.04,.12,1.50)),(161,(.09,-3.97,1.56),(.07,.12,1.51)),(215,(.10,-3.83,1.55),(.12,.12,1.51)),(245,(.06,-3.97,1.57),(.01,.16,1.56)),(288,(.04,-3.91,1.59),(-.009,.15,1.57))]:
 key(cam,'location',f,p);key(cam,'rotation_euler',f,(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler())
if '--proof' in sys.argv:
 S.render.resolution_percentage=60;S.render.image_settings.file_format='PNG'
 for fr in (32,140,207,265):
  S.frame_set(fr);S.render.filepath=f'//prueba-{fr}.png';bpy.ops.render.render(write_still=True)
else:
 S.render.image_settings.file_format='FFMPEG';S.render.ffmpeg.format='MPEG4';S.render.ffmpeg.codec='H264';S.render.ffmpeg.constant_rate_factor='MEDIUM';S.render.ffmpeg.audio_codec='NONE'
 S.render.filepath='//espejo-v2';bpy.ops.render.render(animation=True)
