"""Axisymmetric resistance network. Arbitrary pressure and permeability units."""
from build import *
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

def porosity(mesh,z):
    section=mesh.slice(z)
    areas=[(cyl(i,0,2).slice(1)-section).area() for i in range(1,50)]
    return np.clip(np.diff([0]+areas)/(np.pi*(2*np.arange(49)+1)),0,1)

def solve(inlet,outlet,filter_r,radius):
    # 1 mm radial/axial cells. Fan represented by a unit pressure jump at z=21.
    cells=[(r,z) for z in range(2,40) for r in range(radius)
           if r>= (24 if z<4 else 21 if z<10 else 19 if z<28 else 0)]
    idx={p:i for i,p in enumerate(cells)}
    rhs=np.zeros(len(cells))
    edges=[]
    for i,(r,z) in enumerate(cells):
        for q,a,dp in [((r+1,z),r+1,0),((r,z+1),r+.5,float(z==20 and r<45))]:
            if q not in idx: continue
            j=idx[q]
            edges.extend([(i,i,a),(j,j,a),(i,j,-a),(j,i,-a)])
            rhs[i]-=a*dp
            rhs[j]+=a*dp
        if z==2: edges.append((i,i,(r+.5)*inlet[r]/2))
        if z==39: edges.append((i,i,(r+.5)*outlet[r]/(filter_r+3)))
    i,j,a=zip(*edges)
    p=spsolve(coo_matrix((a,(i,j))).tocsr(),rhs)
    incoming=sum(-p[idx[r,2]]*(r+.5)*inlet[r]/2 for r in range(24,radius))
    outgoing=sum(p[idx[r,39]]*(r+.5)*outlet[r]/(filter_r+3) for r in range(radius))
    assert abs(incoming-outgoing)<1e-7
    reverse=sum((p[idx[r,21]]-p[idx[r,20]])*(r+.5) for r in range(45,radius))
    return np.array([incoming,reverse])

exit_area=porosity(lid.translate((0,0,41-48-rise))+tray,41)
for f in [2,10,50]:
    for rad in [49,50]:
        for model in [three,two]:
            inlet=porosity(model,1)
            if rad==50:
                inlet=np.r_[inlet,0]
            print('filter',f,'R',rad,'rings',3 if model is three else 2,
                  solve(inlet,np.r_[exit_area,0],f,rad).round(4))
