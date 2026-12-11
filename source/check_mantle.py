import native_helpers as h
from author import ROOT,SLUG
p=ROOT/"native-b"/"whole"/"export"/(SLUG+".10d")
print(h.topology(p),flush=True)
print(h.proper_intersections(p),flush=True)
