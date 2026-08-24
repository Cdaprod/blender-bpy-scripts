from ..constants import MASK_ATTRIBUTE_NAME, VORONOI_GROUP_NAME
from ..geometry_nodes import (
    ensure_geometry_tree,
    group_io,
    input_socket,
    link,
    new_named_boolean_attribute,
    new_socket,
)


def build_voronoi_group():
    tree = ensure_geometry_tree(VORONOI_GROUP_NAME)
    nodes = tree.nodes
    links = tree.links

    new_socket(tree, "Geometry", "INPUT", "NodeSocketGeometry")
    new_socket(tree, "Geometry", "OUTPUT", "NodeSocketGeometry")

    new_socket(
        tree, "Scale", "INPUT", "NodeSocketFloat",
        default=4.0, min_value=0.05, max_value=50.0,
        description="Voronoi cell density."
    )
    new_socket(
        tree, "Depth", "INPUT", "NodeSocketFloat",
        default=0.02, min_value=-1.0, max_value=1.0,
        description="Displacement strength in object-space units."
    )
    new_socket(
        tree, "Subdivision", "INPUT", "NodeSocketInt",
        default=1, min_value=0, max_value=4,
        description="Surface subdivision before displacement."
    )
    new_socket(
        tree, "Edge Mode", "INPUT", "NodeSocketBool",
        default=False,
        description="Reserved toggle for future edge-carving mode."
    )

    group_in, group_out = group_io(tree)
    group_in.location = (-1000, 200)
    group_out.location = (700, 200)

    subdivide = nodes.new("GeometryNodeSubdivideMesh")
    subdivide.name = "Subdivide Surface"
    subdivide.location = (-750, 200)

    position = nodes.new("GeometryNodeInputPosition")
    position.location = (-750, -200)

    voronoi = nodes.new("ShaderNodeTexVoronoi")
    voronoi.name = "Voronoi"
    voronoi.location = (-500, -200)
    voronoi.voronoi_dimensions = "3D"
    voronoi.feature = "F1"

    map_range = nodes.new("ShaderNodeMapRange")
    map_range.name = "Center Height"
    map_range.location = (-220, -200)
    map_range.clamp = False
    map_range.inputs["From Min"].default_value = 0.0
    map_range.inputs["From Max"].default_value = 1.0
    map_range.inputs["To Min"].default_value = -1.0
    map_range.inputs["To Max"].default_value = 1.0

    normal = nodes.new("GeometryNodeInputNormal")
    normal.location = (-200, -430)

    multiply_depth = nodes.new("ShaderNodeMath")
    multiply_depth.operation = "MULTIPLY"
    multiply_depth.name = "Height x Depth"
    multiply_depth.location = (40, -200)

    scale_vector = nodes.new("ShaderNodeVectorMath")
    scale_vector.operation = "SCALE"
    scale_vector.name = "Normal x Height"
    scale_vector.location = (260, -150)

    set_position = nodes.new("GeometryNodeSetPosition")
    set_position.name = "Voronoi Displacement"
    set_position.location = (300, 200)

    mask = new_named_boolean_attribute(
        nodes,
        MASK_ATTRIBUTE_NAME,
        location=(-450, 40),
    )

    # Geometry flow
    link(tree, group_in, "Geometry", subdivide, "Mesh")
    link(tree, subdivide, "Mesh", set_position, "Geometry")
    link(tree, set_position, "Geometry", group_out, "Geometry")

    # Controls
    links.new(group_in.outputs["Subdivision"], subdivide.inputs["Level"])
    links.new(group_in.outputs["Scale"], voronoi.inputs["Scale"])
    links.new(group_in.outputs["Depth"], multiply_depth.inputs[1])

    # Field flow
    link(tree, position, "Position", voronoi, "Vector")
    link(tree, voronoi, "Distance", map_range, "Value")
    links.new(map_range.outputs["Result"], multiply_depth.inputs[0])
    link(tree, normal, "Normal", scale_vector, "Vector")
    links.new(multiply_depth.outputs[0], scale_vector.inputs["Scale"])
    link(tree, scale_vector, "Vector", set_position, "Offset")

    # Selection mask:
    # if the attribute exists, use it.
    # If it does not exist Blender returns false; scripts can store it from edit selection.
    links.new(mask.outputs["Attribute"], set_position.inputs["Selection"])

    return tree
