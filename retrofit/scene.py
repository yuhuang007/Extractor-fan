from pathlib import Path
import bpy,json,math
from mathutils import Vector
from math import sin,cos,pi
R=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=.001
s.unit_settings.length_unit='MILLIMETERS'
s.render.engine='BLENDER_WORKBENCH'
s.render.resolution_x=1152
s.render.resolution_y=864
s.render.resolution_percentage=100
sh=s.display.shading
sh.color_type='OBJECT'
sh.light='STUDIO'
sh.show_cavity=True
sh.cavity_type='BOTH'
sh.show_shadows=True
sh.show_specular_highlight=True
s.world=bpy.data.worlds.new('Studio')
s.world.color=(.055,.072,.096)
colors=[(.72,.8,.83),(.43,.65,.73),(.04,.51,.45),(.97,.38,.05),(.05,.065,.085),(.32,.38,.44),(.98,.32,.035),(.87,.78,.56),(.025,.33,.22),(.12,.13,.14),(.9,.17,.03)]
groups={}
for label in ['01 外壳','02 风扇与走线示意','03 电池与开关','04 滤框与盖板','05 检查用 | 默认隐藏','06 滑入式风罩']:
    c=bpy.data.collections.new(label)
    s.collection.children.link(c)
    groups[int(label[:2])]=c
def obj(name,v,f,col,group):
    m=bpy.data.meshes.new(name)
    m.from_pydata(v,[],f)
    m.update()
    o=bpy.data.objects.new(name,m)
    groups[group].objects.link(o)
    o.color=(*col,1)
    if group==5:
        o.hide_set(True)
        o.hide_render=True
    return o
names=['主壳 | 定位柱 D7.7 x 5','蜂窝盖板','抽屉','独立试插件','电机底座 | 孔 D8','拨动开关','拨柄 X5','18650 与支架示意','调压板示意','滤棉','旋转校核 D94']
names[1]='出风盖 | 螺丝面'
names[2]='加固抽屉 | 四边 8 处滤棉卡口'
names[9]='滤棉 | 100 x 100 x 10 mm'
names[0]='主壳 | 一体双轨 | 定位柱 D7.7 x 5'
names+=['进风半罩 | 向上抽出','滑槽试件','导轨试件']
colors+=[(.025,.51,.47),(.2,.6,.6),(.65,.68,.69)]
items=[]
for i,(_,v,f) in enumerate(json.loads((R/'geometry.json').read_text())):
    items.append(obj(names[i],v,f,colors[i],[1,4,4,5,2,3,3,3,3,4,5,6,5,5][i]))
items[10].display_type='WIRE'
def drum(name,x,y,r,z,h,color,group=2):
    v=[(x+r*cos(t*pi/32),y+r*sin(t*pi/32),a) for a in (z,z+h) for t in range(64)]
    f=[(j,(j+1)%64,64+(j+1)%64,64+j) for j in range(64)]
    return obj(name,v,f+[list(reversed(range(64))),list(range(64,128))],color,group)
rotor=bpy.data.objects.new('顺时针 | 从出风面看 | 慢放',None)
groups[2].objects.link(rotor)
rotor.location=(27.1,0,0)
def spin(o):
    o.parent=rotor
    o.location.x=-27.1
    return o
s.frame_end=120
rotor.driver_add('rotation_euler',2).driver.expression='-(frame-1)*2*pi/120'
spin(drum('转子',27.1,0,18.6,9.7,17,(.5,.71,.78)))
drum('定子',27.1,0,15.6,26.7,1,(.045,.065,.08))
for j in range(6):
    a=j*pi/3
    drum('绕组示意',27.1+10*cos(a),10*sin(a),4.2,27.7,1.6,(.85,.26,.07))
drum('轴心',27.1,0,4,27.7,2,(.45,.5,.52))
for j in range(5):
    v=[]
    f=[]
    for k in range(45):
        t=k/44
        r=17+28*sin(t*pi/2)
        w=(.36+.12*sin(t*pi))*(1-.997*t**3)
        for l in range(19):
            u=l/9-1
            a=2*pi*j/5+.55-.81*sin(t*pi/2)**1.6+w*u
            h=19+3*t+u*w*17+2.1*(1-u*u)*(1-t**3)
            v.append((27.1+r*cos(a),r*sin(a),h))
            q=len(v)-1
            if k and l: f.append((q-20,q-1,q,q-19))
    blade=spin(obj('弯叶示意 %d'%(j+1),v,f,(.32,.76,.87),2))
    blade.modifiers.new('Thickness','SOLIDIFY').thickness=1
    for p in blade.data.polygons: p.use_smooth=True
for i,color in enumerate([(.82,.045,.015),(.02,.025,.03)]):
    data=bpy.data.curves.new('Wire','CURVE')
    data.dimensions='3D'
    data.bevel_depth=.72
    line=data.splines.new('POLY')
    line.points.add(5)
    for p,(x,y) in zip(line.points,[(11,-13.5),(-23,-42),(-29,-45),(-43,-45),(-54,-42),(-55,-28)]):
        p.co=(x,y+i*2.2,4.35,1)
    o=bpy.data.objects.new('引线示意',data)
    groups[2].objects.link(o)
    o.color=(*color,1)
cam=bpy.data.objects.new('装配视角',bpy.data.cameras.new('Ortho'))
s.collection.objects.link(cam)
s.camera=cam
cam.data.type='ORTHO'
cam.hide_set(True)
def view(target,offset,width):
    cam.location=Vector(target)+Vector(offset)
    cam.rotation_euler=(-Vector(offset)).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=width
def render(name):
    s.render.filepath=str(R/(name+'.png'))
    bpy.ops.render.render(write_still=True)
def inlet():
    from mathutils import Matrix
    view((10,0,7),(-145,140,-325),282)
    z=Vector((-145,140,-325)).normalized()
    x=Vector((0,-1,0)).cross(z).normalized()
    cam.rotation_euler=Matrix((x,z.cross(x),z)).transposed().to_euler()
inlet()
render('hood')
items[11].hide_render=True
render('rails')
view((10,0,22),(-95,-125,355),256)
render('closed')
items[1].hide_render=True
view((27.1,0,46),(0,-85,325),158)
render('clips')
items[9].hide_render=True
view((10,0,22),(-95,-125,355),256)
render('drawer')
for o in groups[4].objects:
    o.hide_render=True
    o.hide_set(True)
render('open')
view((27.1,0,20),(0,0,320),144)
render('rotor')
s.frame_set(11)
render('rotor30')
s.render.resolution_percentage=50
for i in range(24):
    s.frame_set(i+1)
    render('frames/f%02d'%i)
s.render.resolution_percentage=100
s.frame_set(1)
view((10,0,22),(-95,-125,355),256)
for o in groups[2].objects:
    o.hide_render=True
render('mount')
items[7].hide_render=True
view((-62,-7,14),(65,-28,165),46)
render('switch')
items[7].hide_render=False
view((10,0,22),(-95,-125,355),256)
for o in groups[2].objects:
    o.hide_render=False
for o in [*groups[2].objects,*groups[4].objects]:
    o.hide_render=False
    if not o.parent: o.location.z=45 if o in groups[2].objects[:] else (135 if o==items[1] else 85)
items[11].hide_render=False
items[11].location.z=-52
view((10,0,40),(-70,-240,110),505)
render('exploded')
for o in [*groups[2].objects,*groups[4].objects]:
    o.location.z=0
items[11].location.z=0
for o in groups[4].objects:
    o.hide_set(False)
inlet()
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active
        sp.overlay.show_overlays=False
        sp.shading.color_type='OBJECT'
        sp.shading.show_cavity=True
        sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
        sp.region_3d.view_location=(10,0,7)
        sp.region_3d.view_distance=186
        sp.region_3d.view_perspective='ORTHO'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(R/'Extractor.blend'))
