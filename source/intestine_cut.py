import author as a
import native_helpers as h
import measures as m
from registration import records
from pathlib import Path
import json
root=a.ROOT/"native-c"/"intestinal-intact-section"
b=records()["intestines"]
base=Path(b["source"]["path"])
s=b["scale"]
y0=b["translationM"][1]
l=[0,1,0,-(.993-y0)/s]
rows=[h.HEADER.replace("# ","// "),'requires [capability("capability.invoke")];',
a.invoke("cut","manifold.configure_interactive_cutaway","{source:\"intestine\",plane_abcd:"+json.dumps(l)+"}"),
'let mut asset={files:[{key:"sections/axial-registered-intact-intestinal-pelvic-wall.json",resource:cut.descriptor}]};']
src=root/"source.vibe"
h.write_text(src,"\n".join(rows)+"\n")
if not (root/"source-leaf.hmc").exists():
    h.native(root,["produce","--profile","files","--quality-profile","production16","--source",src,
                   "--input","intestine","10d",base,"--out",root/"source-leaf.hmc","--export-dir",root/"export"],root/"produce.log")
p=root/"export"/"sections"/"axial-registered-intact-intestinal-pelvic-wall.json"
print(m.peritoneal(p),flush=True)

