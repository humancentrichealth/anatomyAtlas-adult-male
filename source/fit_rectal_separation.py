from geometry_review import *
from registration import records
import inspect
import native_helpers as h
r=records()
n=dict(vars(h))
exec(inspect.getsource(h.proper_intersections).replace("len(found)>=25","len(found)>=15000"),n)
renal=transformed(r["kidneys"])
bladder=transformed(r["bladder"])
baseline=transformed(r["intestines"])
for z in (.025,.027,.030,.032):
 p,f=baseline
 bowel=[(x,y,v+z-.037) for x,y,v in p]
 data={"bowel":(bowel,f),"bladder":bladder,"kidneys":renal}
 def surface(key):
   pts,faces=data[key]
   return pts[:],pts[:],faces[:],None
 n["mesh_data"]=surface
 pairs=tuple(len(n["proper_intersections"]("bowel",organ)["properCrossings"]) for organ in ("bladder","kidneys"))
 print(z,pairs,flush=True)
