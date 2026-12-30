from pathlib import Path
import json,math
import manifold3d as md
import trimesh as tm
import numpy as np

R=Path(__file__).resolve().parent
M=md.Manifold
parts=[]
physical={}
def b(x,X,y,Y,z,Z):
    return M.cube((X-x,Y-y,Z-z)).translate((x,y,z))
def c(x,y,r,z,Z,n=64):
    return M.cylinder(Z-z,r,r,n).translate((x,y,z))
def rect(x,X,y,Y,z,Z,r):
    return M.batch_hull([c(i,j,r,z,Z,36) for i in (x+r,X-r) for j in (y+r,Y-r)])
def hx(x,y,af,z,Z):
    return c(0,0,af/math.sqrt(3),z,Z,6).rotate((0,0,30)).translate((x,y,0))
def slot(x,X,y,Y,z,Z):
    return rect(x,X,y,Y,z,Z,min(X-x,Y-y)/2-.01)
def part(name,m,col,group,printdir=0,check=True):
    if check:physical[name]=m
    # Drawing is viewed from the intake; reflect once for a right-handed rear-up scene.
    raw=m.mirror((0,1,0)).to_mesh()
    mesh=tm.Trimesh(raw.vert_properties[:,:3],raw.tri_verts)
    if printdir:
        assert mesh.is_volume and mesh.body_count==1,(name,mesh.is_volume,mesh.body_count)
        p=mesh.copy()
        if printdir<0:p.apply_transform(tm.transformations.rotation_matrix(math.pi,[1,0,0]))
        p.apply_translation(-p.bounds[0])
        dest=R/('test' if group=='test' else 'STL')
        dest.mkdir(exist_ok=True)
        p.export(dest/(name+'.stl'))
        print(name,p.extents.round(2))
    parts.append([name,col,group,mesh.vertices.round(5).tolist(),mesh.faces.tolist()])

shell='cbd8da';teal='168d85';dark='273139';gold='e8ac50';blue='1969aa'
bolts=[(-46.5,56.65),(-48,-41),(74,54),(74,-42)]
holes=[(-31.7,-32.4),(39.3,38.6)]
af=4.9
outer=rect(-55,81,-49,61,0,53,7)
case=outer-rect(-52.6,78.6,-46.6,58.6,2.4,55,4.6)
def grille(radius,rings,count):
    g=c(0,0,5,0,2.4)
    for r in rings:g+=c(0,0,r+.7,0,2.4)-c(0,0,r-.7,-1,3)
    for a in np.arange(count)*180/count:
        g+=b(-radius-.4,radius+.4,-.7,.7,0,2.4).rotate((0,0,a))
    hole=c(0,0,radius,-1,3,96)
    print('Free area',round((hole.slice(1)-g.slice(1)).area()))
    return (case-hole)+g
grille(36,(7,14,21,28),12)
case=grille(38.2,(12,21,30),8)
case+=b(49.4,51.4,-47,59,2,53)
case-=b(49,52,-8,6,37,55)
# Side exhaust and the upper edge filter slot.
# Extend the wall to a continuous gasket seat, aligned to the 50.6 x 28.9 throat.
def exhaust(x,X):
    return b(x,X,-1,49.6,20.6,49.5)
case+=b(-53,-50.9,-6,51.6,18.6,51.5)
case-=exhaust(-56,-50)
for y in np.linspace(-1,49.6,8)[1:-1]:
    case+=b(-55,-53.6,y-.6,y+.6,20.4,49.7)
seal=b(-50.9,-49.7,-6,51.6,18.6,51.5)-exhaust(-52,-49)
part('Seal_1.2_compressed',seal,'f8aa43','seal')
case-=b(-41.5,41.5,58,62,2.6,15.65)
case-=b(78,82,-21.6,-14.4,25,30.2)
case-=b(78,82,25.8,38.2,44.8,54)
for x,X in [(-53,-41.5),(41.5,50)]:
    case+=b(x,X,-46.6,58.6,2.1,15.8)
case+=b(-43,43,-47,-42,2,15.8)
for x,X in [(51,53.5),(76,79)]:
    for y in (-32,36):case+=b(x,X,y,y+6,2,34)
case+=b(76,79,-26.5,-9.5,2,24.15)
for y in (-26.5,-11.3):case+=b(76,79,y,y+1.8,2,31.3)
for y in (-36,43.4):
    case+=b(51,54,y,y+1.6,2,38)
lid_top=55.4
screw_head_seat=lid_top-1.1
lid=rect(-55,81,-49,61,53,lid_top,7)
for x,y in bolts:
    case+=c(x,y,4.3,2,53)
    case-=hx(x,y,af,50.65,54)+c(x,y,1.6,45,52)
    lid-=c(x,y,1.55,52,56)+c(x,y,2.9,screw_head_seat,56)
    part('Nut'+str(x)+str(y),hx(x,y,4.8,50.8,52.8)-c(x,y,1.27,50,54),dark,'nuts')
    screw=c(x,y,1.25,screw_head_seat-6,screw_head_seat+.1)+c(x,y,2.7,screw_head_seat,screw_head_seat+1)
    screw-=b(x-1.8,x+1.8,y-.35,y+.35,screw_head_seat+.6,56)
    screw-=b(x-.35,x+.35,y-1.8,y+1.8,screw_head_seat+.6,56)
    part('M2.5_'+str(x)+str(y),screw,'9aa7ad','screws')
# Female dovetails are cut into the two existing solid lands beside the drawer.
def track(x,lo,hi,female=False):
    profile=([(-1,1.85),(0,1.85),(3.7,3.35)] if female else
             [(-1,1.25),(0,1.45),(3.25,2.8)])
    return M.hull_points([(x+i*w,y,z) for z,w in profile for i in (-1,1) for y in (lo,hi)])
def canopy():
    verts=[];faces=[]
    for t in np.linspace(0,math.pi,81):
        X=np.sign(math.cos(t))*abs(math.cos(t))**.78
        Y=math.sin(t)**.78
        length=12+24*Y
        path=[(u,0) for u in np.linspace(0,1,21)]
        path+=[(1+1.2*math.sin(a)/length,1.2-1.2*math.cos(a)) for a in np.linspace(0,math.pi,11)[1:-1]]
        path+=[(u,2.4) for u in np.linspace(1,0,21)]
        n=len(path);k=len(verts)
        for u,d in path:
            r=44.2+5*u*u+d
            verts.append((r*X,r*Y-3,-.5-length*u))
        if k:
            for j in range(n):
                q=k+(j+1)%n
                faces.extend([(k+j-n,k+j,q),(k+j-n,q,q-n)])
    for k in (0,len(verts)-n):
        for j in range(20):
            q=k+n-1-j
            faces.extend([(k+j,k+j+1,q),(k+j+1,q-1,q)])
        for j in range(21,n-21):faces.append((k+20,k+j,k+j+1))
    m=tm.Trimesh(verts,faces)
    m.fix_normals()
    return M(md.Mesh(np.asarray(m.vertices,dtype='f'),np.asarray(m.faces,dtype='I')))
hood=canopy()
for x in (-45.5,45.5):
    case-=track(x,-3,63,True)
    hood+=rect(x-4.25,x+4.25,-3,22,-3.6,-.4,1.2)+track(x,-3,21)
assert abs(case.bounding_box()[2])<.0001
part('06_Hood',hood,teal,'hood',-1)
part('T4_Groove',b(-6,6,0,15,0,5)-track(0,-1,16,True),shell,'test',1,False)
part('T5_Runner',b(-5,5,0,15,-3.6,-.4)+track(0,0,15),teal,'test',1,False)
# In the rear view with the USB edge at the top, photo right is +Y.
led_window_y=39
lid-=slot(62.8,71,led_window_y-3.3,led_window_y+3.3,52,56)
# Left focus of the ellipse with the previous capsule's 15 x 9 mm envelope.
trimmer_hole_y=8.5-math.sqrt(7.5**2-4.5**2)
lid-=c(57.1,trimmer_hole_y,3.5,52,56)
# Blower saddle, with a small peripheral seal land.
deck=b(-52,49,-46,58,15.8,18.2)
deck-=b(-53,-50.35,-6.6,52.2,15,19)
for x,y in bolts[:2]: deck-=b(-54,x+5,y-5,y+5,15,19)
deck-=c(0,0,33,15,19,96)
for x,y in holes:
    deck+=c(x,y,1.65,18,22.2)
    lid+=c(x,y,3.5,52.35,53.2)
    # Outboard arcs only: keep the webs between each lug and the volute unobstructed.
    arc=c(0,0,6.4,18,29)-c(0,0,4.45,17,27.5)
    arc-=M.cylinder(2,4.45,5.8,64).translate((0,0,27.5))
    arc=arc^b(1.8,7,-6,6,17,30)
    deck+=arc.rotate((0,0,math.degrees(math.atan2(y,x)))).translate((x,y,0))
for x,y in [(-23,55.3),(46.25,-15)]:
    deck+=c(x,y,2.6,18,28)+M.cylinder(1.5,2.6,1.55,48).translate((x,y,28))
part('01_Body',case,shell,'case',1)
part('02_Saddle',deck,'51838d','deck',1)
part('03_Back',lid,shell,'lid',-1)
# Top-loading cassette: 78 square foam and eight short retaining lips.
tray=b(-41,41,-41.5,60.8,2.9,15.25)
tray-=b(-39.3,39.3,-39.3,39.3,5.1,16)
tray-=c(0,0,38.2,2,6,96)
# A subset of the outer guard, narrower and deeper for axial support.
web=c(0,0,4.6,2.9,5.1)
for r in (12,30):
    web+=c(0,0,r+.6,2.9,5.1)-c(0,0,r-.6,2,6)
for a in (0,45,90,135):
    web+=b(-38.6,38.6,-.6,.6,2.9,5.1).rotate((0,0,a))
tray+=web
# Set the seated centre with the outside shoulder against the top wall.
tray-=slot(-16,16,44,55,2,16)
tray+=rect(-21,21,60.5,64,2.9,15.25,1)+b(-20,20,61,63,2.9,16.25)
foam=b(-39,39,-39,39,5.1,15.1)
for a in range(0,360,90):
    for u in (-23,23):
        tab=b(u-4,u+4,37,39.7,14.15,15.25).rotate((0,0,a))
        tray+=tab
        foam-=tab
part('04_Filter',tray,teal,'filter',1)
part('Foam_78x78x10',foam,'39444a','cotton')
# Raised two-level tray, USB faces the right edge. Leave the solder pads open.
shelf=b(52,78,-34,43,34,36)
shelf+=b(56,77.8,22,39.8,35.8,44.5)
shelf+=b(57.7,59.6,28,36,44,46.2)
for y in (22,39.45):shelf+=b(59,77,y,y+1.4,44,46)
for x in (52,76):
    for y in (-23,8):shelf+=b(x,x+2,y,y+6,35,37.5)
shelf+=b(55,75,-28,-26,35,37.6)+b(55,75,17.8,19.4,35,37.6)
shelf-=slot(58,72,-5,1,33,37)
part('05_Deck',shelf,teal,'shelf',1)
board=b(54.5,75.5,-25.5,17.5,36,37.5)
part('XL6009',board,blue,'boost')
part('Inductor',rect(60,74,-11,3,37.5,47,2),dark,'boost')
for y in (-20,11):part('Cap'+str(y),c(69,y,4.6,37.5,49),'b3c0c8','boost')
part('Trimmer',b(55,59.7,2,12,37.5,47.5),'1387e1','boost')
# Approximate screw center from the user's rear-view photo.
adjust_x,adjust_y=56.3,4.2
part('Adjust',c(adjust_x,adjust_y,1.3,47.5,49)-b(55,60,adjust_y-.3,adjust_y+.3,48.5,50),gold,'boost')
part('Charge',b(60,77.8,24.9,39.1,44.5,45.7),dark,'charge')
part('Type-C',b(72,79.8,27.5,36.5,45.7,49)-b(73,81,28,36,46.1,48.6),'abbac2','charge')
led_y=38.5
for x,col in [(67.7,'f34231'),(66.1,'379fff')]:
    part('LED'+str(x),b(x-.45,x+.45,led_y-.5,led_y+.5,45.7,46.7),col,'charge')
holder=b(54.5,75,-31,45,2.4,5.2)
for y in (-31,41):holder+=b(54.5,75,y,y+4,5,20)
part('Holder',holder,dark,'battery')
part('18650',c(0,0,9.25,0,65).rotate((-90,0,0)).translate((64.75,-25.5,14.45)),'abce83','battery')
switch=b(58.15,70.85,-46.6,-40.2,11.7,18.3)
for x in (59.8,64.5,69.2):switch+=b(x-.4,x+.4,-41,-33.4,14.35,15.65)
part('Switch',switch.rotate((0,0,90)).translate((32,-82.5,12.6)),dark,'switch')
part('Slider',b(78.6,83.6,-21.05,-17.15,25.65,29.55),gold,'switch')
# Supplier outline is schematic. Use the two dimensioned lugs, not a scaled photograph.
fan=c(2,1,43.7,18.6,51.5,96)+b(-49.7,0,-6,51.6,18.6,51.5)
fan+=M.batch_hull([c(1,5,41,18.6,51.5),c(-3,50,1.6,18.6,51.5)])
for x,y in holes:
    fan+=M.batch_hull([c(x,y,3.5,18.6,51.5),c(x*.64,y*.64,6,18.6,51.5)])
    fan-=c(x,y,2,17,53)
fan-=c(0,0,26,17,25)+c(0,0,37,20.6,49.5)+exhaust(-51,0)
part('Blower',fan,'303c44','fan')
wheel=c(0,0,17,20.7,49.4)
for i in range(38):wheel+=b(16,34,-.6,.6,22,48).rotate((0,0,i*360/38))
part('Wheel',wheel,'60717a','fan')
test=b(0,35,0,12,0,5)
for i in range(3):test-=hx(6+i*11,6,4.8+.1*i,2.65,6)+c(6+i*11,6,1.55,-1,4)
part('T1_Nuts',test,shell,'test',1,False)
part('T2_Panel',lid^b(51,80,-4,43,53,56),shell,'test',-1,False)
jig=b(-37,45,-38,44,0,1.6)-c(0,0,33,-1,2)
for x,y in holes:jig+=c(x,y,1.65,1,5.6)
part('T3_Fan',jig,shell,'test',1,False)
conflicts=[]
for name,a in physical.items():
    for key,m in physical.items():
        if key>=name:continue
        volume=(a^m).volume()
        if volume>.001:conflicts.append((name,key,round(volume,3),(a^m).bounding_box()))
assert not conflicts,conflicts
free=c(0,0,38.2,0,2,96).slice(1)-case.slice(1)
print('Web obstruction', (free^tray.slice(4)).area())
assert (free^tray.slice(4)).area()<.001
for z in range(0,40):
    assert (deck.translate((0,0,z))^case).volume()<.001
for x in [-52,-51,-50.8,-50,-49.8,-49]:
    section=(case+seal+fan).rotate((0,-90,0)).slice(x)
    land=b(-52,-49,-6,51.6,18.6,51.5)-exhaust(-53,-48)
    assert (land.rotate((0,-90,0)).slice(-50)-section).area()<.001
for probe in [c(adjust_x,adjust_y,1.5,49,75),c(66.1,led_y,.6,46.7,75),c(67.7,led_y,.6,46.7,75),
              b(79.8,90,27,37,45.5,49.3)]:
    assert (probe^(case+lid+shelf)).volume()<.001
assert (case^physical['Slider'].translate((0,2.2,0))).volume()<.001
for d in range(0,107,2):
    assert (((tray+foam).translate((0,d,0))^(case+deck)).volume())<.001
for d in range(66):
    assert ((hood.translate((0,d,0))^case).volume())<.001
print('Fit checks passed')
(R/'parts.json').write_text(json.dumps(parts))
