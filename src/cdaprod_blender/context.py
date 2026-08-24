def require_bpy():
    try:
        import bpy
    except ImportError as exc:
        raise RuntimeError(
            "This module must run inside Blender because it requires bpy."
        ) from exc
    return bpy


def active_mesh_object():
    bpy = require_bpy()
    obj = bpy.context.active_object

    if obj is None:
        raise RuntimeError("No active object. Select a mesh first.")

    if obj.type != "MESH":
        raise RuntimeError(
            f"Active object must be a MESH, got {obj.type!r}."
        )

    return obj
