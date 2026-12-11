# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Seal native primary, measured regional interfaces and constituent scene."""
import json
from pathlib import Path
import sys
import author as a
import native_helpers as h
from registration import records
import measures as measure

ROOT=a.ROOT
RUN=ROOT/"release-integrated-final"
OUT=RUN/"export"
PRIMARY=ROOT/"native-b"/"whole"/"export"
SCENE_REV=sys.argv[1] if len(sys.argv)>1 else "native-l"
SCENE=ROOT/SCENE_REV/"assembly"/"export"
BUNDLE=RUN/(a.SLUG+".hmc")
IRI=a.IRI
sys.path.insert(0,str(a.DISPATCH))
from release_native import native_leaf
from release_sections import examine

SCOPES=dict(somatic="Canonical mesh and coarse signed somatic compartment chart with full-body SKL2. Follow the registered scene member for exact constituent anatomy.",
            scene="Two-tier native instance assembly with content-addressed native leaves, proper motors and positive uniform scale. The normal cutaways preserve the whole-frame context; named high-detail target picks use the registered local carriers.",
            held="Synthetic anatomical reference. Some registered regional donors use comparative anatomy and do not supply individual correspondence. Finite modeled apposition and measured gaps do not establish physio­logical flow or dynamic contact pressure. Clinical release remains held.")
SCOPE=SCOPES["somatic"]+" "+SCOPES["scene"]
OPEN=SCOPES["held"]


def read(path):
    return json.loads(h.fs(path).read_text(encoding="utf-8-sig"))

def bindings(vault,query):
    return json.loads(h.native(RUN,["sparql","--vault",vault,"--query",query,"--format","json","--limit",1000]).stdout)["bindings"]


def semantics(roles,reg):
    p=h.prefixes()
    scene=IRI+"#registered-visceral-scene"
    n3=[
        f'<{IRI}> a a:RegisteredAdultMaleAnatomicalAssembly .',
        f'<{IRI}> rdfs:label "Adult male whole-body native anatomical reference" .',
        f'<{IRI}> dct:creator "Timothy Charles Holborn" .',
        f'<{IRI}> dct:rights {h.quote(h.RIGHTS)} .',
        f'<{IRI}> dct:license <{h.LICENSE_IRI}> .',
        f'<{IRI}> a:engineeringScope {h.quote(SCOPE)} .',
        f'<{IRI}> a:openScope {h.quote(OPEN)} .',
        f'<{IRI}> a:clinicalRelease "held-pending-qualified-review" .',
        f'<{IRI}> a:memberKey "outputs/{a.SLUG}.10d" .',
        f'<{IRI}> a:hasRegisteredNativeScene <{scene}> .',
        f'<{scene}> a:memberKey "outputs/registered-visceral-scene.10d" .',
        f'<{scene}> a:assemblyMode "content-addressed-native-AREF-IOVR-INST" .',
        f'<{scene}> a:coordinateConvention "Positive X anatomical left, positive Y superior, positive Z anterior, metres" .',
        f'<{IRI}#thoracic-pleural-right> a:anatomicallySeparateFrom <{IRI}#thoracic-pleural-left> .',
        f'<{IRI}#thoracic-pleural-right> a:anatomicallySeparateFrom <{IRI}#mediastinal-pericardium> .',
        f'<{IRI}#thoracic-pleural-left> a:anatomicallySeparateFrom <{IRI}#mediastinal-pericardium> .',
        f'<{IRI}#bladder-registered> a:locatedOutsideParietalPeritoneum <{a.TARGETS["peritoneal"]}> .',
        f'<{IRI}#male-reproductive-registered> a:registeredAdjacency <{IRI}#bladder-registered> .',
        f'<{IRI}#brain-registered> a:registeredNeuralJunction <{IRI}#spinal-registered> .',
    ]
    fma="http://purl.org/sig/ont/fma/fma50801"
    uberon="http://purl.obolibrary.org/obo/UBERON_0000955"
    n3.extend(f'<{IRI}#brain-registered> skos:broadMatch <{x}> .' for x in (fma,uberon))
    for key,iri in a.TARGETS.items():
        n3.append(f'<{IRI}> a:hasNamedLumen <{iri}> .')
        value="tissue-occupied-dissection-interface" if key in ("neural","peritoneal") else "separate-right-left-pleural-interfaces-mediastinum-separate"
        n3.append(f'<{iri}> a:compartmentOccupancy "{value}" .')
    for role,r in roles.items():
        member=f"outputs/constituents/{role}.10d"
        entity=f"{IRI}#{role}-registered"
        n3.extend((f'<{scene}> a:hasRegisteredNativeConstituent <{entity}> .',
                   f'<{entity}> a:memberKey "{member}" .',
                   f'<{entity}> dct:source <{r["assetId"]}> .',
                   f'<{entity}> a:sourceSha256 "{r["source"]["sha256"]}" .',
                   f'<{entity}> a:uniformScale "{r["scale"]}"^^xsd:decimal .'))
    for role,r in reg.items():
        key=role if role in ("neural","peritoneal") else "thoracic"
        local=IRI+"#scored-"+role
        n3.extend((f'<{a.TARGETS[key]}> a:hasRegisteredNativeCut <{local}> .',
                   f'<{local}> a:memberKey "outputs/sections/{Path(r["cut"]["path"]).name}" .',
                   f'<{local}> a:sourceSha256 "{r["leaf"]["sha256"]}" .'))
    h.write_text(RUN/"element.n3",p+"\n".join(n3)+"\n")
    h.write_text(RUN/"element.shacl.ttl",p+'''a:AdultMaleShape a sh:NodeShape ; sh:targetClass a:RegisteredAdultMaleAnatomicalAssembly ;
  sh:property a:RegisteredScene, a:ThreeInterfaces, a:CanonicalRights .
a:RegisteredScene a sh:PropertyShape ; sh:path a:hasRegisteredNativeScene ; sh:minCount 1 ; sh:maxCount 1 ; sh:nodeKind sh:IRI .
a:ThreeInterfaces a sh:PropertyShape ; sh:path a:hasNamedLumen ; sh:minCount 3 ; sh:maxCount 3 ; sh:nodeKind sh:IRI .
a:CanonicalRights a sh:PropertyShape ; sh:path dct:license ; sh:minCount 1 ; sh:maxCount 1 ; sh:nodeKind sh:IRI .
''')
    h.write_text(RUN/"element.shex",h.HEADER+f'''PREFIX a: <{h.NS}>
PREFIX dct: <http://purl.org/dc/terms/>
START = @<AdultMale>
<AdultMale> {{ a:hasRegisteredNativeScene IRI ; a:hasNamedLumen IRI {{3}} ; dct:license IRI }}
''')
    h.write_text(RUN/"element.rules.n3",p+'''@forAll <#body>, <#scene>, <#leaf>.
{ <#body> a:hasRegisteredNativeScene <#scene> . <#scene> a:hasRegisteredNativeConstituent <#leaf> . }
=> { <#body> a:hasInstantiatedNativeConstituent <#leaf> . } .
''')
    h.write_text(RUN/"manifest.q42.yaml",h.HEADER+f'''schema: yaml-ld-q42/v2
asset_id: {IRI}
copyright: "{h.RIGHTS}"
license: "{h.LICENSE}"
license_iri: "{h.LICENSE_IRI}"
species: Homo sapiens
geometry_unit: m
strata:
  L0: "Male somatic envelope, native section interfaces and registered organ boundaries"
  L1: "Parented global body SKL2 and external anatomical motors"
  L2: "Measured tissue occupancy in represented native sections"
  L3: "Molecular composition unmeasured"
  L4: "Representative anatomical tissue geometry"
  L5: "Ecology outside scope"
  L6: L6QuantumPhysics
''')
    graph={}
    for vault,term in ((h.VAULT_FMA,fma),(h.VAULT_UBERON,uberon)):
        proof=bindings(vault,f'SELECT ?label WHERE {{ <{term}> <http://www.w3.org/2000/01/rdf-schema#label> ?label . }}')
        assert any(r["?label"].split("@")[0].lower()=="brain" for r in proof),(term,proof)
        graph[term]=dict(source=h.pin(vault),labels=proof,subject=IRI+"#brain-registered",
                         relation="broader, side-neutral human brain class for native bilateral cerebral/medullary chart")
    for name in ("element",a.SLUG):
        file=RUN/(name+".q42")
        if not file.exists():
            h.native(RUN,["compile","--source",RUN/"element.n3","--out",file,"--format","n3"],RUN/(name+"-compile.log"))
        registered=bindings(file,f'SELECT ?leaf ?key WHERE {{ <{IRI}> <{h.NS}hasRegisteredNativeScene> ?s . ?s <{h.NS}hasRegisteredNativeConstituent> ?leaf . ?leaf <{h.NS}memberKey> ?key . }}')
        assert len(registered)==len(roles),(name,len(registered),len(roles))
        target=bindings(file,f'SELECT ?iri ?occupancy WHERE {{ <{IRI}> <{h.NS}hasNamedLumen> ?iri . ?iri <{h.NS}compartmentOccupancy> ?occupancy . }}')
        assert {r["?iri"] for r in target}==set(a.TARGETS.values())
        graph[name]=dict(vault=h.pin(file),nativeConstituents=registered,nativeOccupancies=target)
    h.write_json(RUN/"semantic-parity.json",graph,overwrite=True)
    return ["element.n3","element.shacl.ttl","element.shex","element.rules.n3","manifest.q42.yaml","element.q42",a.SLUG+".q42"]


def addfolder(items,folder):
    for ext in ("*.10d","*.sdfb","controls/*.json","sections/*.json"):
        items.extend((p.relative_to(folder).as_posix(),p) for p in sorted(folder.glob(ext)))
    items.append(("authoring/"+folder.parent.name+".vibe",folder.parent/"source.vibe"))


def package():
    RUN.mkdir(exist_ok=True)
    primary=PRIMARY/(a.SLUG+".10d")
    field=primary.with_suffix(".sdfb")
    native=native_leaf(primary)
    t=h.topology(primary)
    assert native["triangles"]>=6000 and native["innerSdfbSha256"]==h.sha(field) and t["passClosed"]
    x=h.proper_intersections(primary)
    assert not x["properCrossings"]
    roles=records()
    regions=measure.established()
    ib=ROOT/"native-c"/"intestinal-intact-section"/"export"
    intact_cut=next((ib/"sections").glob("*.json"))
    regions["peritoneal"]=measure.peritoneal(intact_cut)
    regions["peritoneal"]["fieldTopologyLimit"]="Independent replay found a raw positive 46-node route to the exterior that intersects the acquired physical wall twice. The registered occupied-section centroid count applies at the stated axial plane. Anatomical fluid patency remains outside this evidence."
    for key,r in regions.items():
        r["compartmentOccupancy"]="tissue-occupied-dissection-interface" if key in ("neural","peritoneal") else "actual distinct pleural recess"
        r["targetIri"]=a.TARGETS[key if key in ("neural","peritoneal") else "thoracic"]
    reg=RUN/"registered-native-occupancy.json"
    h.write_json(reg,dict(primary=h.pin(primary),scope=SCOPES["scene"],regions=regions),overwrite=True)
    stage_scene=SCENE/"registered-visceral-scene.10d"
    placement=RUN/"registered-native-scene.json"
    for role,info in roles.items():
        assert h.sha(SCENE/"constituents"/(role+".10d"))==info["source"]["sha256"],role
    h.write_json(placement,dict(primary=h.pin(primary),scene=h.pin(stage_scene),
                   key="outputs/registered-visceral-scene.10d",constituents=roles),overwrite=True)
    evidence=dict(nativeLeaf=native,nativeMesh=t,nativeCrossings=x,primary=h.pin(primary),field=h.pin(field),
                  occupancy=h.pin(reg),scene=h.pin(placement),clinicalRelease="held-pending-qualified-review")
    topo=RUN/"topology-and-openings.json"
    h.write_json(topo,evidence,overwrite=True)
    pack=[]
    addfolder(pack,PRIMARY)
    for role in ("left","right","neural-intact","neural-dissection","peritoneal"):
        addfolder(pack,measure.folder(role))
    addfolder(pack,ib)
    addfolder(pack,SCENE)
    pack.extend((p.relative_to(SCENE).as_posix(),p) for p in sorted((SCENE/"constituents").glob("*.10d")))
    extra=[ROOT/k for k in ("native-source-inventory.json","registration-containment-final.json","transition-landmarks.json",
                            "native-scene-readback.json","functional-registration-routes.json","native-contact-screen.json")]
    for p in extra:
        if p.exists():
            pack.append(("evidence/"+p.name,p))
    native_regions=ROOT/SCENE_REV/"regional-scenes"
    for regional in sorted(native_regions.glob("*")):
        cutfolder=regional/"cuts"/"export"
        native_folder=regional/"assembly"
        for p in sorted(cutfolder.glob("*.json")):
            pack.append(("instantiated-sections/"+p.name,p))
            pack.append(("instantiated-sections/"+regional.name+"-native-input.hmc",native_folder/"source-leaf.hmc"))
    diagnostic=ROOT/"internal-visualization-release"
    if diagnostic.exists():
        pack.extend(("internal-views/"+p.name,p) for p in sorted(diagnostic.glob("*")) if p.is_file())
    source_docs=[(r.get("authoringProvenance"),role) for role,r in roles.items()]
    for row,role in source_docs:
        if row:
            pack.append(("constituent-authoring/"+role+".vibe",Path(row["path"])))
    pack.extend((p.name,p) for p in (reg,placement,topo))
    pack.extend((key,RUN/key) for key in semantics(roles,regions))
    assert len({k for k,p in pack})==len(pack)
    pack_vibe=RUN/"repack.vibe"
    tags=[]
    args=[]
    for i,(key,path) in enumerate(pack):
        handle=f"retained-{i}"
        kind=path.suffix[1:]
        tags.append(f'{{key:"{key}",kind:"{kind}",input:"{handle}"}}')
        args.extend(("--input",handle,kind,path))
    h.write_text(pack_vibe,h.HEADER.replace("# ","// ")+"let mut asset={files:[\n"+",\n".join(tags)+"]};\n")
    if not BUNDLE.exists():
        h.native(RUN,["produce","--profile","files","--quality-profile","production16","--source",pack_vibe,"--out",BUNDLE,"--export-dir",OUT,*args],RUN/"produce.log")
    members=h.verify_hmc_members(BUNDLE,OUT,[key for key,_ in pack])
    h.write_json(RUN/"hmc-member-sha256.json",dict(bundle=h.pin(BUNDLE),members=members),overwrite=True)
    strict=h.reopen_overlay(RUN,BUNDLE)
    canonical=OUT/(a.SLUG+".10d")
    from assembly_readback import proof as composition_readback
    readback=composition_readback(OUT/"registered-visceral-scene.10d",OUT/"constituents",roles)
    h.write_json(RUN/"canonical-scene-reopen.json",readback,overwrite=True)
    preview=h.preview_overlay(RUN,BUNDLE,canonical)
    h.verify_overlay(RUN)
    assert read(RUN/"verify-outputs.log")["overall_technical_status"]=="pass"
    val=h.validate_overlay(RUN,canonical,evidence)
    files=dict(leaf=canonical,field=canonical.with_suffix(".sdfb"),bundle=BUNDLE,
               elementVault=OUT/"element.q42",structureVault=OUT/(a.SLUG+".q42"))
    views={k:h.pin(preview/(v+"-view-assumed.png")) for k,v in (("front","front"),("side","side"),("threeQuarter","three-quarter"))}
    review=[reg,placement,topo,*[RUN/k for k in ("semantic-parity.json","hmc-member-sha256.json","canonical-scene-reopen.json",
             "native-model-validation-receipt.json","verify-outputs.log","strict-reopen.log","model-parameter-ledger.json")]]
    dct={d["member"]:d for d in examine(BUNDLE)}
    targets={}
    for role,r in regions.items():
        member="outputs/sections/"+Path(r["cut"]["path"]).name
        descriptor=dct[member]
        label=r["targetIri"]
        row=dict(member=member,sourceSha256=r["leaf"]["sha256"],offTargetComponents=0,
                 genuineLumenTriangles=r["qualifiedPositiveTriangles"],excludedBoundaryTriangles=r["excludedBoundaryTriangles"],
                 boundaryComparison=h.pin(reg),scope=r["scope"],mode="enclosed",artifacts=[h.pin(reg),h.pin(placement)])
        assert descriptor["sourceSha256"]==row["sourceSha256"]
        if role in ("neural","peritoneal"):
            imember="outputs/sections/"+Path(r["intactCut"]["path"]).name
            section=dct[imember]
            pick=[q for q in section["picks"] if q["surface_region"]==1]
            assert len(pick)==1 and pick[0]["index_count"]//3>=r["qualifiedIntactTissueTriangles"]
            row.update(mode="occupied-interface",intactPrimarySha256=h.sha(canonical),
                       intactTissueSection=imember,intactTissueIri=pick[0]["iri"],
                       intactTissueSourceSha256=r["intact"]["sha256"],intactRegistrationEvidence=h.pin(reg),
                       qualifiedIntactTissueTriangles=r["qualifiedIntactTissueTriangles"],
                       sameCoordinateInterfaceProof=h.pin(reg),cutawayReceipt=h.pin(reg),radialDepth=[.08,.87])
        if role=="left":
            targets[label]["counterparts"]=[row]
        else:
            targets[label]=row
    planes={name:dict(member="outputs/controls/"+name+".json",
              reason="Exact cardinal whole male somatic landmark plane. Named score paths use the separately registered actual regional sources.") for name in a.EXACT}
    selection=ROOT/"selection.json"
    h.write_json(selection,dict(rows=[dict(job="ADULT-MALE",assetId=IRI,producer=a.PACKET["worker"],scope=SCOPE,openScope=OPEN,
        mode="repaired",packageRoot=ROOT.as_posix(),files={k:h.pin(p) for k,p in files.items()},
        strictHmc=h.pin(strict),threeViews=views,reviewEvidence=[h.pin(p) for p in review])]),overwrite=True)
    paths=[selection,BUNDLE,strict,pack_vibe,preview/"review-receipt.json",*review,*[Path(r["path"]) for r in views.values()],
           *[OUT/key for key,_ in pack],*[ROOT/k for k in ("author.py","male_mantle.py","compartments.py","measures.py","derives.py",
                                                         "registration.py","cranium_registration.py","extremities.py","lower_articulations.py","appendicular.py","package.py","cap_geometry.py","assembly_readback.py","contact_audit.py","route_contacts.py","internal_render.py","geometry_review.py","transition_proof.py")]]
    h.write_json(ROOT/"producer-handoff.json",dict(job="ADULT-MALE",jobIds=["ADULT-MALE"],assetId=IRI,wave=80,
       producer=a.PACKET["worker"],status="engineering-candidate",scope=SCOPE,openScope=[OPEN],packageRoot=ROOT.as_posix(),
       technicalStatus="pass",modelValidationStatus=val["status"],reopenMatch=True,primarySha256=h.sha(canonical),
       targetReviews=targets,planeReviews=planes,registeredNativeScene=h.pin(OUT/"registered-visceral-scene.10d"),
       artifacts=[h.pin(p) for p in dict.fromkeys(paths)]),overwrite=True)

if __name__=="__main__":
    package()

