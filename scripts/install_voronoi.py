from _bootstrap import add_repo_src_to_path
add_repo_src_to_path()

from cdaprod_blender.constants import (
    VORONOI_GROUP_NAME,
    VORONOI_MODIFIER_NAME,
)
from cdaprod_blender.modifiers import install_modifier
from cdaprod_blender.nodes.voronoi import build_voronoi_group

tree = build_voronoi_group()
obj, modifier = install_modifier(
    VORONOI_GROUP_NAME,
    VORONOI_MODIFIER_NAME,
    tree,
)

print(f"Installed {modifier.name!r} on {obj.name!r}.")
