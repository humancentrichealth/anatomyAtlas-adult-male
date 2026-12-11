from pathlib import Path
from struct import pack
from math import sin,cos,sqrt
from array import array
import zlib
import native_helpers as h
import author as a
from registration import records
from assembly_readback import proof

COLORS={
    "brain":(187,142,114),"spinal":(198,171,133),"heart":(181,91,91),"lungs":(163,128,133),
    "liver":(160,99,79),"pancreas":(191,150,103),"stomach":(181,139,105),"intestines":(176,138,110),
    "male-reproductive":(183,141,135),"kidneys":(157,95,97),"bladder":(179,147,105),
    "costal-cage":(212,208,191),"osseous-cranium":(209,202,187),"cervical-bones":(209,202,187),
    "thoracic-bones":(209,202,187),"lumbar-bones":(209,202,187),"forearm-arm":(209,202,187),
    "hip-knee-shanks":(209,202,187),"hand-bones":(209,202,187),"foot-bones":(209,202,187),
    "arterial-tree":(204,85,77),"venous-tree":(99,132,170)
}
VIS=[*COLORS]
ALL=a.ROOT/"native-l"/"assembly"/"export"
scene=ALL/"registered-visceral-scene.10d"
audit=proof(scene, ALL/"constituents", records())
target=a.ROOT/"internal-visualization-release"
target.mkdir(exist_ok=True)
w,hgt=780,1100
base=(30,36,43)


def encode_png(rgb):
    def chunk(code,data):
        return pack(">I",len(data))+code+data+pack(">I",zlib.crc32(code+data))
    rows=b"".join(b"\0"+rgb[y*w*3:(y+1)*w*3] for y in range(hgt))
    return (b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",pack(">II5B",w,hgt,8,2,0,0,0))
        +chunk(b"IDAT",zlib.compress(rows,8))+chunk(b"IEND",b""))


def render(key,yaw,components,frame):
    scale,cy=frame
    xy=bytearray(base*(w*hgt))
    depth=array("f",[-1000.])*(w*hgt)
    triangles=0
    S,C=sin(yaw),cos(yaw)
    for name in components:
        rec=audit["checks"][name]
        source=ALL/"constituents"/(name+".10d")
        _,xyz,f,_=h.mesh_data(source)
        sc=rec["nativeScale"]
        M=rec["nativeMotor"]
        assert list(M[:4])==[1.,0.,0.,0.] and M[7]==0.
        def screen(point):
            x,y,z=[sc*v-2*M[4+i] for i,v in enumerate(point)]
            u=x*C-z*S
            d=x*S+z*C
            return w*.5+scale*u,hgt*.5-scale*(y-cy),d
        allp=[screen(p) for p in xyz]
        color=COLORS[name]
        for ai,bi,ci in f:
            A,B,Cp=allp[ai],allp[bi],allp[ci]
            x,y,z=A
            x1,y1,z1=B; x2,y2,z2=Cp
            dx=x1-x; dy=y1-y; sx=x2-x; sy=y2-y
            D=dx*sy-dy*sx
            if abs(D)<.07:
                continue
            xmin=max(0,int(min(x,x1,x2))); xmax=min(w-1,int(max(x,x1,x2))+1)
            ymin=max(0,int(min(y,y1,y2))); ymax=min(hgt-1,int(max(y,y1,y2))+1)
            if xmax<xmin or ymax<ymin:
                continue
            ez=(z1-z)*scale; fz=(z2-z)*scale
            nx=dy*fz-ez*sy; ny=ez*sx-dx*fz
            norm=sqrt(nx*nx+ny*ny+D*D)
            shade=.49+.51*abs((D+.42*nx-.30*ny)/(norm*1.124))
            c=bytes(min(255,round(q*shade)) for q in color)
            for j in range(ymin,ymax+1):
                oy=j+.5-y
                for i in range(xmin,xmax+1):
                    ox=i+.5-x
                    u=(ox*sy-oy*sx)/D
                    v=(dx*oy-dy*ox)/D
                    if min(u,v)<0 or u+v>1:
                        continue
                    k=j*w+i
                    zz=z+u*(z1-z)+v*(z2-z)
                    if zz>depth[k]:
                        depth[k]=zz
                        xy[3*k:3*k+3]=c
            triangles+=1
    output=target/(key+".png")
    h.fs(output).write_bytes(encode_png(bytes(xy)))
    return dict(image=h.pin(output),nativeScene=h.pin(scene),includedNativeLeafSlots=[audit["checks"][k] for k in components],
                camera=dict(yawRad=yaw,pixelsPerMeter=scale,centerYM=cy),submittedPhysicalTriangles=triangles)

if __name__=="__main__":
    plates={
        "intrinsic-native-visceral-anterior":render("intrinsic-native-visceral-anterior",.13,
           [k for k in VIS if k not in ("costal-cage","osseous-cranium")],(580,1.02)),
        "craniospinal-thoracic-pelvic-native-oblique":render("craniospinal-thoracic-pelvic-native-oblique",.46,
           [k for k in VIS if k not in ("costal-cage","osseous-cranium","arterial-tree","venous-tree",
                                       "hand-bones","foot-bones","forearm-arm","hip-knee-shanks")],(1015,1.25))}
    h.write_json(target/"view-receipt.json",dict(renderer="Independent CPU diagnostic raster of exactly decoded native triangular leaves and read-back AREF/IOVR motors. Native signed cutaways and the source scene are emitted separately.",views=plates),overwrite=True)
