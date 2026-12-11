import inspect
from collections import Counter
import author as a
import native_helpers as h
from geometry_review import transformed
from registration import records

r=records()
data={}
def surface(k):
    if k not in data:
        pts,f=transformed(r[k])
        data[k]=pts,pts,f,None
    raw,pts,faces,bounds=data[k]
    return raw[:],pts[:],faces[:],bounds
namespace=dict(vars(h))
namespace["mesh_data"]=surface
exec(inspect.getsource(h.proper_intersections).replace("len(found)>=25","len(found)>=15000"),namespace)
pairs=[("brain","osseous-cranium"),("spinal","osseous-cranium"),("brain","spinal"),
       ("bladder","male-reproductive"),("bladder","intestines"),("lungs","heart"),
       ("heart","costal-cage"),("foot-bones","hip-knee-shanks")]
out={}
for k,l in pairs:
    result=namespace["proper_intersections"](k,l)
    counts=Counter()
    p,_,f,_=surface(k)
    q,_,g,_=surface(l)
    for i,j in result["properCrossings"]:
        n=len(f)
        cluster=tuple(round(sum(p[ix][c] for ix in f[j])*1000/3) for c in range(3))
        counts[cluster]+=1
    out[k+"--"+l]=dict(roles=[k,l],exactProperCrossings=len(result["properCrossings"]),
                        sampledStop=result["stoppedAt25"],firstPairs=result["properCrossings"][:25],
                        groupedIntersectionMillimetres=[{"xyzMm":pos,"count":n} for pos,n in counts.most_common(12)])
    print(k,l,out[k+"--"+l]["exactProperCrossings"],flush=True)
h.write_json(a.ROOT/"native-contact-screen.json",dict(method="Acquired native triangle surfaces after direct positive-similarity world placement. Strict proper edge/triangle incidences verified by spatially indexed AABBs; coincident, coplanar or endpoint touch is measured separately as a landmark.",
              checkedNativeLeaves={k:r[k]["source"] for k in data},tests=out),overwrite=True)

