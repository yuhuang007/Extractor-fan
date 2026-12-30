import bpy,json,math,sys
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=.001
s.unit_settings.length_unit='MILLIMETERS'
s.render.engine='BLENDER_WORKBENCH'
s.render.resolution_x=1280
s.render.resolution_y=800
s.render.resolution_percentage=100
s.render.fps=12
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.world=bpy.data.worlds.new('Studio')
s.world.color=(.042,.061,.083)
sh=s.display.shading
sh.color_type='OBJECT'
sh.light='STUDIO'
sh.show_shadows=True
sh.show_cavity=True
sh.cavity_type='BOTH'
sh.show_specular_highlight=True
s.view_settings.view_transform='Standard'
s.view_settings.exposure=.85
groups={}
labels=dict(seal='16 出风密封棉',hood='15 可拆半罩',case='01 主壳',deck='02 风扇座',lid='03 背盖',filter='04 抽屉',shelf='05 双板托架',
            fan='06 风机示意',battery='07 电池仓示意',charge='08 充电板',boost='09 调压板',
            switch='10 开关',cotton='11 滤棉',nuts='12 热嵌六角螺母',screws='13 M2.5x6',test='14 试片')
for g,label in labels.items():
    col=bpy.data.collections.new(label)
    s.collection.children.link(col)
    groups[g]=col
for name,col,g,v,f in json.loads((R/'parts.json').read_text()):
    m=bpy.data.meshes.new(name)
    m.from_pydata(v,[],f)
    m.update()
    o=bpy.data.objects.new(name,m)
    groups[g].objects.link(o)
    o.color=(*[(int(col[i:i+2],16)/255)**2.2 for i in (0,2,4)],1)
    if g=='test':
        o.hide_set(True)
        o.hide_render=True
cam=bpy.data.objects.new('装配相机',bpy.data.cameras.new('Assembly'))
s.collection.objects.link(cam)
s.camera=cam
cam.data.type='ORTHO'
cam.data.clip_end=2000
cam.hide_set(True)
s.frame_start=1
s.frame_end=396
def key(t,center,angle,width,az=.56):
    normal=Vector((math.sin(az)*math.sin(angle),-math.cos(az)*math.sin(angle),math.cos(angle)))
    cam.location=Vector(center)+normal*650
    cam.rotation_euler=(angle,0,az)
    cam.data.ortho_scale=width
    for prop in ['location','rotation_euler']:cam.keyframe_insert(prop,frame=t)
    cam.data.keyframe_insert('ortho_scale',frame=t)
for t in (1,14):key(t,(12,-7,9),2.7,304,-.46)
key(35,(12,-7,12),1.57,282,-1.22)
key(57,(12,-7,25),.43,280,.26)
key(74,(49,-10,40),.13,166,.08)
for t in (110,158):key(t,(15,-26,124),1.12,768)
for t in (182,210):key(t,(12,-14,88),.89,490)
for t in (234,264):key(t,(14,-7,30),.53,276)
key(281,(56,-10,40),.12,170,.05)
key(312,(12,-7,25),.55,284,.82)
key(333,(12,-7,25),1.58,310,1.27)
for t in (355,373):key(t,(12,-40,8),2.94,368,.05)
key(391,(12,-7,9),2.7,304,-.46)
key(396,(12,-7,9),2.7,304,-.46)
def move(g,keys):
    for o in groups[g].objects:
        for t,pos in keys:
            o.location=pos
            o.keyframe_insert('location',frame=t)
zero=(0,0,0)
for g,start,end,h,back in [('screws',76,104,235,277),('lid',79,111,201,261),
                           ('boost',85,113,145,240),('charge',85,113,145,240),
                           ('shelf',88,115,112,221),('battery',96,118,58,178),
                           ('fan',86,114,109,218),('seal',86,114,109,218),('deck',93,117,52,194)]:
    move(g,[(start,zero),(end,(0,0,h)),(158,(0,0,h)),(back-14,(0,0,h)),(back,zero)])
move('switch',[(96,zero),(101,(-6,0,0)),(121,(-6,0,68)),(178,(-6,0,68)),(188,(-6,0,0)),(194,zero)])
move('filter',[(79,zero),(107,(0,-113,0)),(191,(0,-113,0)),(211,zero)])
move('cotton',[(79,zero),(107,(0,-113,0)),(121,(0,-113,55)),(158,(0,-113,55)),(190,(0,-113,0)),(191,(0,-113,0)),(211,zero)])
move('hood',[(82,zero),(110,(0,-69,0)),(124,(0,-69,-51)),(158,(0,-69,-51)),(177,(0,-69,0)),(194,zero),
             (344,zero),(363,(0,-69,0)),(372,(0,-69,0)),(390,zero)])
for t,label in [(1,'进风面'),(35,'侧排'),(57,'背面'),(74,'维护孔'),(130,'爆炸图'),(160,'装配'),(235,'双板'),(312,'合盖')]:
    s.timeline_markers.new(label,frame=t)
def still(t,name):
    s.frame_set(t)
    s.render.filepath=str(R/(name+'.png'))
    bpy.ops.render.render(write_still=True)
for t,name in [(1,'front'),(35,'outlet'),(130,'exploded'),(281,'ports'),(333,'usb'),(366,'slide')]:still(t,name)
for g in ('lid','screws'):groups[g].hide_render=True
still(57,'inside')
groups['fan'].hide_render=True
still(57,'stops')
groups['fan'].hide_render=False
for g in ('lid','screws'):groups[g].hide_render=False
s.frame_set(1)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active
        sp.overlay.show_overlays=False
        sp.shading.color_type='OBJECT'
        sp.shading.show_cavity=True
        sp.region_3d.view_perspective='CAMERA'
        sp.region_3d.view_camera_zoom=0
bpy.context.preferences.filepaths.save_version=0
s.render.filepath='//frames/f'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'V2.blend'))
if '--movie' in sys.argv:
    bpy.ops.render.render(animation=True)
cam.animation_data_clear()
cam.data.animation_data_clear()
s.frame_set(1)
cam.rotation_euler=(0,0,-math.pi/2)
cam.location=(13,-6,650)
cam.data.ortho_scale=244
still(1,'rear')
groups['hood'].hide_render=True
cam.rotation_euler=(math.pi,0,0)
cam.location=(0,0,-650)
cam.data.ortho_scale=145
still(1,'alignment')
groups['case'].hide_render=True
still(1,'web')
groups['case'].hide_render=False
groups['lid'].hide_render=True
cam.rotation_euler=(0,0,0)
cam.location=(-46,-23,650)
cam.data.ortho_scale=107
still(1,'joint')
