import author as a
import native_helpers as h
from registration import records,encode_scene
import json

scope={"thoracic":["lungs","heart"],"abdominopelvic":["intestines","kidneys","male-reproductive"]}
level={"thoracic":1.261,"abdominopelvic":.993}
primary=a.ROOT/"native-b"/"whole"/"export"/(a.SLUG+".10d")
roles=records()
for k,keys in scope.items():
    parent=a.ROOT/"native-l"/"regional-scenes"/k
    bundle=encode_scene(parent/"assembly",primary,{name:roles[name] for name in keys})
    target=parent/"cuts"
    rows=[h.HEADER.replace("# ","// "),'requires [capability("capability.invoke")];']
    key="registered-"+k+"-instance-cut"
    rows.append(a.invoke("instance_cut","manifold.configure_interactive_cutaway",
       '{source:"scene",assembly_key:"outputs/registered-visceral-scene.10d",plane_abcd:'+json.dumps([0,1,0,-level[k]])+'}'))
    h.write_text(target/"source.vibe",h.file_bank(rows,{key+".json":"instance_cut.descriptor"}))
    h.native(target,["produce","--profile","files","--quality-profile","production16","--source",target/"source.vibe",
                                 "--input","scene","hmc",bundle,"--out",target/"source-leaf.hmc",
                                 "--export-dir",target/"export"],target/"produce.log",check=False)
