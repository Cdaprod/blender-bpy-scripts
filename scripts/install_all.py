from _bootstrap import add_repo_src_to_path
add_repo_src_to_path()

from cdaprod_blender.constants import (
    VORONOI_GROUP_NAME,
    VORONOI_MODIFIER_NAME,
    DIAMOND_GROUP_NAME,
    DIAMOND_MODIFIER_NAME,
)
from cdaprod_blender.modifiers import install_modifier
from cdaprod_blender.nodes.voronoi import build_voronoi_group
from cdaprod_blender.nodes.black_diamond import build_black_diamond_group

voronoi_tree = build_voronoi_group()
diamond_tree = build_black_diamond_group()

obj, voronoi_mod = install_modifier(
    VORONOI_GROUP_NAME,
    VORONOI_MODIFIER_NAME,
    voronoi_tree,
)

_, diamond_mod = install_modifier(
    DIAMOND_GROUP_NAME,
    DIAMOND_MODIFIER_NAME,
    diamond_tree,
)

print("=" * 72)
print(f"Object: {obj.name}")
print(f"Installed: {voronoi_mod.name}")
print(f"Installed: {diamond_mod.name}")
print("=" * 72)
