from cdaprod_blender.constants import (
    VORONOI_GROUP_NAME,
    DIAMOND_GROUP_NAME,
    MASK_ATTRIBUTE_NAME,
)


def test_names_are_stable():
    assert VORONOI_GROUP_NAME.startswith("CDA_GN_")
    assert DIAMOND_GROUP_NAME.startswith("CDA_GN_")
    assert MASK_ATTRIBUTE_NAME == "cda_surface_mask"
