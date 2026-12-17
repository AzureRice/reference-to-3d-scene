"""Scene audit for Blender scenes (run inside Blender):

  blender -b scene.blend --python blender_audit.py -- --out audit.json

Reports render settings, object/face counts, collections, cameras, lights, materials,
volume materials, and image-texture nodes (flags external or reference-like images,
i.e. the "fake 3D / pasted reference" red line).
"""
import argparse
import json
import os
import sys

import bpy


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="audit.json")
    ap.add_argument("--refs-dir", default="", help="optional reference directory to flag")
    args = ap.parse_args(argv)

    scene = bpy.context.scene
    rep = {}

    rep["blender"] = bpy.app.version_string
    rep["file"] = bpy.data.filepath
    rep["scene"] = scene.name

    r = scene.render
    engine = r.engine
    rep["render"] = {
        "engine": engine,
        "resolution": [r.resolution_x, r.resolution_y, r.resolution_percentage],
        "file_format": r.image_settings.file_format,
        "film_transparent": bool(r.film_transparent),
    }
    try:
        rep["render"]["view_transform"] = scene.view_settings.view_transform
        rep["render"]["look"] = scene.view_settings.look
        rep["render"]["exposure"] = scene.view_settings.exposure
    except Exception:
        pass
    if engine == "CYCLES":
        c = scene.cycles
        rep["render"].update({
            "samples": c.samples,
            "device": c.device,
            "use_denoising": bool(c.use_denoising),
            "volume_step_rate": getattr(c, "volume_step_rate", None),
            "volume_max_steps": getattr(c, "volume_max_steps", None),
            "max_bounces": c.max_bounces,
        })
    elif engine == "BLENDER_EEVEE_NEXT":
        ee = scene.eevee
        rep["render"].update({"samples": getattr(ee, "taa_render_samples", None),
                              "volumetric_samples": getattr(ee, "volumetric_samples", None)})

    objs = list(scene.objects)
    by_type = {}
    for o in objs:
        by_type[o.type] = by_type.get(o.type, 0) + 1
    rep["objects_by_type"] = by_type

    total_verts = total_polys = total_tris = 0
    for o in objs:
        if o.type == "MESH" and o.data:
            me = o.data
            total_verts += len(me.vertices)
            total_polys += len(me.polygons)
            try:
                me.calc_loop_triangles()
                total_tris += len(me.loop_triangles)
            except Exception:
                pass
    rep["mesh_totals"] = {"verts": total_verts, "polys": total_polys, "tris": total_tris}

    rep["collections"] = {}
    for c in bpy.data.collections:
        rep["collections"][c.name] = {
            "objects": len(c.objects),
            "children": len(c.children),
        }

    rep["cameras"] = []
    for o in objs:
        if o.type == "CAMERA":
            cam = o.data
            rep["cameras"].append({
                "name": o.name,
                "type": cam.type,
                "lens": round(cam.lens, 2),
                "ortho_scale": round(cam.ortho_scale, 2),
                "location": [round(v, 3) for v in o.matrix_world.translation],
                "is_scene_camera": (scene.camera == o),
            })
    rep["scene_camera"] = scene.camera.name if scene.camera else None

    rep["lights"] = []
    for o in objs:
        if o.type == "LIGHT":
            rep["lights"].append({
                "name": o.name, "type": o.data.type,
                "energy": round(o.data.energy, 2),
                "color": [round(v, 3) for v in o.data.color],
            })

    rep["world"] = None
    if scene.world and scene.world.use_nodes:
        node_types = [n.bl_idname for n in scene.world.node_tree.nodes]
        rep["world"] = {"name": scene.world.name, "node_types": node_types}

    # materials and image textures
    mats = []
    image_nodes = []
    volume_mats = []
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            mats.append({"name": m.name, "nodes": 0})
            continue
        types = [n.bl_idname for n in m.node_tree.nodes]
        has_volume = any(t in ("ShaderNodeVolumePrincipled", "ShaderNodeVolumeScatter",
                               "ShaderNodeVolumeAbsorption", "ShaderNodeVolumeInfo") for t in types)
        entry = {"name": m.name, "nodes": len(types), "has_volume": has_volume}
        mats.append(entry)
        if has_volume:
            volume_mats.append(m.name)
        for n in m.node_tree.nodes:
            if n.bl_idname == "ShaderNodeTexImage" and n.image:
                img = n.image
                fp = bpy.path.abspath(img.filepath) if img.filepath else ""
                image_nodes.append({
                    "material": m.name,
                    "image": img.name,
                    "filepath": fp,
                    "packed": bool(img.packed_file),
                    "source": img.source,
                })
    rep["materials"] = mats
    rep["volume_materials"] = volume_mats
    rep["image_textures"] = image_nodes

    refs_dir = os.path.abspath(args.refs_dir) if args.refs_dir else ""
    warnings = []
    for it in image_nodes:
        fp = it["filepath"]
        if it["packed"]:
            continue
        if not fp:
            if it.get("source") in ("FILE", "SEQUENCE"):
                warnings.append("external image texture without filepath: %s (%s)" % (it["image"], it["material"]))
            continue
        if refs_dir and os.path.commonpath([os.path.abspath(fp), refs_dir]) == refs_dir:
            warnings.append("reference image used as texture: %s in %s" % (fp, it["material"]))
        elif not it["packed"]:
            warnings.append("external image texture (not packed): %s in %s" % (fp, it["material"]))
    # fake-3D heuristic: tiny mesh with image texture material
    for o in objs:
        if o.type == "MESH" and len(o.data.polygons) <= 4:
            for slot in o.material_slots:
                m = slot.material
                if m and m.use_nodes and m.node_tree:
                    if any(n.bl_idname == "ShaderNodeTexImage" for n in m.node_tree.nodes):
                        warnings.append("fake-3D suspect: %s (%d faces) uses image texture %s" %
                                        (o.name, len(o.data.polygons), m.name))
    rep["warnings"] = warnings

    out = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    print("AUDIT_FILE", out)
    print("AUDIT_SUMMARY", json.dumps({
        "engine": rep["render"]["engine"],
        "resolution": rep["render"]["resolution"],
        "objects": by_type,
        "tris": total_tris,
        "cameras": len(rep["cameras"]),
        "volume_materials": volume_mats,
        "image_textures": len(image_nodes),
        "warnings": len(warnings),
    }, ensure_ascii=False))
    for w in warnings[:20]:
        print("AUDIT_WARN", w)


if __name__ == "__main__":
    main()
