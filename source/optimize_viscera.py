from itertools import product
from geometry_review import *
roles=records()
p,f=transformed(roles["bladder"])
blad=IndexedSurface([[p[i] for i in face] for face in f],.006)
p,f=transformed(roles["liver"])
liver=IndexedSurface([[p[i] for i in face] for face in f],.006)
mantle=IndexedSurface(groups(a.ROOT/"native-b"/"whole"/"export"/(a.SLUG+".10d"))[0])
for organ in ("male-reproductive","intestines","lower-muscular-context"):
    _,pts,_,_=h.mesh_data(Path(roles[organ]["source"]["path"]))
    picks=pts[::max(1,len(pts)//750)]
    best=[]
    if organ=="male-reproductive":
        for tx,ty,tz,zs,sx in product((0,),(.881,.892,.900),(.027,.035,.044),(.015,.025,.035,.045),(.77,.88,.94)):
            def f(q):
                x,y,z=q
                w=min(1.,max(0,(-y-.027)/.045))
                return (x*sx,ty+y*.94,tz+z*.94+zs*w)
            p=[f(q) for q in picks]
            depths=[mantle.depth(q) for q in p]
            cast=[blad.depth(q) for q in p]
            outside=sum(d is None or d<0 for d in depths)
            overlap=sum(d is not None and d>.0003 for d in cast)
            best.append((outside,overlap,sx,ty,tz,zs))
    elif organ=="intestines":
        for k,y,z in product((.54,.58,.60), (1.035,1.045,1.052,1.060,1.066),(.024,.030,.037,.044,.050,.057)):
            p=[(x*k,y+q*k,z+t*k) for x,q,t in picks]
            b=[blad.depth(q) for q in p]
            l=[liver.depth(q) for q in p]
            best.append((sum(v is not None and v>.0003 for v in b),sum(v is not None and v>.0003 for v in l),k,y,z))
    else:
        for k,y,z in product((.72,.75,.78,.81,.84),(.015,.025,.04),(-.027,-.020,-.011,0,.01)):
            p=[(x*k,y+q*k,z+t*k) for x,q,t in picks]
            depths=[mantle.depth(q) for q in p]
            best.append((sum(d is None or d<0 for d in depths),0,k,y,z))
    print(organ, sorted(best,key=lambda q:(q[0]+q[1]*2,-q[2]))[:16],flush=True)
