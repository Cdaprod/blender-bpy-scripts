from _bootstrap import add_repo_src_to_path
add_repo_src_to_path()

import bpy

from cdaprod_blender.constants import (
    GENERATED_GROUP_NAMES,
    GENERATED_MODIFIER_NAMES,
)
from cdaprod_blender.context import active_mesh_object

obj = active_mesh_object()

for mod in list(obj.modifiers):
    if mod.name in GENERATED_MODIFIER_NAMES:
        obj.modifiers.remove(mod)
        print(f"Removed modifier: {mod.name}")

for name in GENERATED_GROUP_NAMES:
    tree = bpy.data.node_groups.get(name)
    if tree is not None and tree.users == 0:
        bpy.data.node_groups.remove(tree)
        print(f"Removed unused node group: {name}")
