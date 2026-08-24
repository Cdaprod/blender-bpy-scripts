from _bootstrap import add_repo_src_to_path
add_repo_src_to_path()

from cdaprod_blender.constants import (
    DIAMOND_GROUP_NAME,
    DIAMOND_MODIFIER_NAME,
)
from cdaprod_blender.modifiers import install_modifier
from cdaprod_blender.nodes.black_diamond import build_black_diamond_group

tree = build_black_diamond_group()
obj, modifier = install_modifier(
    DIAMOND_GROUP_NAME,
    DIAMOND_MODIFIER_NAME,
    tree,
)

print(f"Installed {modifier.name!r} on {obj.name!r}.")
