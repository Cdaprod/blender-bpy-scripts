from ..constants import DIAMOND_GROUP_NAME, MASK_ATTRIBUTE_NAME
from ..geometry_nodes import (
    ensure_geometry_tree,
    group_io,
    link,
    new_named_boolean_attribute,
    new_socket,
)


def build_black_diamond_group():
    tree = ensure_geometry_tree(DIAMOND_GROUP_NAME)
    nodes = tree.nodes
    links = tree.links

    new_socket(tree, "Geometry", "INPUT", "NodeSocketGeometry")
    new_socket(tree, "Geometry", "OUTPUT", "NodeSocketGeometry")

    new_socket(
        tree, "Subdivision", "INPUT", "NodeSocketInt",
        default=1, min_value=0, max_value=4,
        description="Triangulation density."
    )
    new_socket(
        tree, "Facet Depth", "INPUT", "NodeSocketFloat",
        default=0.02, min_value=0.0, max_value=1.0,
        description="Maximum displacement of faceted vertices."
    )
    new_socket(
        tree, "Facet Scale", "INPUT", "NodeSocketFloat",
        default=3.0, min_value=0.05, max_value=50.0,
        description="Spatial frequency of the facet displacement field."
    )
    new_socket(
        tree, "Seed", "INPUT", "NodeSocketFloat",
        default=0.0, min_value=-1000.0, max_value=1000.0,
        description="Offsets the field to generate another facet arrangement."
    )

    group_in, group_out = group_io(tree)
    group_in.location = (-1050, 220)
    group_out.location = (780, 220)

    subdivide = nodes.new("GeometryNodeSubdivideMesh")
    subdivide.name = "Subdivide"
    subdivide.location = (-800, 220)

    triangulate = nodes.new("GeometryNodeTriangulate")
    triangulate.name = "Triangulate"
    triangulate.location = (-560, 220)

    position = nodes.new("GeometryNodeInputPosition")
    position.location = (-800, -200)

    scale_pos = nodes.new("ShaderNodeVectorMath")
    scale_pos.operation = "SCALE"
    scale_pos.name = "Facet Frequency"
    scale_pos.location = (-570, -200)

    seed_vec = nodes.new("ShaderNodeCombineXYZ")
    seed_vec.name = "Seed Vector"
    seed_vec.location = (-570, -430)

    add_seed = nodes.new("ShaderNodeVectorMath")
    add_seed.operation = "ADD"
    add_seed.name = "Seed Offset"
    add_seed.location = (-330, -200)

    noise = nodes.new("ShaderNodeTexNoise")
    noise.name = "Facet Field"
    noise.noise_dimensions = "3D"
    noise.location = (-90, -200)
    noise.inputs["Detail"].default_value = 1.0
    noise.inputs["Roughness"].default_value = 0.4

    center = nodes.new("ShaderNodeMapRange")
    center.name = "Center Field"
    center.location = (150, -200)
    center.clamp = False
    center.inputs["From Min"].default_value = 0.0
    center.inputs["From Max"].default_value = 1.0
    center.inputs["To Min"].default_value = -1.0
    center.inputs["To Max"].default_value = 1.0

    depth = nodes.new("ShaderNodeMath")
    depth.operation = "MULTIPLY"
    depth.name = "Field x Depth"
    depth.location = (380, -200)

    normal = nodes.new("GeometryNodeInputNormal")
    normal.location = (150, -430)

    scale_normal = nodes.new("ShaderNodeVectorMath")
    scale_normal.operation = "SCALE"
    scale_normal.name = "Normal x Facet Height"
    scale_normal.location = (590, -140)

    set_position = nodes.new("GeometryNodeSetPosition")
    set_position.name = "Facet Displacement"
    set_position.location = (200, 220)

    # Blender node naming can vary; Set Shade Smooth is stable in 4.x/5.x.
    shade = nodes.new("GeometryNodeSetShadeSmooth")
    shade.name = "Flat Facets"
    shade.location = (500, 220)
    try:
        shade.domain = "FACE"
    except Exception:
        pass

    # False = flat shading
    if shade.inputs.get("Shade Smooth") is not None:
        shade.inputs["Shade Smooth"].default_value = False

    mask = new_named_boolean_attribute(
        nodes,
        MASK_ATTRIBUTE_NAME,
        location=(-520, 30),
    )

    # Geometry
    link(tree, group_in, "Geometry", subdivide, "Mesh")
    link(tree, subdivide, "Mesh", triangulate, "Mesh")
    link(tree, triangulate, "Mesh", set_position, "Geometry")
    link(tree, set_position, "Geometry", shade, "Geometry")
    link(tree, shade, "Geometry", group_out, "Geometry")

    # Group controls
    links.new(group_in.outputs["Subdivision"], subdivide.inputs["Level"])
    links.new(group_in.outputs["Facet Scale"], scale_pos.inputs["Scale"])
    links.new(group_in.outputs["Seed"], seed_vec.inputs["X"])
    links.new(group_in.outputs["Seed"], seed_vec.inputs["Y"])
    links.new(group_in.outputs["Seed"], seed_vec.inputs["Z"])
    links.new(group_in.outputs["Facet Depth"], depth.inputs[1])

    # Field
    link(tree, position, "Position", scale_pos, "Vector")
    link(tree, scale_pos, "Vector", add_seed, "Vector")
    links.new(seed_vec.outputs["Vector"], add_seed.inputs[1])
    link(tree, add_seed, "Vector", noise, "Vector")
    link(tree, noise, "Fac", center, "Value")
    links.new(center.outputs["Result"], depth.inputs[0])
    link(tree, normal, "Normal", scale_normal, "Vector")
    links.new(depth.outputs[0], scale_normal.inputs["Scale"])
    link(tree, scale_normal, "Vector", set_position, "Offset")

    # Selective application
    links.new(mask.outputs["Attribute"], set_position.inputs["Selection"])

    return tree
