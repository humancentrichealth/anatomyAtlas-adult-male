from itertools import product
from geometry_review import *
roles=records()
p,f=transformed(roles["lungs"])
lung=IndexedSurface([[p[i] for i in face] for face in f],.006)
mantle=IndexedSurface(groups(a.ROOT/"native-b"/"whole"/"export"/(a.SLUG+".10d"))[0])
_,pts,_,_=h.mesh_data(Path(roles["heart"]["source"]["path"]))
pts=pts[::max(1,len(pts)//250)]
best=[]
for sc,x,y,z in product((.67,.62,.58),(.012,.022,.032),(1.217,1.23,1.245),(.048,.060,.073,.082)):
    test=[(x+sc*p,y+sc*q,z+sc*r) for p,q,r in pts]
    depths=[lung.depth(p) for p in test]
    outer=[mantle.depth(p) for p in test]
    clash=sum(d is not None and d>.0003 for d in depths)
    outside=sum(d is None or d<.002 for d in outer)
    best.append((clash,outside,sc,x,y,z))
print(sorted(best,key=lambda x:(x[0]+2*x[1],x[1],-x[2]))[:20],flush=True)
