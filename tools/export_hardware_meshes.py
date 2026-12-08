"""Export sink and faucet SketchUp models into phone preview meshes."""
import ctypes
import json
from ctypes import POINTER, Structure, c_char_p, c_double, c_int, c_size_t, c_ubyte, c_void_p
from pathlib import Path

DLL = ctypes.CDLL(r"C:\Program Files\SketchUp\SketchUp 2024\SketchUpAPI.dll")
SINK = Path(r"C:\Users\user\AppData\Roaming\SketchUp\SketchUp 2024\SketchUp\Plugins\vrz_lower_cabinet_step_final_v140\hardware\sinks\sink_calmf.skp")
FAUCET = Path(r"C:\Users\user\AppData\Roaming\SketchUp\SketchUp 2024\SketchUp\Plugins\vrz_lower_cabinet_step_final_v140\hardware\sinks\Faucet.skp")
OUT = Path(__file__).resolve().parents[1]


class Ref(Structure):
    _fields_ = [("ptr", c_void_p)]


class SUString(Structure):
    _fields_ = [("ptr", c_void_p)]


class SUPoint3D(Structure):
    _fields_ = [("x", c_double), ("y", c_double), ("z", c_double)]


class SUColor(Structure):
    _fields_ = [("red", c_ubyte), ("green", c_ubyte), ("blue", c_ubyte), ("alpha", c_ubyte)]


class SUTransformation(Structure):
    _fields_ = [("values", c_double * 16)]


def bind(name, restype, argtypes):
    fn = getattr(DLL, name)
    fn.restype = restype
    fn.argtypes = argtypes
    return fn


SUInitialize = bind("SUInitialize", None, [])
SUModelCreateFromFile = bind("SUModelCreateFromFile", c_int, [POINTER(Ref), c_char_p])
SUModelGetEntities = bind("SUModelGetEntities", c_int, [Ref, POINTER(Ref)])
SUModelRelease = bind("SUModelRelease", c_int, [POINTER(Ref)])
SUEntitiesGetNumFaces = bind("SUEntitiesGetNumFaces", c_int, [Ref, POINTER(c_size_t)])
SUEntitiesGetFaces = bind("SUEntitiesGetFaces", c_int, [Ref, c_size_t, POINTER(Ref), POINTER(c_size_t)])
SUEntitiesGetNumGroups = bind("SUEntitiesGetNumGroups", c_int, [Ref, POINTER(c_size_t)])
SUEntitiesGetGroups = bind("SUEntitiesGetGroups", c_int, [Ref, c_size_t, POINTER(Ref), POINTER(c_size_t)])
SUEntitiesGetNumInstances = bind("SUEntitiesGetNumInstances", c_int, [Ref, POINTER(c_size_t)])
SUEntitiesGetInstances = bind("SUEntitiesGetInstances", c_int, [Ref, c_size_t, POINTER(Ref), POINTER(c_size_t)])
SUGroupGetEntities = bind("SUGroupGetEntities", c_int, [Ref, POINTER(Ref)])
SUGroupGetTransform = bind("SUGroupGetTransform", c_int, [Ref, POINTER(SUTransformation)])
SUComponentInstanceGetDefinition = bind("SUComponentInstanceGetDefinition", c_int, [Ref, POINTER(Ref)])
SUComponentInstanceGetTransform = bind("SUComponentInstanceGetTransform", c_int, [Ref, POINTER(SUTransformation)])
SUComponentDefinitionGetEntities = bind("SUComponentDefinitionGetEntities", c_int, [Ref, POINTER(Ref)])
SUComponentDefinitionGetName = bind("SUComponentDefinitionGetName", c_int, [Ref, POINTER(SUString)])
SUStringCreate = bind("SUStringCreate", c_int, [POINTER(SUString)])
SUStringGetUTF8Length = bind("SUStringGetUTF8Length", c_int, [SUString, POINTER(c_size_t)])
SUStringGetUTF8 = bind("SUStringGetUTF8", c_int, [SUString, c_size_t, c_char_p, POINTER(c_size_t)])
SUMeshHelperCreate = bind("SUMeshHelperCreate", c_int, [POINTER(Ref), Ref])
SUMeshHelperRelease = bind("SUMeshHelperRelease", c_int, [POINTER(Ref)])
SUMeshHelperGetNumVertices = bind("SUMeshHelperGetNumVertices", c_int, [Ref, POINTER(c_size_t)])
SUMeshHelperGetVertices = bind("SUMeshHelperGetVertices", c_int, [Ref, c_size_t, POINTER(SUPoint3D), POINTER(c_size_t)])
SUMeshHelperGetNumTriangles = bind("SUMeshHelperGetNumTriangles", c_int, [Ref, POINTER(c_size_t)])
SUMeshHelperGetVertexIndices = bind("SUMeshHelperGetVertexIndices", c_int, [Ref, c_size_t, POINTER(c_size_t), POINTER(c_size_t)])
SUFaceGetFrontMaterial = bind("SUFaceGetFrontMaterial", c_int, [Ref, POINTER(Ref)])
SUMaterialGetColor = bind("SUMaterialGetColor", c_int, [Ref, POINTER(SUColor)])
SUDrawingElementGetHidden = bind("SUDrawingElementGetHidden", c_int, [Ref, POINTER(ctypes.c_bool)])

IDENTITY = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]


def mul(a, b):
    out = [0.0] * 16
    for col in range(4):
        for row in range(4):
            out[col * 4 + row] = sum(a[k * 4 + row] * b[col * 4 + k] for k in range(4))
    return out


def apply(m, x, y, z):
    return (
        (m[0] * x + m[4] * y + m[8] * z + m[12]) * 25.4,
        (m[1] * x + m[5] * y + m[9] * z + m[13]) * 25.4,
        (m[2] * x + m[6] * y + m[10] * z + m[14]) * 25.4,
    )


def text_of(defn):
    raw = SUString()
    SUStringCreate(ctypes.byref(raw))
    SUComponentDefinitionGetName(defn, ctypes.byref(raw))
    length = c_size_t(0)
    SUStringGetUTF8Length(raw, ctypes.byref(length))
    buf = ctypes.create_string_buffer(length.value + 1)
    written = c_size_t(0)
    SUStringGetUTF8(raw, length.value + 1, buf, ctypes.byref(written))
    return buf.value.decode("utf-8", "replace")


def count_of(fn, ref):
    count = c_size_t(0)
    fn(ref, ctypes.byref(count))
    return count.value


def list_of(count_fn, get_fn, ref):
    count = count_of(count_fn, ref)
    if not count:
        return []
    items = (Ref * count)()
    got = c_size_t(0)
    get_fn(ref, count, items, ctypes.byref(got))
    return list(items[: got.value])


def face_color(face, fallback):
    material = Ref()
    if SUFaceGetFrontMaterial(face, ctypes.byref(material)) != 0 or not material.ptr:
        return fallback
    color = SUColor()
    if SUMaterialGetColor(material, ctypes.byref(color)) != 0:
        return fallback
    return f"#{color.red:02x}{color.green:02x}{color.blue:02x}"


def hidden(face):
    flag = ctypes.c_bool(False)
    if SUDrawingElementGetHidden(face, ctypes.byref(flag)) != 0:
        return False
    return bool(flag.value)


def collect(entities, transform, fallback, buckets):
    for face in list_of(SUEntitiesGetNumFaces, SUEntitiesGetFaces, entities):
        if hidden(face):
            continue
        helper = Ref()
        if SUMeshHelperCreate(ctypes.byref(helper), face) != 0:
            continue
        vertex_count = count_of(SUMeshHelperGetNumVertices, helper)
        triangle_count = count_of(SUMeshHelperGetNumTriangles, helper)
        if vertex_count and triangle_count:
            vertices = (SUPoint3D * vertex_count)()
            got_v = c_size_t(0)
            SUMeshHelperGetVertices(helper, vertex_count, vertices, ctypes.byref(got_v))
            indices = (c_size_t * (triangle_count * 3))()
            got_i = c_size_t(0)
            SUMeshHelperGetVertexIndices(helper, triangle_count * 3, indices, ctypes.byref(got_i))
            color = face_color(face, fallback)
            dest = buckets.setdefault(color, [])
            for index in indices[: got_i.value]:
                point = vertices[index]
                dest.extend(apply(transform, point.x, point.y, point.z))
        SUMeshHelperRelease(ctypes.byref(helper))
    for group in list_of(SUEntitiesGetNumGroups, SUEntitiesGetGroups, entities):
        nested = Ref()
        local = SUTransformation()
        SUGroupGetEntities(group, ctypes.byref(nested))
        SUGroupGetTransform(group, ctypes.byref(local))
        collect(nested, mul(transform, list(local.values)), fallback, buckets)
    for instance in list_of(SUEntitiesGetNumInstances, SUEntitiesGetInstances, entities):
        definition = Ref()
        nested = Ref()
        local = SUTransformation()
        SUComponentInstanceGetDefinition(instance, ctypes.byref(definition))
        SUComponentDefinitionGetEntities(definition, ctypes.byref(nested))
        SUComponentInstanceGetTransform(instance, ctypes.byref(local))
        collect(nested, mul(transform, list(local.values)), fallback, buckets)


def open_model(path):
    model = Ref()
    code = SUModelCreateFromFile(ctypes.byref(model), str(path).encode("utf-8"))
    if code != 0:
        raise RuntimeError(f"{path.name} open failed: {code}")
    entities = Ref()
    SUModelGetEntities(model, ctypes.byref(entities))
    return model, entities


def quantize(values):
    rounded = []
    for index, value in enumerate(values):
        number = round(value, 2)
        if abs(number) < 0.005:
            number = 0
        rounded.append(number)
    return rounded


def bounds(values):
    xs, ys, zs = values[0::3], values[1::3], values[2::3]
    return {
        "x": [round(min(xs), 1), round(max(xs), 1)],
        "y": [round(min(ys), 1), round(max(ys), 1)],
        "z": [round(min(zs), 1), round(max(zs), 1)],
        "triangles": len(values) // 9,
    }


def root_instances(entities):
    found = []
    for instance in list_of(SUEntitiesGetNumInstances, SUEntitiesGetInstances, entities):
        definition = Ref()
        nested = Ref()
        local = SUTransformation()
        SUComponentInstanceGetDefinition(instance, ctypes.byref(definition))
        SUComponentDefinitionGetEntities(definition, ctypes.byref(nested))
        SUComponentInstanceGetTransform(instance, ctypes.byref(local))
        found.append((text_of(definition), nested, list(local.values)))
    return found


def main():
    SUInitialize()
    model, entities = open_model(SINK)
    labels = {
        "SINK630": "Campoforte 630", "SINK730": "Campoforte 730", "SINK830": "Campoforte 830",
        "SINK860": "Campoforte 860", "SINK960": "Campoforte 960"
    }
    sinks = {}
    for name, nested, transform in root_instances(entities):
        buckets = {}
        collect(nested, transform, "#c5ccd3", buckets)
        meshes = [{"color": color, "positions": quantize(values)} for color, values in buckets.items() if values]
        flat = [n for mesh in meshes for n in mesh["positions"]]
        cx = (min(flat[0::3]) + max(flat[0::3])) / 2
        cy = (min(flat[1::3]) + max(flat[1::3])) / 2
        top = max(flat[2::3])
        for mesh in meshes:
            points = mesh["positions"]
            for index in range(0, len(points), 3):
                points[index] = round(points[index] - cx, 2)
                points[index + 1] = round(points[index + 1] - cy, 2)
                points[index + 2] = round(points[index + 2] - top, 2)
        sinks[labels.get(name, name)] = meshes
        flat = [n for mesh in meshes for n in mesh["positions"]]
        print(labels.get(name, name), bounds(flat), meshes[0]["color"])
    SUModelRelease(ctypes.byref(model))

    model, entities = open_model(FAUCET)
    buckets = {}
    collect(entities, IDENTITY, "#e7ebef", buckets)
    faucet = [{"color": color, "positions": quantize(values)} for color, values in buckets.items() if values]
    flat = [n for mesh in faucet for n in mesh["positions"]]
    print("faucet", bounds(flat), "colors", [(m["color"], len(m["positions"]) // 9) for m in faucet])
    SUModelRelease(ctypes.byref(model))

    sink_path = OUT / "vrz_hardware_sink.js"
    faucet_path = OUT / "vrz_hardware_faucet.js"
    sink_path.write_text("window.VRZ_HARDWARE_SINKS=" + json.dumps(sinks, separators=(",", ":")) + ";\n", encoding="utf-8")
    faucet_path.write_text("window.VRZ_HARDWARE_FAUCET=" + json.dumps(faucet, separators=(",", ":")) + ";\n", encoding="utf-8")
    print("wrote", sink_path.stat().st_size, faucet_path.stat().st_size)


if __name__ == "__main__":
    main()
