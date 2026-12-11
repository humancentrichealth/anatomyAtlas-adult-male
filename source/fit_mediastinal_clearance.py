from geometry_review import *
from itertools import product
r=records()
S=[]
for name in ("lungs","costal-cage"):
 p,f=transformed(r[name])
 S.append(IndexedSurface([[p[i] for i in face] for face in f],.006))
_,p,_,_=h.mesh_data(Path(r["heart"]["source"]["path"]))
p=p[::max(1,len(p)//450)]
out=[]
for k,x,y,z in product((.69,.67,.64,.61,.58),(.0,.01,.02),(1.213,1.225,1.237,1.247),(.05,.055,.06,.065,.070,.075)):
    pts=[(x+k*a,y+k*b,z+k*c) for a,b,c in p]
    penalty=[]
    for s in S:
        depth=[s.depth(q) for q in pts]
        penalty.append(sum(e is not None and e>.00025 for e in depth))
    out.append((*penalty,k,x,y,z))
print(sorted(out,key=lambda v:(v[0]+v[1],-v[2]))[:22])
