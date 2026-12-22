"""wp-3 as one Creality Print 7.3 project for the colour K1 Max (CFS-C): three plates, grouped by colour.

    python3 -I print/plate_k1max.py          ->  print/wp-3 - K1 Max CFS.3mf

Plate 1  grey      chassis, and the cover face down with its inlay in orange (colour changes in the first two layers only)
Plate 2  orange    pen sleeve, wheel
Plate 3  black     four feet, lift arm

Filament slots: 1 grey, 2 orange, 3 black, all Hyper PLA. 0.20 mm layers, 3 walls, 15 % gyroid, no ironing.
This file is a starting point: open it in Creality Print, check supports and adhesion there, and review the slice
before anything is sent to a printer.
"""
import datetime, json, math, os, sys, uuid, zipfile
import numpy as np, trimesh
from shapely.geometry import MultiPoint, box

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.expanduser("~/desob-mechanisms/emi-iris/cad/creality_template")
SYS = os.path.expanduser("~/Library/Application Support/Creality/Creality Print/7.3/system/Creality")
VERSION = "7.3.0.6157"
BED, EDGE, GAP = 300.0, 6.0, 6.0
MACHINE = "Creality K1 Max_CFS-C 0.4 nozzle"
PROCESS = "0.20mm Standard @Creality K1 Max_CFS-C 0.4 nozzle"
FILAMENT = "Hyper PLA @Creality K1 Max_CFS-C 0.4 nozzle"
COLOURS = ["#D6D6D1", "#FF4F12", "#141518"]            # slot 1 grey, 2 orange, 3 black
COMMON = dict(wall_loops="3", sparse_infill_density="15%", sparse_infill_pattern="gyroid", enable_support="0",
              brim_type="auto_brim", ironing_type="no ironing", enable_prime_tower="1")
OUT = "wp-3 - K1 Max CFS.3mf"
X180 = trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0])
Y90 = trimesh.transformations.rotation_matrix(math.pi / 2, [0, 1, 0])
SUPPORT = dict(enable_support="1", support_type="tree(auto)", support_on_build_plate_only="1")
# name -> (parts: [(stl, slot)], orientation, per-object settings)
OBJECTS = {
    "chassis": ([("chassis", 1)], None, {}),
    "cover": ([("cover_body", 1), ("cover_inlay", 2)], X180, {}),               # face down
    "pen sleeve": ([("pen_sleeve", 2)], None, dict(SUPPORT, brim_type="outer_only", brim_width="5")),   # tab and boss overhang
    "wheel": ([("wheel", 2)], X180, {}),                                         # flat face down
    "lift arm": ([("lift_arm", 3)], Y90, {}),                                    # lying flat
    "foot": ([("foot", 3)], X180, {}),                                           # flat end down, dome up
}
# (object, x, y) per plate
PLATES = [
    [("chassis", 78, 150), ("cover", 222, 150)],
    [("pen sleeve", 95, 150), ("wheel", 205, 150)],
    [("foot", 120, 135), ("foot", 150, 135), ("foot", 120, 165), ("foot", 150, 165), ("lift arm", 185, 150)],
]
META = {"name", "inherits", "from", "type", "instantiation", "setting_id", "filament_id", "description", "renamed_from", "is_custom_defined", "version"}
NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')


def chain(kind, name):
    d = {}
    while name:
        cur = json.load(open(os.path.join(SYS, kind, name + ".json")))
        for k, v in cur.items():
            d.setdefault(k, v)
        name = cur.get("inherits")
    return d


def project_config():
    n = len(COLOURS)
    cfg = json.load(open(os.path.join(TPL, "Metadata/project_settings.config")))
    for kind, name in (("machine", MACHINE), ("process", PROCESS), ("filament", FILAMENT)):
        for k, v in chain(kind, name).items():
            if k in META:
                continue
            if kind == "filament":
                v = (v if isinstance(v, list) else [v]) * n          # one entry per slot
                v = v[:n]
            cfg[k] = [v] if isinstance(cfg.get(k), list) and not isinstance(v, list) else v
    cfg.update(print_settings_id=PROCESS, printer_settings_id=MACHINE, filament_settings_id=[FILAMENT] * n,
               filament_ids=[chain("filament", FILAMENT).get("filament_id", "")] * n, filament_colour=COLOURS,
               default_filament_colour=[""] * n, inherits_group=[""] * (n + 2), version=VERSION,
               flush_volumes_matrix=[("0" if i == j else "280") for i in range(n) for j in range(n)],
               flush_volumes_vector=["140"] * (2 * n), **COMMON)
    cfg["different_settings_to_system"] = [";".join(sorted(COMMON))] + [""] * (n + 1)
    return cfg


def esc(s): return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


def load(name):
    """the object's parts in print orientation, sitting on z=0 and centred in x and y as one piece"""
    parts, turn, _ = OBJECTS[name]
    ms = [trimesh.load(os.path.join(HERE, stl + ".stl")) for stl, _ in parts]
    for m in ms:
        if turn is not None:
            m.apply_transform(turn)
    lo = np.min([m.bounds[0] for m in ms], axis=0); hi = np.max([m.bounds[1] for m in ms], axis=0)
    for m in ms:
        m.apply_translation([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]])
    return ms


def model_xml(meshes, first_id):
    """one file per object; mesh ids must be unique across every file in the project, or the slicer picks the wrong mesh"""
    out = [f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>']
    for i, m in enumerate(meshes, first_id):
        v = "\n".join(f'     <vertex x="{a:.5f}" y="{b:.5f}" z="{c:.5f}"/>' for a, b, c in m.vertices)
        t = "\n".join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
        out.append(f'  <object id="{i}" p:UUID="{uuid.uuid4()}" type="model">\n   <mesh>\n    <vertices>\n{v}\n    </vertices>\n    <triangles>\n{t}\n    </triangles>\n   </mesh>\n  </object>')
    out.append(" </resources>\n <build/>\n</model>\n")
    return "\n".join(out)


def build():
    names = list(OBJECTS)
    meshes = {n: load(n) for n in names}
    cols = math.ceil(math.sqrt(len(PLATES)))
    files, res, items, objs, plates_xml, asm = {}, [], [], [], [], []
    first = {}
    nid = 1
    for i, n in enumerate(names):
        first[n] = nid
        files[f"3D/Objects/object_{i + 1}.model"] = model_xml(meshes[n], nid)
        nid += len(meshes[n])
    oid = 100
    for k, plate in enumerate(PLATES):
        ox, oy = (k % cols) * 1.2 * BED, -(k // cols) * 1.2 * BED
        feet = [(n, MultiPoint(np.vstack([m.vertices[:, :2] for m in meshes[n]]) + [x, y]).convex_hull) for n, x, y in plate]
        bed = box(EDGE, EDGE, BED - EDGE, BED - EDGE)
        for i, (n, f) in enumerate(feet):
            assert bed.contains(f), f"plate {k + 1}: {n} off the bed {f.bounds}"
            for n2, g in feet[i + 1:]:
                assert f.distance(g) >= GAP, f"plate {k + 1}: {n} and {n2} are {f.distance(g):.1f} mm apart"
        inst = []
        count = {}
        for n, x, y in plate:
            oid += 1
            mid = names.index(n) + 1
            parts, _, extra = OBJECTS[n]
            count[n] = count.get(n, 0) + 1
            label = n if sum(1 for p in plate if p[0] == n) == 1 else f"{n} {count[n]}"
            t = f"1 0 0 0 1 0 0 0 1 {x + ox:.4f} {y + oy:.4f} 0"
            comps = "\n".join(f'    <component p:path="/3D/Objects/object_{mid}.model" objectid="{first[n] + j}" p:UUID="{uuid.uuid4()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>' for j in range(len(parts)))
            res.append(f'  <object id="{oid}" p:UUID="{uuid.uuid4()}" type="model">\n   <components>\n{comps}\n   </components>\n  </object>')
            items.append(f'  <item objectid="{oid}" p:UUID="{uuid.uuid4()}" transform="{t}" printable="1"/>')
            meta = "".join(f'    <metadata key="{a}" value="{esc(b)}"/>\n' for a, b in extra.items())
            part_xml = "".join(
                f'    <part id="{first[n] + j - 1}" subtype="normal_part">\n      <metadata key="name" value="{esc(stl)}"/>\n      <metadata key="extruder" value="{slot}"/>\n'
                f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="source_file" value="{esc(stl)}.stl"/>\n'
                f'      <metadata key="source_object_id" value="0"/>\n      <metadata key="source_volume_id" value="{j - 1}"/>\n'
                f'      <mesh_stat edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>\n'
                for j, (stl, slot) in enumerate(parts, 1))
            objs.append(f'  <object id="{oid}">\n    <metadata key="name" value="{esc(label)}"/>\n    <metadata key="extruder" value="{parts[0][1]}"/>\n{meta}{part_xml}  </object>')
            inst.append(f'    <model_instance>\n      <metadata key="object_id" value="{oid}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{oid + 1000}"/>\n    </model_instance>')
            asm.append(f'   <assemble_item object_id="{oid}" instance_id="0" transform="{t}" offset="0 0 0" />')
        plates_xml.append(f'  <plate>\n    <metadata key="plater_id" value="{k + 1}"/>\n    <metadata key="plater_name" value=""/>\n    <metadata key="locked" value="false"/>\n' + "\n".join(inst) + "\n  </plate>")
        gap = min((f.distance(g) for i, (_, f) in enumerate(feet) for _, g in feet[i + 1:]), default=float("nan"))
        print(f"plate {k + 1}: {len(plate)} pieces, closest gap {gap:.1f} mm")
    now = datetime.date.today().isoformat()
    files["3D/3dmodel.model"] = (f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n'
                                 f' <metadata name="Application">Creality_Print V{VERSION} Release</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
                                 f' <metadata name="CreationDate">{now}</metadata>\n <metadata name="ModificationDate">{now}</metadata>\n <metadata name="Title">{esc(OUT[:-4])}</metadata>\n'
                                 f' <resources>\n' + "\n".join(res) + f'\n </resources>\n <build p:UUID="{uuid.uuid4()}">\n' + "\n".join(items) + "\n </build>\n</model>\n")
    files["3D/_rels/3dmodel.model.rels"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
                                            + "".join(f' <Relationship Target="/3D/Objects/object_{i + 1}.model" Id="rel-{i + 1}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n' for i in range(len(names)))
                                            + "</Relationships>\n")
    files["_rels/.rels"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
                            ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n')
    files["[Content_Types].xml"] = open(os.path.join(TPL, "[Content_Types].xml")).read()
    files["Metadata/model_settings.config"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + "\n".join(objs) + "\n" + "\n".join(plates_xml)
                                               + "\n  <assemble>\n" + "\n".join(asm) + "\n  </assemble>\n</config>\n")
    files["Metadata/project_settings.config"] = json.dumps(project_config(), indent=4, ensure_ascii=False)
    files["Metadata/creality.config"] = open(os.path.join(TPL, "Metadata/creality.config")).read().replace("7.2.1.5476", VERSION).replace("2026-09-22", now)
    files["Metadata/slice_info.config"] = open(os.path.join(TPL, "Metadata/slice_info.config")).read().replace("07.02.01.5476", "07.03.00.6157")
    files["Metadata/custom_gcode_per_layer.xml"] = open(os.path.join(TPL, "Metadata/custom_gcode_per_layer.xml")).read()
    dst = os.path.join(HERE, OUT)
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        for n in ["[Content_Types].xml", "_rels/.rels"] + sorted(k for k in files if k not in ("[Content_Types].xml", "_rels/.rels")):
            z.writestr(n, files[n])
    print("wrote", dst)


build()
