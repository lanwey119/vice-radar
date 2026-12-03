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
blue=mat('Painted mineral panels',(.037,.062,.067),.65,.15)
black=mat('Carbon',(.012,.017,.020),.48,.2)
steel=mat('Brushed dark bronze',(.23,.14,.12),.36,.62)
metal=mat('Trim',(.27,.29,.26),.31,.66)
floor=mat('Graphite terrazzo',(.072,.067,.057),.33,.22)
amber=mat('Display amber',(1,.24,.028),.34,0,4)
red=mat('Warning',(.7,.055,.014),.31,0,2)
teal=mat('Cold tube',(.22,.62,.75),.36,0,4)
char=mat('Unknown',(.0015,.002,.003),.58,0)
white=mat('Paint labels',(.55,.65,.59),.66,0,.1)
cube('Hall foundation',(0,-2,-.12),(5,9,.20),black)
for i in range(-4,5):
 for j in range(10):
  cube('Tiled hall',(i*.59,-5.7+j*.59,-.009),(.573,.573,.02),floor)
cube('Lift floor',(0,.79,0),(2.24,2.0,.06),floor)
cube('Rear wall',(0,1.9,1.52),(2.4,.15,3.04),blue)
for side in (-1,1):
 cube('Side wall',(side*1.12,.85,1.49),(.13,2.08,3.02),blue)
 cube('Foreground wall',(side*1.83,-.20,1.55),(1.54,.20,3.1),blue)
 cube('Door jamb',(side*1.023,-.32,1.23),(.123,.22,2.46),metal,.024)
 cube('Lift guide',(side*.83,1.78,1.19),(.072,.04,2.32),black,.012)
 for i in range(7):
  cube('Wall panel groove',(side*(1.16+i*.18),-.31,1.64),(.012,.011,2.74),black)
 cube('Inset guide stripe',(side*.994,-.44,1.22),(.028,.014,2.15),red)
cube('Header',(0,-.18,2.73),(5.5,.4,.69),blue,.02)
cube('Upper hall wall',(0,-.12,3.98),(6,.2,1.96),blue)
cube('Upper wall seam',(0,-.27,3.095),(5.9,.05,.033),black)
cube('Pipe',(0,-.34,3.45),(5.6,.089,.11),steel,.026)
cube('Pipe',(0,-.33,3.61),(5.6,.07,.07),black,.015)
cube('Ceiling light',(0,-.39,3.78),(1.2,.11,.08),teal,.015)
cube('Horizontal trim',(0,-.35,2.435),(2.22,.19,.102),metal,.02)
cube('Threshold',(0,-.22,.022),(2.12,.23,.043),metal,.009)
for i in range(7):
 cube('Threshold grille',(0,-.311+i*.025,.044),(1.97,.008,.006),black)
cube('Indicator bezel',(0,-.416,2.73),(.73,.09,.342),metal,.037)
cube('Indicator glass',(0,-.47,2.73),(.653,.046,.265),black,.023)
txt('Floor number','7',(0,-.503,2.742),.247,amber)
txt('Hazard etching','NO   ABRIR',(0,-.392,2.309),.07,white)
cube('Emergency call panel',(1.22,-.327,1.36),(.159,.06,.36),steel,.019)
cube('Call button',(1.22,-.371,1.37),(.047,.024,.044),amber,.009)
cube('Rear lamp',(0,1.716,2.56),(1.4,.11,.050),teal,.010)
for side in (-1,1):
 door=cube('Sliding leaf',(side*.488,-.12,1.217),(.968,.11,2.31),steel,.018)
 for j in range(5):
  x=side*.48+(j-2)*.176
  p=cube('Hairline panel notch',(x,-.184,1.21),(.007,.012,2.23),black,.002)
  p.parent=door
  p.matrix_parent_inverse=door.matrix_world.inverted()
 for f,travel in [(1,0),(48,0),(121,.85),(202,.85),(226,0),(240,0)]:
  key(door,'location',f,(side*(.488+travel),-.12,1.217))
actor=bpy.data.objects.new('Figure rig',None)
S.collection.objects.link(actor)
for n,p,d in [('Head',(0,1.47,1.8),(.096,.079,.12)),('Neck',(0,1.47,1.64),(.064,.061,.084)),('Torso',(0,1.47,1.39),(.20,.115,.30)),('Upper shoulders',(0,1.47,1.53),(.258,.102,.105)),('Left arm',(-.22,1.47,1.18),(.067,.07,.29)),('Right arm',(.22,1.47,1.18),(.067,.07,.29)),('Leg L',(-.09,1.47,.73),(.080,.088,.33)),('Leg R',(.09,1.47,.73),(.080,.088,.33))]:
 orb(n,p,d,char).parent=actor
for f,p in [(1,(1.39,0,0)),(176,(1.39,0,0)),(188,(.33,-.03,0)),(200,(.09,-.19,.02)),(206,(1.4,-.14,0)),(240,(1.4,-.14,0))]:
 key(actor,'location',f,p)
lamp('Ceiling tungsten',(-.5,-2.16,2.9),(0,-.17,1.5),(1,.49,.28),210,2.0)
lamp('Fill from hallway',(1.72,-2.12,1.92),(0,0,1.3),(.45,.65,1),78,1.65)
back=lamp('Cold silhouette backlight',(0,1.69,2.40),(0,-.35,1.07),(.28,.65,1),68,.48)
for f,v in [(1,68),(162,68),(177,26),(186,115),(202,115),(205,4),(211,36),(223,18),(228,68)]:
 back.data.energy=v
 back.data.keyframe_insert(data_path='energy',frame=f)
bpy.ops.object.camera_add()
cam=bpy.context.object
S.camera=cam
cam.data.lens=25
cam.data.clip_end=30
for f,p,target in [(1,(-.13,-4.55,1.61),(0,-.15,1.68)),(48,(-.04,-4.46,1.57),(0,-.15,1.65)),(120,(.08,-4.06,1.54),(0,-.10,1.59)),(180,(.06,-3.82,1.53),(0,.22,1.55)),(198,(.03,-3.72,1.53),(0,.10,1.62)),(210,(-.03,-3.86,1.58),(0,0,1.59)),(240,(-.07,-4.15,1.63),(0,0,1.65))]:
 key(cam,'location',f,p)
 key(cam,'rotation_euler',f,(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler())
if '--still' in sys.argv:
 i=sys.argv.index('--still')
 f=int(sys.argv[i+1]) if len(sys.argv)>i+1 and sys.argv[i+1].isdigit() else 120
 S.frame_set(f)
 S.render.image_settings.file_format='PNG'
 S.render.filepath=f'//proof{f}'
 bpy.ops.render.render(write_still=True)
elif '--save' in sys.argv:
 bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath('//ascensor.blend'))
else:
 S.render.image_settings.file_format='FFMPEG'
 S.render.ffmpeg.format='MPEG4'
 S.render.ffmpeg.codec='H264'
 S.render.ffmpeg.constant_rate_factor='MEDIUM'
 S.render.ffmpeg.audio_codec='NONE'
 S.render.filepath='//silent-hd' if '--hd' in sys.argv else '//silent'
 bpy.ops.render.render(animation=True)
