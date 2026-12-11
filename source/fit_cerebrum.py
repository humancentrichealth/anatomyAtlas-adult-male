from geometry_review import *
from itertools import product
roles=records()
p,f=transformed(roles["osseous-cranium"])
shell=IndexedSurface([[p[i] for i in tri] for tri in f],.004)
r=Path("C:/github/synth/production/anatomy-wave64/neuro-brain-willis-r2/geometry-e-lateral-relief/export")
def clear(q):
    x,y,z=q
    H=shell.intersections(x,y)
    inside=sum(v>z for v in H)%2==1
    within=len(H)>=4 and H[0]<z<H[-1]
    return inside,within

for key in ("cerebral-mantle","cerebellum"):
    _,p,_,_=h.mesh_data(r/(key+"-probe.10d"))
    sampled=p[::max(1,len(p)//450)]
    options=[]
    for sx,sy,sz,ty,tz in product((.60,.64,.68,.72),(.60,.67,.73,.80),(.60,.65,.70,.75),
                                  (1.630,1.636,1.642,1.648),(-.020,-.013,-.007)):
        bbox=[(sx*x,ty+sy*y,tz+sz*z) for x,y,z in sampled]
        tests=[clear(v) for v in bbox]
        bone=sum(b for b,w in tests)
        outer=sum(not w for b,w in tests)
        options.append((bone,outer,sx,sy,sz,ty,tz))
    print(key,sorted(options,key=lambda t:(t[0]+t[1],t[0],-t[2]*t[3]*t[4]))[:16],flush=True)
