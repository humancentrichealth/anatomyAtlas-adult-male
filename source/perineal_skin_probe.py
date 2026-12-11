from geometry_review import *
roles=records()
whole=a.ROOT/"native-b"/"whole"/"export"/(a.SLUG+".10d")
s=IndexedSurface(groups(whole)[0])
for y in (.797,.806,.817,.827,.836,.846,.857,.867):
    print(f"y {y}",[(x,tuple(round(z,4) for z in s.intersections(x,y))) for x in (.0,.012,.021,.030,.035,.041)],flush=True)
_,p,_,_=h.mesh_data(Path(roles["male-reproductive"]["source"]["path"]))
for i,q in enumerate(p[::19]):
    x,y,z=q
    w=min(1.,max(0,(-y-.027)/.045))
    map_=x*.94,.892+y*.94,.027+z*.94+.015*w
    d=s.depth(map_)
    if d is None or d<0:
        print(tuple(round(t,4) for t in q),tuple(round(t,4) for t in map_),d,flush=True)
        if i>400: break
