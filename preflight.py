"""Read-only structural GLB triage, intentionally not a conformance validator."""
import json, struct, pathlib, sys

def parse_glb(data):
    if len(data) < 12:
        raise ValueError("short header")
    magic, version, total = struct.unpack_from("<4sII", data)
    if magic != b"glTF" or version != 2 or total != len(data):
        raise ValueError("header magic/version/length")
    offset = 12
    document = None
    while offset < total:
        if total-offset < 8:
            raise ValueError("truncated chunk header")
        size, kind = struct.unpack_from("<I4s", data, offset)
        end = offset + 8 + size
        if size % 4 or end > total:
            raise ValueError("chunk alignment/bounds")
        if offset == 12:
            if kind != b"JSON":
                raise ValueError("first chunk is not JSON")
            document = json.loads(data[offset+8:end].decode("utf-8"))
            if not isinstance(document, dict):
                raise ValueError("JSON root is not object")
        elif kind == b"JSON":
            raise ValueError("duplicate JSON chunk")
        offset = end
    if document is None:
        raise ValueError("missing JSON")
    return document

def entry(rows, index):
    return rows[index] if isinstance(rows,list) and type(index) is int and 0<=index<len(rows) and isinstance(rows[index],dict) else None

def check(data):
    try:
        obj = parse_glb(data)
    except (ValueError,UnicodeError,struct.error) as exc:
        return [{"rule":"GLB-C01","detail":str(exc)}]
    findings=[]
    def mark(rule,detail):
        findings.append({"rule":rule,"detail":detail})
    def arr(name):
        v=obj.get(name,[])
        return v if isinstance(v,list) else []
    supported={"KHR_texture_transform"}
    required=obj.get("extensionsRequired",[])
    if isinstance(required,list):
        for name in required:
            if name not in supported:
                mark("UNVERIFIED_EXTENSION",str(name))
    for mi, mesh in enumerate(arr("meshes")):
        if not isinstance(mesh,dict):
            continue
        for pi, prim in enumerate(mesh.get("primitives",[])):
            if not isinstance(prim,dict) or "material" not in prim:
                continue
            label=f"mesh {mi} primitive {pi}"
            mat=entry(arr("materials"),prim["material"])
            if mat is None:
                mark("GLB-T02",f"{label}: invalid material");continue
            pbr=mat.get("pbrMetallicRoughness",{})
            slots={k:mat[k] for k in ("normalTexture","occlusionTexture","emissiveTexture") if k in mat}
            if isinstance(pbr,dict):
                slots.update({k:pbr[k] for k in ("baseColorTexture","metallicRoughnessTexture") if k in pbr})
            attrs=prim.get("attributes",{})
            for slot, info in slots.items():
                desc=f"{label} {slot}"
                if not isinstance(info,dict):
                    mark("GLB-T02",f"{desc}: invalid texture info");continue
                tex=entry(arr("textures"),info.get("index"))
                if tex is None:
                    mark("GLB-T02",f"{desc}: invalid texture index")
                elif tex.get("extensions"):
                    mark("UNVERIFIED_EXTENSION",f"{desc}: alternate texture sources not checked")
                else:
                    image=entry(arr("images"),tex.get("source"))
                    if image is None:
                        mark("GLB-T02",f"{desc}: invalid image index")
                    elif "uri" in image and not str(image["uri"]).startswith("data:"):
                        mark("GLB-T02",f"{desc}: external URI; package availability not verified (no fetch)")
                    elif "uri" not in image and (entry(arr("bufferViews"),image.get("bufferView")) is None or image.get("mimeType") not in ("image/png","image/jpeg")):
                        mark("GLB-T02",f"{desc}: invalid core embedded image reference")
                uv=info.get("texCoord",0)
                ext=info.get("extensions",{})
                transform=ext.get("KHR_texture_transform",{}) if isinstance(ext,dict) else {}
                if isinstance(transform,dict):
                    uv=transform.get("texCoord",uv)
                uvkey=f"TEXCOORD_{uv}"
                if type(uv) is not int or uv < 0 or not isinstance(attrs,dict) or entry(arr("accessors"),attrs.get(uvkey)) is None:
                    mark("GLB-U03",f"{desc}: missing or invalid {uvkey}")
    return findings

def encode(obj):
    body=json.dumps(obj,separators=(",",":")).encode()
    body+=b" "*(-len(body)%4)
    return struct.pack("<4sII",b"glTF",2,20+len(body))+struct.pack("<I4s",len(body),b"JSON")+body

def fixture(uv=0,uri="data:image/png;base64,synthetic-placeholder"):
    # Metadata-only synthetic triage fixture; intentionally not renderable.
    return {"asset":{"version":"2.0"},"images":[{"uri":uri}],"textures":[{"source":0}],
            "materials":[{"pbrMetallicRoughness":{"baseColorTexture":{"index":0,"texCoord":uv}}}],
            "accessors":[{}],"meshes":[{"primitives":[{"attributes":{"TEXCOORD_0":0},"material":0}]}]}

def examples():
    good=encode(fixture())
    return {"short-transfer":good[:-1],"external-texture":encode(fixture(uri="textures/albedo.png")),
            "missing-uv-set":encode(fixture(uv=1)),"reference-pass":good}

if __name__=="__main__":
    if sys.argv[1:]==["demo"]:
        print(json.dumps({key:check(data) for key,data in examples().items()},indent=2))
    elif len(sys.argv)==2:
        print(json.dumps({"scope":"structural triage, not validation","findings":check(pathlib.Path(sys.argv[1]).read_bytes())},indent=2))
    else:
        sys.exit("usage: python preflight.py demo | file.glb")
