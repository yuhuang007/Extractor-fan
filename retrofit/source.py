from pathlib import Path
import zipfile
import xml.etree.ElementTree as ET
import numpy as np
import trimesh as tm

root=Path(__file__).resolve().parent
def load(n):
    with zipfile.ZipFile(root.parent/'Fume_extractor.3mf') as z:
        xml=ET.fromstring(z.read(f'3D/Objects/object_{n}.model'))
    v=np.array([[float(p.get(k)) for k in 'xzy'] for p in xml.findall('.//{*}vertex')])
    v[:,2]*=-1
    v[:,2]-=v[:,2].min()
    f=[[int(p.get(k)) for k in ('v1','v2','v3')] for p in xml.findall('.//{*}triangle')]
    return tm.Trimesh(v.round(4),f)

if __name__=='__main__':
    for n in [1,2,7]:
        m=load(n)
        print(n,m.is_volume)
        for g in sorted(m.facets,key=lambda g:-m.area_faces[g].sum()):
            b=m.triangles[g].reshape(-1,3)
            if m.area_faces[g].sum()>19 and abs(m.face_normals[g[0]]).max()>.99999:
                print(*np.r_[b.min(0),b.max(0)].round(2))
