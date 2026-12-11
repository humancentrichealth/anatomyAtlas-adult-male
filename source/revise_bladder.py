from pathlib import Path
p=Path("derives.py")
s=p.read_text()
start=s.index("def bladder():")
end=s.index("\n\nif __name__",start)
s=s[:start]+'''def bladder():
    from runpy import run_path
    base=run_path(str(BLADDER.parents[3]/"author.py"))
    native_shape=base["bladder_sections"]
    outside=native_shape([l for l in base["OUTER"] if l[0]>=-31],True)
    opening=native_shape([l for l in base["INNER"] if l[0]>=-30],False)
    rows=[h.HEADER.replace("# ","// "),'requires [capability("capability.invoke")];']
    for k,profile in (("vesical_outer_wall",outside),("bladder_cavity",opening)):
        rows.append(a.invoke(k,"manifold.loft","{sections:"+json.dumps(profile)+',interpolation:"cubic",samples:2,caps:true}'))
    rows.append(a.invoke("bladder_wall","manifold.boolean_3d",'{a:vesical_outer_wall,b:bladder_cavity,op:"difference"}'))
    rows.append(a.invoke("bladder_leaf","manifold.compile_10d",f'{{mesh:bladder_wall,entity_iri:"{a.IRI}#registered-bladder-only"}}'))
    return h.file_bank(rows,{"bladder-only.10d":"bladder_leaf"})
'''+s[end:]
p.write_text(s)
