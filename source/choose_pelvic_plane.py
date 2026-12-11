import measures as m
import author as a
from pathlib import Path
from registration import records
leaf,field,_=m.regional("peritoneal")
b=records()["intestines"]
intact=Path(b["source"]["path"])
s=b["scale"]; dx,dy,dz=b["translationM"]
for y in (.956,.969,.98,.985,.993,1.002,1.009,1.015):
   p=[0,1,0,-y]
   q=[0,1,0,-(y-dy)/s]
   sh,_=m.contour_order(leaf,p)
   il,_=m.contour_order(intact,q)
   fit=[[(s*x+dx*1e8,s*z+dz*1e8) for x,z in l] for l in il]
   r=m.section_caps(field,p)
   true=0
   for w in r:
     x=m.axial2(w)
     true+=m.inside(x,sh[1]) and sum(m.inside(x,l) for l in fit)%2==1
   print(y,len(r),true,flush=True)
