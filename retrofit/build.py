from source import *
import manifold3d as md
import json

def solid(m):
    a=md.Manifold(md.Mesh(np.asarray(m.vertices,dtype='f'),np.asarray(m.faces,dtype='I')))
    assert a.status()==md.Error.NoError
    return a

def box(x,X,y,Y,z,Z):
    return md.Manifold.cube((X-x,Y-y,Z-z)).translate((x,y,z))

def cyl(r,z,Z,x=27.1,y=0):
    return md.Manifold.cylinder(Z-z,r,r,96).translate((x,y,z))

def extend(n):
    m=load(n)
    x,y,z=m.vertices.copy().T
    # Keep the original grille pitch and move the board mount with its corner.
    grille=(np.hypot(x-17.1,y)<39.99)
    x+=np.where(grille,10,np.where(x>17.1,20,0))
    y+=np.where(grille,0,np.where((x<-29)&(y>-28),10,np.sign(y)*10))
    if n==1:
        z[z>21]+=18
    m.vertices=np.c_[x,y,z]
    return solid(m)

out=root/'STL'
out.mkdir(exist_ok=True)
parts=[]
def save(name,a,printable=False):
    b=a.to_mesh()
    m=tm.Trimesh(b.vert_properties[:,:3],b.tri_verts)
    print(name,m.is_volume,m.body_count,m.extents.round(2))
    if printable:
        assert m.is_volume and m.body_count==1
        p=m.copy()
        if name=='01_Housing':
            p.apply_transform(tm.transformations.rotation_matrix(-np.pi/2,[1,0,0]))
        if name in ('06_RailTest','02_Lid','05_Hood'):
            p.apply_transform(tm.transformations.rotation_matrix(np.pi,[1,0,0]))
        p.apply_translation(-p.bounds[0])
        if name in ('02_Lid','03_Drawer') or not (out/(name+'.stl')).exists():
            p.export(out/(name+'.stl'))
    parts.append([name,m.vertices.round(5).tolist(),m.faces.tolist()])

base=extend(1)
lid=extend(2).translate((0,0,45.3))
cx=27.1
duct_r=49
front=cyl(duct_r,46,50)
rear=cyl(48,-1,2.2)
def area(a,opening,h):
    sec=opening.slice(h)
    return round((sec-a.slice(h)).area())
print('old free areas',area(lid,cyl(40,46,50),48),area(base,rear,1))
# Restore the flat face across the original finger recess before cutting the bore.
lid+=box(1,53,-50.1,-44,47.4,49.2)
lid-=front
pitch=9.4
for i in range(-4,5):
    x=cx+pitch*i
    lid+=box(x-.7,x+.7,-49.3,49.3,46.9,49.2)^front
for y in [-24,0,24]:
    lid+=box(cx-49.3,cx+49.3,y-.7,y+.7,46.9,49.2)^front
base-=rear
for a in range(0,360,20):
    base+=box(21,48.5,-.8,.8,0,2).rotate((0,0,a)).translate((cx,0,0))
duct=cyl(50.1,1.8,39.9)-cyl(duct_r,1,41)
duct-=box(-18,-4,-37,-26,0,8)
base+=duct
pin=cyl(3.85,3.8,9)
base+=cyl(24,0,4)+pin
# Low wire support along the path toward the battery compartment.
bridge=box(-70,0,-3.6,3.6,0,3).rotate((0,0,40)).translate((27.1,0,0))
base+=bridge
base-=box(-29,-22,-48,-39,2,8)
def guard(radii):
    a=base
    for r in radii:
        a+=cyl(r+.7,0,2)-cyl(r-.7,-1,3)
    return a
three=guard((30,36,42))
two=guard((32,40))
base=three
print('out / in3 / in2',area(lid,front,48),area(three,rear,1),area(two,rear,1))

# A varying-depth half arch, with a rolled rim following its free edge.
def arch():
    v,f=[],[]
    for t in np.linspace(0,np.pi,97):
        c,s=np.cos(t),np.sin(t)
        X=np.sign(c)*abs(c)**.68
        Y=s**.68
        length=17+37*s**.8
        profile=[(u,0) for u in np.linspace(0,1,25)]
        profile+=[(1+1.25*np.sin(a)/length,1.25-1.25*np.cos(a)) for a in np.linspace(0,np.pi,13)[1:-1]]
        profile+=[(u,2.5) for u in np.linspace(1,0,25)]
        n=len(profile)
        k=len(v)
        for u,d in profile:
            r=51.5+10*u*u+d
            v.append((cx+r*X,3-(r+1)*Y,49.65+length*u))
        if k:
            for j in range(n):
                b=k+(j+1)%n
                f.extend([(k+j-n,k+j,b),(k+j-n,b,b-n)])
    for k in (0,len(v)-n):
        for j in range(24):
            b=k+n-1-j
            f.extend([(k+j,k+j+1,b),(k+j+1,b-1,b)])
        for j in range(25,n-25):
            f.append((k+24,k+j,k+j+1))
    m=tm.Trimesh(v,f)
    m.fix_normals()
    return solid(m)
hood=arch()
def runner(x,slack,y,Y):
    return md.Manifold.hull_points([(x+i*(w+slack),j,z) for i in (-1,1) for j in (y,Y)
            for w,z in [(1.65,48.95),(3.45,52.65+slack)]])
def intake(a):
    return a.mirror((0,0,1)).translate((0,0,47.95))
for sign in [-1,1]:
    x=cx+53.5*sign
    rail=runner(x,0,-28,4)+box(x-4.8,x+4.8,4,6.5,49,54.5)
    rail+=box(x-4.8,x+4.8,-28,6.5,47.4,49.2)
    shoe=box(x-5,x+5,-28,3.85,49.6,55.2)-runner(x,.45,-30,5)
    hood=(hood+shoe)-runner(x,.45,-60,5)
    base+=intake(rail)
    if sign==1:
        gauge=(runner(x,0,-10,0)+box(x-6,x+6,-10,0,47,49.2))
        sample=shoe^box(x-6,x+6,-10,0,49,56)
hood=intake(hood)
# Close the rocker hole, then cut a slot for the entire slider travel.
base+=box(-71.9,-69.9,-16,1,9,20)
S=-7.35
base-=box(-73,-69,S-3.5,S+3.5,12.0,16.8)
base+=box(-70,-63,S-8.3,S+8.3,2,10.85)
for lo in [-8.3,6.65]:
    base+=box(-70,-63,S+lo,S+lo+1.65,10.6,17.95)
# Keep the original mating lip and extend the straight screw bores under the cap.
rise=6.6
window=box(-25.3,79.7,-55,50.4,46,56)
rim=lid.slice(46.8).extrude(rise+.04).translate((0,0,46.78))
rim-=window
rim-=box(-66,-28,-38,38,46,56)
lip=lid^box(-80,100,-60,60,45,46.8)
lip-=box(-66,-28,-38,38,45,47)
cap=lid^box(-80,100,-60,60,46.8,50)
lid=lip+rim+cap.translate((0,0,rise))
tray=box(-24.85,79.05,-52.25,49.8,40.35,46.5+rise)
tray-=box(cx-50.3,cx+50.3,-50.3,51,42.75,55)
tray-=cyl(duct_r,40,44)
for i in (-3,-1,1,3):
    x=cx+pitch*i
    tray+=box(x-1.2,x+1.2,-49.3,49.3,40.35,42.75)
for y in (-24,0,24):
    tray+=box(cx-49.3,cx+49.3,y-1.2,y+1.2,40.35,42.75)
tray+=box(-24.85,79.05,-52.25,-50.7,52,48.9+rise)
test=cyl(10,2,4)+pin
motor=cyl(21,4,9.7)-cyl(4,3,9.5)
sw=box(-69.9,-63.5,S-6.35,S+6.35,11.1,17.7)
for i in [-4.7,0,4.7]:
    sw+=box(-63.6,-56.7,S+i-.4,S+i+.4,13.75,15.05)
lever=box(-74.9,-69.9,S-3.05,S+.85,12.45,16.35)
sweep=cyl(47,9.7,38)
cell=box(-49,-29,-38,38,2,5)
cell+=md.Manifold.cylinder(65,9.2,9.2,64).rotate((-90,0,0)).translate((-39,-32.5,14.15))
board=box(-69.8,-52,15.2,38.1,11.8838,12.8838)
foam=box(cx-50,cx+50,-50,50,42.75,52.75)
# Short retaining lips outside the bore; model the foam locally compressed.
for dx,dy in [(-1,0),(1,0),(0,-1),(0,1)]:
    for offset in (-28,28):
        edge=48.65 if dy==1 else 50.3
        if dy==1:
            post=box(cx-offset-5,cx-offset+5,edge,50.05,42.3,53.1)
            tray+=post
            foam-=post
        profile=[(-.5,51.25),(0,51.25),(.65,51.9),(2.4,51.9),
                 (2.4,52.65),(1.95,53.1),(-.5,53.1)]
        tab=md.Manifold.hull_points([(cx+dx*(edge-u)-dy*v,dy*(edge-u)+dx*v,z)
                                     for u,z in profile for v in (offset-5,offset+5)])
        assert (tab^cyl(duct_r,50,54)).volume()<.001
        assert (tab^tray).volume()>0
        assert (tab^foam).volume()>0
        tray+=tab
        foam-=tab
opening=front.slice(48)-lid.slice(48+rise)-tray.slice(41)
assert (front.slice(48)-foam.slice(43)).area()<.001
for x in (-64.19,84.19):
    for y in (-44.59,44.59):
        assert (lid^cyl(1.55,45,57,x,y)).volume()<.001
print('clear area / inside duct',opening.area(),(opening^cyl(49,0,2).slice(1)).area())
for name,a in [('01_Housing',base),('02_Lid',lid),('03_Drawer',tray),('04_Test',test),
               ('Motor',motor),('Switch',sw),('Lever',lever),('Battery',cell),('PCB',board),('Filter',foam),('Sweep',sweep),
               ('05_Hood',hood),('06_RailTest',sample),('07_KeyTest',gauge)]:
    save(name,a,name[0]=='0')
for name,a,b in [('lid',base,lid),('drawer',tray,base+lid),('fan',motor+sweep,base+tray+lid),
                 ('switch',sw+lever+lever.translate((0,2.2,0))+cell,base),('pcb',board,base),
                 ('filter',foam,base+tray+lid)]:
    overlap=(a^b).volume()
    print(name,'intersection',round(overlap,5))
    assert overlap<.001
body=base+lid
tracks=base^box(-40,90,-35,10,-10,0)
assert hood.bounding_box()[5]<0
for d in range(0,105,2):
    assert (((tray+foam).translate((0,-d,0))^body).volume())<.001
    overlap=hood.translate((0,-d,0))^tracks
    assert overlap.volume()<.001,(d,overlap.bounding_box())
(root/'geometry.json').write_text(json.dumps(parts))
