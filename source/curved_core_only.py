from pathlib import Path
p=Path("derives.py")
s=p.read_text()
s=s.replace('''    plain=original.partition("let sealed")[0]
    def map_section''','''    parts=("cord_outer","central_ependyma","dura_exterior","arachnoid_interface",
           "rostral_dissection_dural_rim","caudal_s2_dissection_dural_rim")
    elements=[line for line in original.splitlines() if line.startswith(tuple("let "+k+" " for k in parts))]
    assert len(elements)==len(parts)
    assembly=a.invoke("chart","manifold.sweep_assembly_profile","{parts:["+
                     ",".join(f'{{key:"{k}",mesh:{k}}}' for k in parts)+"]}")
    plain="\\n".join([h.HEADER.replace("# ","// "),'requires [capability("capability.invoke")];',*elements,assembly])
    def map_section''')
s=s.replace('h.run_source(ROOT/"native-b"/role,proxy)','h.run_source(ROOT/("native-c" if role=="curved-neural" else "native-b")/role,proxy)')
p.write_text(s)
