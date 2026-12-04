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
S.frame_end=480
S.eevee.taa_render_samples=4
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
S.render.resolution_x=720
S.render.resolution_y=1280
S.render.fps=24
S.frame_end=480
S.eevee.taa_render_samples=4
blue=mat('Green mineral paint',(.053,.102,.107),.62)
shadow=mat('Cold painted trim',(.028,.039,.043),.55)
concrete=mat('Polished concrete',(.097,.107,.116),.36,.26)
black=mat('Dark rubber',(.011,.013,.017),.58)
yellow=mat('Aged ivory bakelite',(.57,.39,.2),.36)
ivory=mat('Receiver enamel',(.75,.55,.31),.30)
display=mat('Screen lit red',(.9,.06,.021),.34,0,4)
light=mat('Door light',(.18,.67,.67),.36,0,3)
silver=mat('Copper wire',(.47,.17,.07),.36,.45)
tone=mat('Silhouette',(.002,.004,.006),.58)
cube('Wall left',(-1.85,.02,1.52),(2.65,.18,3.04),blue)
cube('Wall right',(1.83,.02,1.52),(2.65,.18,3.04),blue)
cube('Hall header',(0,.03,2.77),(1.2,.25,.57),blue)
cube('Hall ceiling',(0,-.8,3.15),(6,2.35,.2),shadow)
cube('Interior floor',(0,-2,-.08),(6,7,.16),concrete)
cube('Interior right return',(1.44,.95,1.46),(.15,2.2,3.1),shadow)
cube('Interior left return',(-1.2,.95,1.46),(.15,2.2,3.1),shadow)
cube('Dark room back',(0,2.03,1.44),(2.6,.15,3.0),shadow)
cube('Far luminous sill',(0,1.83,1.62),(.53,.07,2.11),light,.025)
cube('Far screen black over light',(0,1.76,1.62),(.46,.065,2.03),black,.021)
for i in range(-5,6):
 for j in range(13):
  cube('Floor tile',(i*.57,-3.1+j*.56,.006),(.555,.545,.012),concrete)
for i in range(1,10):
 cube('Wall score',(-2+i*.11,-.086,1.52),(.008,.009,3),shadow)
for side in [-1,1]:
 cube('Door jamb',(side*.56,-.11,1.27),(.089,.12,2.52),yellow,.018)
 cube('Baseboard',(side*1.86,-.1,.12),(2.40,.1,.19),shadow,.011)
cube('Header strip',(0,-.10,2.49),(1.2,.17,.108),ivory,.015)
cube('Intercom backing',(-.96,-.131,1.60),(.52,.145,.84),black,.047)
cube('Intercom shell',(-.965,-.221,1.60),(.476,.125,.79),yellow,.055)
cube('Screen',(-.965,-.293,1.838),(.36,.03,.20),black,.02)
screen=txt('Caller ID','CASA',(-.965,-.315,1.827),.115,display)
for i in range(6):
 cube('Speaker slots',(-.899+i*.033,-.296,1.416),(.016,.01,.068),black,.003)
for y in [1.32,1.51]:
 cube('Button',(-.865,-.302,y),(.072,.037,.036),shadow,.009)
receiver=bpy.data.objects.new('Handset rig',None);S.collection.objects.link(receiver)
for n,p,d in [('Grip',(-1.104,-.331,1.54),(.09,.105,.29)),('Speaker',(-1.104,-.350,1.682),(.128,.148,.113)),('Mouthpiece',(-1.104,-.35,1.39),(.129,.143,.105))]:
 cube(n,p,d,ivory,.032).parent=receiver
def wire(n,points,r,m):
 c=bpy.data.curves.new(n,'CURVE'); c.dimensions='3D'; c.bevel_depth=r;c.resolution_u=18
 s=c.splines.new('BEZIER');s.bezier_points.add(len(points)-1)
 for o,p in zip(s.bezier_points,points):o.co=p;o.handle_left_type='AUTO';o.handle_right_type='AUTO'
 o=bpy.data.objects.new(n,c);S.collection.objects.link(o);o.data.materials.append(m);return o
wire('Disconnected wall wire',[(-1.047,-.262,1.21),(-1.041,-.339,1.11),(-.913,-.368,1.026),(-.874,-.370,.958)],.016,black)
wire('Copper exposed wall',[(-.874,-.370,.958),(-.851,-.381,.929)],.006,silver)
wire('Disconnected receiver wire',[(-1.103,-.376,1.35),(-1.14,-.477,1.17),(-1.092,-.421,1.03),(-1.00,-.413,.948)],.014,black).parent=receiver
wire('Copper exposed phone',[(-1.00,-.413,.948),(-.974,-.414,.932)],.006,silver).parent=receiver
door=bpy.data.objects.new('Hinge',None);S.collection.objects.link(door);door.location=(.51,.045,0)
cube('Door',(-.51,0,1.218),(1.012,.07,2.43),blue,.022).parent=door
cube('Door window',(-.54,-.043,1.69),(.46,.026,.64),black,.016).parent=door
for i in range(8):
 cube('Wire safety glass',(-.735+i*.052,-.057,1.69),(.006,.007,.60),silver).parent=door
cube('Handle',(-.88,-.096,1.12),(.19,.084,.051),ivory,.016).parent=door
for fr,angle in [(1,0),(298,0),(342,-.14),(392,-.40),(437,-.60),(454,-1.23),(480,-1.26)]:
 key(door,'rotation_euler',fr,(0,0,angle))
for fr,p in [(1,(0,0,0)),(102,(0,0,0)),(124,(-.09,-.08,.04)),(236,(-.09,-.08,.04)),(270,(-.10,-.04,.015)),(480,(-.10,-.04,.015))]:
 key(receiver,'location',fr,p)
for fr,z in [(1,0),(102,0),(126,.12),(237,.12),(270,-.03),(480,-.03)]:
 key(receiver,'rotation_euler',fr,(0,.02,z))
actor=bpy.data.objects.new('Late figure rig',None);S.collection.objects.link(actor)
for n,p,d in [('Head',(0,0,1.80),(.10,.096,.144)),('Torso',(0,0,1.37),(.20,.112,.36)),('Shoulders',(0,0,1.54),(.27,.118,.10)),('Arm L',(-.241,0,1.19),(.072,.066,.30)),('Arm R',(.241,0,1.19),(.072,.066,.30)),('Leg L',(-.095,0,.7),(.07,.08,.37)),('Leg R',(.095,0,.7),(.07,.08,.37))]:
 orb(n,p,d,tone).parent=actor
for fr,p in [(1,(1.26,1.55,0)),(360,(1.26,1.55,0)),(402,(-.29,1.53,0)),(445,(-.29,.43,0)),(461,(-.30,-.11,0)),(480,(-.30,-.14,0))]:
 key(actor,'location',fr,p)
warm=lamp('Dim practical',(-1.69,-1.47,2.48),(-.8,-.04,1.57),(1,.57,.30),140,1.4)
lamp('Entryway bounce',(.70,-2.61,1.9),(-.56,-.06,1.55),(.41,.70,1),90,1.40)
lamp('Room back light',(0,1.89,2.55),(0,-.45,1.1),(.29,.85,1),187,.79)
for fr,e in [(1,140),(274,140),(280,63),(282,164),(312,127),(355,127),(367,60),(378,118),(441,125),(455,32),(462,88)]:
 warm.data.energy=e;warm.data.keyframe_insert(data_path='energy',frame=fr)
bpy.ops.object.camera_add()
cam=bpy.context.object;S.camera=cam;cam.data.lens=25
for fr,v in [(1,38),(77,36),(133,29),(225,29),(272,28),(302,28),(360,26),(480,27)]:
 cam.data.lens=v;cam.data.keyframe_insert(data_path='lens',frame=fr)
for fr,p,tgt in [(1,(-.98,-2.00,1.63),(-.96,-.13,1.78)),(78,(-.96,-1.79,1.62),(-.95,-.16,1.76)),(133,(-.92,-1.52,1.59),(-.96,-.18,1.62)),(224,(-.90,-1.44,1.52),(-.96,-.16,1.56)),(265,(-.92,-1.48,1.29),(-.95,-.17,1.27)),(295,(-.92,-1.44,1.21),(-.94,-.19,1.17)),(337,(-.82,-1.70,1.35),(-.57,-.03,1.43)),(389,(-.71,-2.01,1.51),(-.32,.11,1.53)),(445,(-.41,-2.10,1.58),(-.17,.29,1.55)),(480,(-.46,-2.00,1.54),(-.18,.21,1.56))]:
 key(cam,'location',fr,p);key(cam,'rotation_euler',fr,(Vector(tgt)-Vector(p)).to_track_quat('-Z','Y').to_euler())
S.render.image_settings.file_format='FFMPEG';S.render.ffmpeg.format='MPEG4';S.render.ffmpeg.codec='H264';S.render.ffmpeg.constant_rate_factor='MEDIUM';S.render.ffmpeg.audio_codec='NONE'
S.render.filepath='//telefonillo-base' if '--fast' in sys.argv else '//telefonillo-cine'
if '--proof' in sys.argv:
 S.render.image_settings.file_format='PNG'
 S.render.resolution_percentage=60
 for fr in (1,275,445,475):
  S.frame_set(fr);S.render.filepath=f'//nuevo-{fr}.png';bpy.ops.render.render(write_still=True)
else:
 bpy.ops.render.render(animation=True)
