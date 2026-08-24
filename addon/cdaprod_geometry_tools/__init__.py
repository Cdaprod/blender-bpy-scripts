bl_info = {
    "name": "CDAProd Geometry Tools",
    "author": "Cdaprod",
    "version": (0, 1, 0),
    "blender": (4, 0, 0),
    "location": "View3D > Sidebar > CDAProd",
    "description": "Voronoi and Black Diamond Geometry Nodes tools.",
    "category": "Object",
}

from . import operators, panel


def register():
    operators.register()
    panel.register()


def unregister():
    panel.unregister()
    operators.unregister()
