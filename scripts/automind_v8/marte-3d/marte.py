import bpy, math, sys, random
from mathutils import Vector
from mathutils.noise import fractal
random.seed(8721)
S=bpy.context.scene
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
S.render.engine='BLENDER_WORKBENCH'
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
S.render.film_transparent=True
S.render.resolution_x=720;S.render.resolution_y=1280
S.render.resolution_percentage=100
S.frame_start=1;S.frame_end=192;S.render.fps=16
d=S.display.shading
d.light='STUDIO';d.studio_light='paint.sl';d.color_type='MATERIAL'
d.show_shadows=True;d.shadow_intensity=.62;d.show_cavity=True;d.cavity_type='BOTH'
d.cavity_ridge_factor=1.5;d.cavity_valley_factor=1.24;d.curvature_ridge_factor=1.15;d.curvature_valley_factor=1.25
d.show_specular_highlight=True;S.display.render_aa='FXAA'
S.view_settings.view_transform='AgX'
def mat(n,rgb):
 m=bpy.data.materials.new(n);m.diffuse_color=(*rgb,1);return m
palette=[mat('Sediment '+str(i),c) for i,c in enumerate([(.174,.057,.032),(.24,.083,.045),(.302,.128,.066),(.36,.17,.086),(.41,.21,.128),(.26,.108,.068),(.325,.142,.08),(.20,.078,.045)])]
def height(x,y):
 n=fractal(Vector((x*.135,y*.15,.38)),.82,2.1,4)
 ridge=1.4*math.exp(-((y-11)/4.3)**2)*(.50+.5*math.sin(x*.31+.9)**2)
 butte=3.0*math.exp(-(((x+4.9)/3.3)**2+((y-17.3)/2.3)**2))
 east=2.2*math.exp(-(((x-8.7)/6)**2+((y-22.0)/4)**2))
 floor=.32*math.sin(y*.19+x*.19)
 return .92*n+ridge+butte+east+floor-.12
nx,ny=146,169
vv=[(-26+i*.366,-10+j*.33,height(-26+i*.366,-10+j*.33)) for j in range(ny) for i in range(nx)]
faces=[]
for j in range(ny-1):
 for i in range(nx-1):
  a=j*nx+i;faces.extend([(a,a+1,a+nx+1),(a,a+nx+1,a+nx)] if (i+j)%2==0 else [(a,a+1,a+nx),(a+1,a+nx+1,a+nx)])
m=bpy.data.meshes.new('Eroded dunes');m.from_pydata(vv,[],faces);m.update()
o=bpy.data.objects.new('Original procedural terrain',m);S.collection.objects.link(o)
for a in palette:m.materials.append(a)
for p in m.polygons:
 x,y,z=p.center
 n=fractal(Vector((x*.24,y*.2,z*.81)),.8,2.0,2)
 p.material_index=max(0,min(7,int(3.2+2.7*n+2.3*math.sin(z*1.3))))
 p.use_smooth=True
for i in range(120):
 x=random.uniform(-15,15);y=random.uniform(-5,21)
 if abs(x-.45)<1 and -3<y<7: continue
 size=random.uniform(.07,.53) if i<108 else random.uniform(.43,1.3)
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(x,y,height(x,y)+size*.19))
 r=bpy.context.object;r.name='Basalt boulder'
 for q in r.data.vertices:q.co*=random.uniform(.76,1.20)
 r.scale=(size*random.uniform(.9,1.65),size*random.uniform(.7,1.1),size*random.uniform(.32,.68))
 r.rotation_euler.z=random.uniform(0,6.3);r.data.materials.append(random.choice(palette[:5]))
bpy.ops.object.camera_add(); cam=bpy.context.object;S.camera=cam;cam.data.lens=25
for f,p,t in [(1,(-2.05,-6.53,2.15),(-.34,13,1.63)),(80,(-.84,-4.88,2.02),(.12,15,1.63)),(156,(.38,-3.05,1.94),(1.54,16,1.58)),(192,(.93,-2.62,1.89),(2.24,17,1.59))]:
 cam.location=p;cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
 cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_euler',frame=f)
if '--proof' in sys.argv:
 S.frame_set(100);S.render.filepath='//marte-proof.png';bpy.ops.render.render(write_still=True)
else:
 S.render.filepath='//frames/rock-';bpy.ops.render.render(animation=True)
