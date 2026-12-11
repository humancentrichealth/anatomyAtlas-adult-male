from pathlib import Path
import measures as m
import author as a
from registration import records
from geometry_review import transformed,IndexedSurface
import native_helpers as h
from collections import Counter

r=records()
baseline=Path(r["intestines"]["source"]["path"])
bl,fb=transformed(r["bladder"])
s=IndexedSurface([[bl[i] for i in t] for t in fb],.003)
g,_=transformed(r["intestines"])
sampled=g[::max(1,len(g)//1700)]
leaf,field,_=m.regional("peritoneal")
sh,_=m.contour_order(leaf,[0,1,0,-.993])
il,_=m.contour_order(baseline,[0,1,0,.07])
raw=[m.axial2(p) for p in m.section_caps(field,[0,1,0,-.993])]
for Z in (.019,.021,.023,.025,.027,.030,.032,.035):
    delta=Z-.037
    n=sum((v:=s.depth((x,y,z+delta))) is not None and v>.0001 for x,y,z in sampled)
    loops=[[(.6*x,.6*z+Z*1e8) for x,z in r] for r in il]
    qualified=sum(m.inside(p,sh[1]) and sum(m.inside(p,l) for l in loops)%2==1 for p in raw)
    print(Z,n,qualified,flush=True)
