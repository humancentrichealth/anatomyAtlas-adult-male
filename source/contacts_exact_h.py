import inspect
from pathlib import Path
import native_helpers as h
namespace=dict(vars(h))
exec(inspect.getsource(h.proper_intersections).replace("len(found)>=25","len(found)>=15000"),namespace)
pairs=[
("native-g/brain/export/brain.10d","native-d/vault/export/vault.10d"),
("native-h/bladder/export/bladder-only.10d","native-f/male-pelvic/export/male-pelvic-reproductive-organ.10d"),
("native-g/curved-neural/export/curved-spinal-organ.10d","native-d/vault/export/vault.10d")]
for a,b in pairs:
 p=Path(a);q=Path(b)
 c=namespace["proper_intersections"](p,q)["properCrossings"]
 print(a,b,len(c),flush=True)
 _,vb,fb,_=h.mesh_data(q)
 _,va,fa,_=h.mesh_data(p)
 for i,j in c[::max(1,len(c)//10)]:
  A=[vb[z] for z in fb[i-len(fa)]]
  B=[va[z] for z in fa[j]]
  print(i,j,tuple(round(sum(x[k] for x in A+B)*1000/6,3) for k in range(3)),flush=True)


