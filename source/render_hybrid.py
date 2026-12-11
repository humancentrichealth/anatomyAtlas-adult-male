import author as a
import native_helpers as h
from pathlib import Path
r=a.ROOT/"native-a"/"assembly"
d=r/"hardware-b"
rows=[h.HEADER.replace("# ","// "),'requires [capability("capability.invoke")];',
 a.invoke("view","radiance.render_gpu_hybrid",'{source:"bundle",entry:"outputs/registered-visceral-scene.10d",resolution:[960,960],camera:{yaw_rad:0,pitch_rad:0.00,zoom:2.25,target:[0,1.1,0]},clear_linear_rgba:[0.12,0.14,0.18,1]}'),
 a.invoke("png","radiance.encode_rgba_png","{image:view.radiance}"),
 'let mut asset={files:[{key:"internal.png",resource:png}]};']
src=d/"source.vibe"
h.write_text(src,"\n".join(rows)+"\n")
h.native(d,["produce","--profile","files","--quality-profile","production16","--source",src,"--input","bundle","hmc",r/"source-leaf.hmc","--out",d/"hardware.hmc","--export-dir",d/"export"],d/"produce.log")
