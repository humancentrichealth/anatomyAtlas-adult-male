from pathlib import Path
from math import floor
from collections import defaultdict
import native_helpers as h
import author as a
from registration import records

def groups(leaf):
    _,p,f,_=h.mesh_data(leaf)
    home={}
    parent={}
    def root(i):
        while parent[i]!=i:
            i=parent[i]
        return i
    for i,v in enumerate(p):
        j=home.setdefault(v,i)
        parent[i]=j
    for i,j,k in f:
        r=root(i)
        parent[root(j)]=r
        parent[root(k)]=r
    result=defaultdict(list)
    for face in f:
        result[root(face[0])].append(tuple(p[j] for j in face))
    return sorted(result.values(),key=len,reverse=True)


class IndexedSurface:
    def __init__(self, triangles, cell=.012):
        self.cell=cell
        self.index=defaultdict(list)
        self.triangles=[]
        for (x,y,z),(bx,by,bz),(cx,cy,cz) in triangles:
            ux,uy,uz=bx-x,by-y,bz-z
            vx,vy,vz=cx-x,cy-y,cz-z
            determinant=ux*vy-uy*vx
            if abs(determinant)<1e-18:
                continue
            data=(x,y,z,ux,uy,uz,vx,vy,vz,1/determinant)
            for i in range(floor(min(x,bx,cx)/cell),floor(max(x,bx,cx)/cell)+1):
                for j in range(floor(min(y,by,cy)/cell),floor(max(y,by,cy)/cell)+1):
                    self.index[(i,j)].append(data)

    def intersections(self,x,y):
        cell=self.cell
        heights=[]
        for ax,ay,az,ux,uy,uz,vx,vy,vz,d in self.index.get((floor(x/cell),floor(y/cell)),()):
            px,py=x-ax,y-ay
            u=(px*vy-py*vx)*d
            v=(ux*py-uy*px)*d
            if u>=-1e-10 and v>=-1e-10 and u+v<=1+1e-10:
                heights.append(az+u*uz+v*vz)
        heights.sort()
        return [q for i,q in enumerate(heights) if i==0 or q-heights[i-1]>1e-7]

    def depth(self,p):
        x,y,z=p
        intersections=self.intersections(x,y)
        if not intersections:
            return None
        dist=min(abs(z-q) for q in intersections)
        return dist if sum(q>z for q in intersections)%2==1 else -dist


def transformed(asset):
    src=Path(asset["source"]["path"])
    _,pts,f,_=h.mesh_data(src)
    s=asset["scale"]
    t=asset["translationM"]
    p=[tuple(t[k]+s*v for k,v in enumerate(q)) for q in pts]
    return p,f


def native_containment(primary,roles):
    shell=IndexedSurface(groups(primary)[0])
    result={}
    for role,asset in roles.items():
        p,f=transformed(asset)
        depths=[shell.depth(v) for v in p[::max(1,len(p)//1200)]]
        inside=sum(q is not None and q>=0 for q in depths)
        negatives=[q*1000 for q in depths if q is not None and q<0]
        result[role]={"testedVertices":len(depths),"insideSomaticSurface":inside,
                      "outsideSomaticSurface":len(depths)-inside,"maximumPosteriorOrAnteriorLeakMm":-min(negatives) if negatives else 0.0}
    return result


def physical_inside_overlap(roles,pairs):
    surfaces={}
    points={}
    for key in {k for p in pairs for k in p}:
        p,f=transformed(roles[key])
        points[key]=p
        surfaces[key]=IndexedSurface([[p[i] for i in tri] for tri in f],cell=.006)
    report={}
    for x,y in pairs:
        record={}
        for s,t in ((x,y),(y,x)):
            selected=points[s][::max(1,len(points[s])//1600)]
            depths=[surfaces[t].depth(v) for v in selected]
            overlapped=[q*1000 for q in depths if q is not None and q>.0002]
            record[s]={"testedVertices":len(selected),"insideOtherNativeTissue":len(overlapped),
                       "maximumAxialRayOverlapMm":max(overlapped,default=0.)}
        report[x+"-"+y]=record
    return report

if __name__=="__main__":
    primary=a.ROOT/"native-b"/"whole"/"export"/(a.SLUG+".10d")
    roles=records()
    site=native_containment(primary,roles)
    key_pairs=[("heart","lungs"),("liver","lungs"),("intestines","liver"),("stomach","liver"),
                ("intestines","bladder"),("male-reproductive","bladder"),("kidneys","intestines"),
                ("pancreas","stomach"),("brain","spinal")]
    overlap=physical_inside_overlap(roles,key_pairs)
    h.write_json(a.ROOT/"registration-containment.json",dict(primary=h.pin(primary),contained=site,interorganOverlap=overlap),overwrite=True)
    for k,v in site.items():
        print(k,v,flush=True)
    for k,v in overlap.items():
        print(k,v,flush=True)
