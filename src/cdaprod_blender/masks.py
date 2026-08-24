from .context import active_mesh_object, require_bpy
from .constants import MASK_ATTRIBUTE_NAME


def store_selected_faces(attribute_name=MASK_ATTRIBUTE_NAME):
    bpy = require_bpy()
    import bmesh

    obj = active_mesh_object()

    if obj.mode != "EDIT":
        raise RuntimeError(
            "Enter Edit Mode and select one or more faces first."
        )

    mesh = obj.data
    bm = bmesh.from_edit_mesh(mesh)
    bm.faces.ensure_lookup_table()

    selected = [bool(face.select) for face in bm.faces]
    bmesh.update_edit_mesh(mesh)

    bpy.ops.object.mode_set(mode="OBJECT")

    attr = mesh.attributes.get(attribute_name)
    if attr is not None and (attr.domain != "FACE" or attr.data_type != "BOOLEAN"):
        mesh.attributes.remove(attr)
        attr = None

    if attr is None:
        attr = mesh.attributes.new(
            name=attribute_name,
            type="BOOLEAN",
            domain="FACE",
        )

    if len(attr.data) != len(mesh.polygons):
        raise RuntimeError(
            "Mask attribute length does not match polygon count."
        )

    for index, state in enumerate(selected):
        attr.data[index].value = state

    bpy.ops.object.mode_set(mode="EDIT")
    return sum(selected)


def clear_mask(attribute_name=MASK_ATTRIBUTE_NAME):
    obj = active_mesh_object()
    attr = obj.data.attributes.get(attribute_name)

    if attr is None:
        return False

    obj.data.attributes.remove(attr)
    return True
