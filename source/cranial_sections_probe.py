from geometry_review import *
roles=records()
p,f=transformed(roles["osseous-cranium"])
s=IndexedSurface([[p[i] for i in t] for t in f],.005)
for y in [1.58,1.59,1.60,1.61,1.62,1.63,1.64,1.65,1.66,1.67,1.68,1.69,1.70]:
  print(y,[(x,[round(z*1000,1) for z in s.intersections(x,y)]) for x in [0,.016,.032,.048,.06]])
