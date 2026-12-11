import sys
from pathlib import Path
import package as p
import native_helpers as h
from named_planes import named_planes
from target_review import check_targets
from release_rights import scan_hmc
r=p.ROOT
s=r/"selection.json"
note=s.with_name("producer-handoff.json")
n=p.read(note)
ticket=r/"supervisor"/"independent-native-field-scope.json"
if ticket.is_file():
    signed=h.pin(ticket,"12f365c1762a908f1d36c7e8329a7cdc1788306cc6ce74608212f4fe21dbffa5")
    if all(x["sha256"]!=signed["sha256"] for x in n["artifacts"]):
        n["artifacts"].append(signed)
    n["targetReviews"][p.a.TARGETS["peritoneal"]]["artifacts"].append(signed)
    h.write_json(note,n,overwrite=True)
row=p.read(s)["rows"][0]
bundle=Path(row["files"]["bundle"]["path"])
ds=p.examine(bundle)
claims={str(Path(x["path"]).resolve()):x["sha256"] for x in n["artifacts"]}
for path,digest in claims.items():
    assert h.sha(Path(path))==digest,path
assert claims[str(s.resolve())]==h.sha(s)
arr=check_targets(p.a.PACKET,n,ds,claims,350,bundle,{k:Path(x["path"]) for k,x in row["files"].items()},(n,))
planes=named_planes(p.a.PACKET,ds,n)
scan_hmc(bundle,check_geometry_calls=True)
print("hashes",h.sha(s),h.sha(note),h.sha(bundle))
print("gates",len(claims),len(planes),{k.split("#")[1]:v["genuineLumenTriangles"] for k,v in arr.items()})
