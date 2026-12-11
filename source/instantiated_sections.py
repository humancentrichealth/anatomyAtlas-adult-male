import author as a
import native_helpers as h
from registration import records
import json

root=a.ROOT/"native-i"/"assembly"
target=a.ROOT/"native-i"/"instantiated-cuts"
roles=list(records())
rows=[h.HEADER.replace("# ","// "),'requires [capability("capability.invoke")];']
items={}
for i,(key,plane,selected) in enumerate([
        ("coronal-cardiopulmonary-and-abdominal-instance-section",[0,0,1,0],["lungs","heart","liver","intestines","kidneys"]),
        ("axial-separate-bilateral-pleural-and-cardiac-instances",[0,1,0,-1.261],["lungs","heart"]),
        ("axial-peritoneal-bowel-intact-instance-section",[0,1,0,-.993],["intestines"])]):
    var="registered_"+str(i)
    slots=[roles.index(k) for k in selected]
    rows.append(a.invoke(var,"manifold.configure_interactive_cutaway","{source:\"scene\",assembly_key:\"outputs/registered-visceral-scene.10d\",plane_abcd:"
                          +json.dumps(plane)+",leaf_slots:"+json.dumps(slots)+"}"))
    items["instantiated-sections/"+key+".json"]=var+".descriptor"
source=target/"source.vibe"
h.write_text(source,h.file_bank(rows,items))
h.native(target,["produce","--profile","files","--quality-profile","production16","--source",source,
                  "--input","scene","hmc",root/"source-leaf.hmc","--out",target/"source-leaf.hmc","--export-dir",target/"export"],target/"produce.log")
