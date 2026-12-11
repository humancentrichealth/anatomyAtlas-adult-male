from geometry_review import *
from collections import Counter
r=records()
s=IndexedSurface(groups(a.ROOT/"native-b"/"whole"/"export"/(a.SLUG+".10d"))[0])
for k in ("male-reproductive","forearm-arm","hand-bones","osseous-cranium","hip-knee-shanks","lower-muscular-context"):
 p,f=transformed(r[k])
 pts=p[::max(1,len(p)//1800)]
 out=[q for q in pts if (d:=s.depth(q)) is None or d<0]
 print(k, len(out), Counter(round(q[1]*100) for q in out), "samples", [tuple(round(t,4) for t in p) for p in out[::max(1,len(out)//9)]],flush=True)
