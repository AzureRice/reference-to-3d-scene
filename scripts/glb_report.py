#!/usr/bin/env python3
"""GLB report (stdlib only): size, triangles, textures, animations, extensions.

Usage:
  python glb_report.py model.glb [more.glb ...] [--json report.json] [--budget-tris 300000]

Useful before/after a Three.js delivery to check triangle budget, self-contained
images, animation clips and whether Draco/KTX2 extensions are used.
"""
import argparse
import json
import os
import struct
import sys

GLB_MAGIC = b"glTF"
JSON_CHUNK = 0x4E4F534A
BIN_CHUNK = 0x004E4942


def read_glb(path):
    with open(path, "rb") as f:
        data = f.read()
    if len(data) < 12:
        raise ValueError("file too small to be GLB: %s" % path)
    magic, version, length = struct.unpack_from("<4sII", data, 0)
    if magic != GLB_MAGIC:
        raise ValueError("not a binary glTF (missing glTF magic): %s" % path)
    off = 12
    gltf = None
    bin_len = 0
    end = min(length, len(data))
    while off + 8 <= end:
        clen, ctype = struct.unpack_from("<II", data, off)
        off += 8
        chunk = data[off:off + clen]
        off += clen
        if ctype == JSON_CHUNK:
            gltf = json.loads(chunk.decode("utf-8"))
        elif ctype == BIN_CHUNK:
            bin_len = len(chunk)
    if gltf is None:
        raise ValueError("no JSON chunk: %s" % path)
    return gltf, len(data), bin_len


def accessor_count(gltf, idx):
    if idx is None:
        return 0
    acc = gltf.get("accessors", [])[idx]
    return int(acc.get("count", 0))


def analyse(path, budget_tris=None):
    gltf, size, bin_len = read_glb(path)
    accessors = gltf.get("accessors", [])
    meshes = gltf.get("meshes", [])
    tris = verts = prims = 0
    for m in meshes:
        for p in m.get("primitives", []):
            prims += 1
            mode = p.get("mode", 4)
            attrs = p.get("attributes", {})
            if "POSITION" in attrs:
                verts += accessor_count(gltf, attrs["POSITION"])
            if mode == 4:  # TRIANGLES
                if "indices" in p:
                    tris += accessor_count(gltf, p["indices"]) // 3
                elif "POSITION" in attrs:
                    tris += accessor_count(gltf, attrs["POSITION"]) // 3

    images = gltf.get("images", [])
    external = [im.get("uri") for im in images if im.get("uri") and not str(im.get("uri")).startswith("data:")]
    embedded = len(images) - len(external)

    anims = []
    for a in gltf.get("animations", []):
        tmax = 0.0
        for s in a.get("samplers", []):
            acc = accessors[s["input"]] if "input" in s else {}
            if acc.get("max"):
                tmax = max(tmax, float(acc["max"][0]))
        anims.append({"name": a.get("name", "<unnamed>"),
                      "duration_s": round(tmax, 3),
                      "channels": len(a.get("channels", []))})

    rep = {
        "file": os.path.abspath(path),
        "size_mb": round(size / 1048576.0, 2),
        "bin_mb": round(bin_len / 1048576.0, 2),
        "generator": gltf.get("asset", {}).get("generator"),
        "version": gltf.get("asset", {}).get("version"),
        "scenes": len(gltf.get("scenes", [])),
        "nodes": len(gltf.get("nodes", [])),
        "meshes": len(meshes),
        "primitives": prims,
        "triangles": tris,
        "vertices": verts,
        "materials": len(gltf.get("materials", [])),
        "textures": len(gltf.get("textures", [])),
        "images": len(images),
        "images_embedded": embedded,
        "images_external": external,
        "animations": anims,
        "skins": len(gltf.get("skins", [])),
        "cameras": len(gltf.get("cameras", [])),
        "extensions": sorted(gltf.get("extensionsUsed", [])),
    }
    notes = []
    if external:
        notes.append("external image URIs: %s" % ", ".join(str(u) for u in external[:5]))
    if "KHR_draco_mesh_compression" in rep["extensions"]:
        notes.append("Draco geometric compression used -> needs DRACOLoader + decoder")
    if "KHR_texture_basisu" in rep["extensions"]:
        notes.append("KTX2/Basis textures used -> needs KTX2Loader + transcoder")
    if "EXT_meshopt_compression" in rep["extensions"]:
        notes.append("meshopt compression used -> needs MeshoptDecoder")
    if budget_tris and tris > budget_tris:
        notes.append("triangles %d exceed budget %d" % (tris, budget_tris))
    rep["notes"] = notes
    return rep


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--json", dest="json_out", default="")
    ap.add_argument("--budget-tris", type=int, default=0)
    args = ap.parse_args(argv)
    reports = []
    for f in args.files:
        try:
            r = analyse(f, args.budget_tris or None)
        except Exception as exc:  # noqa: BLE001
            print("ERROR %s: %s" % (f, exc), file=sys.stderr)
            continue
        reports.append(r)
        print("%s | %.2f MB | %d tris | %d verts | %d mats | %d imgs (%d embedded) | %d anims | ext=%s" % (
            os.path.basename(f), r["size_mb"], r["triangles"], r["vertices"], r["materials"],
            r["images"], r["images_embedded"], len(r["animations"]), ",".join(r["extensions"]) or "-"))
        for a in r["animations"]:
            print("   anim: %s %.2fs %d ch" % (a["name"], a["duration_s"], a["channels"]))
        for n in r["notes"]:
            print("   note:", n)
    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump(reports, fh, ensure_ascii=False, indent=1)
        print("report:", args.json_out)
    return 0 if reports else 1


if __name__ == "__main__":
    raise SystemExit(main())
