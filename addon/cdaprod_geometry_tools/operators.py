import bpy
import bmesh

VORONOI_GROUP_NAME = "CDA_GN_Voronoi_Surface"
VORONOI_MODIFIER_NAME = "CDA Voronoi Surface"
DIAMOND_GROUP_NAME = "CDA_GN_Black_Diamond_Facets"
DIAMOND_MODIFIER_NAME = "CDA Black Diamond Facets"
MASK_ATTRIBUTE_NAME = "cda_surface_mask"


def active_mesh():
    obj = bpy.context.active_object
    if obj is None or obj.type != "MESH":
        raise RuntimeError("Select a mesh object first.")
    return obj


def clear_interface(tree):
    for item in list(tree.interface.items_tree):
        try:
            tree.interface.remove(item)
        except Exception:
            pass


def socket(tree, name, in_out, kind, default=None, minimum=None, maximum=None):
    s = tree.interface.new_socket(name=name, in_out=in_out, socket_type=kind)
    if default is not None and hasattr(s, "default_value"):
        s.default_value = default
    if minimum is not None and hasattr(s, "min_value"):
        s.min_value = minimum
    if maximum is not None and hasattr(s, "max_value"):
        s.max_value = maximum
    return s


def ensure_tree(name):
    tree = bpy.data.node_groups.get(name)
    if tree is None:
        tree = bpy.data.node_groups.new(name, "GeometryNodeTree")
    tree.nodes.clear()
    clear_interface(tree)
    socket(tree, "Geometry", "INPUT", "NodeSocketGeometry")
    socket(tree, "Geometry", "OUTPUT", "NodeSocketGeometry")
    return tree


def ensure_modifier(obj, name, tree):
    mod = obj.modifiers.get(name)
    if mod is None:
        mod = obj.modifiers.new(name=name, type="NODES")
    mod.node_group = tree
    return mod


def named_mask(nodes, x, y):
    n = nodes.new("GeometryNodeInputNamedAttribute")
    n.data_type = "BOOLEAN"
    n.inputs["Name"].default_value = MASK_ATTRIBUTE_NAME
    n.location = (x, y)
    return n


def build_voronoi():
    tree = ensure_tree(VORONOI_GROUP_NAME)
    nodes, links = tree.nodes, tree.links

    socket(tree, "Scale", "INPUT", "NodeSocketFloat", 4.0, 0.05, 50.0)
    socket(tree, "Depth", "INPUT", "NodeSocketFloat", 0.02, -1.0, 1.0)
    socket(tree, "Subdivision", "INPUT", "NodeSocketInt", 1, 0, 4)

    gi = nodes.new("NodeGroupInput"); gi.location = (-900, 200)
    go = nodes.new("NodeGroupOutput"); go.location = (650, 200); go.is_active_output = True
    sub = nodes.new("GeometryNodeSubdivideMesh"); sub.location = (-650, 200)
    pos = nodes.new("GeometryNodeInputPosition"); pos.location = (-650, -200)
    vor = nodes.new("ShaderNodeTexVoronoi"); vor.location = (-400, -200); vor.voronoi_dimensions = "3D"; vor.feature = "F1"
    mr = nodes.new("ShaderNodeMapRange"); mr.location = (-150, -200)
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 1.0
    mr.inputs["To Min"].default_value = -1.0
    mr.inputs["To Max"].default_value = 1.0
    mul = nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.location = (80, -200)
    normal = nodes.new("GeometryNodeInputNormal"); normal.location = (80, -430)
    scalev = nodes.new("ShaderNodeVectorMath"); scalev.operation = "SCALE"; scalev.location = (300, -130)
    setp = nodes.new("GeometryNodeSetPosition"); setp.location = (300, 200)
    mask = named_mask(nodes, -420, 30)

    links.new(gi.outputs["Geometry"], sub.inputs["Mesh"])
    links.new(gi.outputs["Subdivision"], sub.inputs["Level"])
    links.new(sub.outputs["Mesh"], setp.inputs["Geometry"])
    links.new(pos.outputs["Position"], vor.inputs["Vector"])
    links.new(gi.outputs["Scale"], vor.inputs["Scale"])
    links.new(vor.outputs["Distance"], mr.inputs["Value"])
    links.new(mr.outputs["Result"], mul.inputs[0])
    links.new(gi.outputs["Depth"], mul.inputs[1])
    links.new(normal.outputs["Normal"], scalev.inputs[0])
    links.new(mul.outputs[0], scalev.inputs["Scale"])
    links.new(scalev.outputs["Vector"], setp.inputs["Offset"])
    links.new(mask.outputs["Attribute"], setp.inputs["Selection"])
    links.new(setp.outputs["Geometry"], go.inputs["Geometry"])
    return tree


def build_diamond():
    tree = ensure_tree(DIAMOND_GROUP_NAME)
    nodes, links = tree.nodes, tree.links

    socket(tree, "Subdivision", "INPUT", "NodeSocketInt", 1, 0, 4)
    socket(tree, "Facet Depth", "INPUT", "NodeSocketFloat", 0.02, 0.0, 1.0)
    socket(tree, "Facet Scale", "INPUT", "NodeSocketFloat", 3.0, 0.05, 50.0)
    socket(tree, "Seed", "INPUT", "NodeSocketFloat", 0.0, -1000.0, 1000.0)

    gi = nodes.new("NodeGroupInput"); gi.location = (-1000, 200)
    go = nodes.new("NodeGroupOutput"); go.location = (760, 200); go.is_active_output = True
    sub = nodes.new("GeometryNodeSubdivideMesh"); sub.location = (-760, 200)
    tri = nodes.new("GeometryNodeTriangulate"); tri.location = (-530, 200)
    pos = nodes.new("GeometryNodeInputPosition"); pos.location = (-760, -180)
    freq = nodes.new("ShaderNodeVectorMath"); freq.operation = "SCALE"; freq.location = (-520, -180)
    seed = nodes.new("ShaderNodeCombineXYZ"); seed.location = (-520, -420)
    add = nodes.new("ShaderNodeVectorMath"); add.operation = "ADD"; add.location = (-300, -180)
    noise = nodes.new("ShaderNodeTexNoise"); noise.noise_dimensions = "3D"; noise.location = (-70, -180)
    noise.inputs["Detail"].default_value = 1.0
    center = nodes.new("ShaderNodeMapRange"); center.location = (150, -180)
    center.inputs["From Min"].default_value = 0.0
    center.inputs["From Max"].default_value = 1.0
    center.inputs["To Min"].default_value = -1.0
    center.inputs["To Max"].default_value = 1.0
    depth = nodes.new("ShaderNodeMath"); depth.operation = "MULTIPLY"; depth.location = (370, -180)
    normal = nodes.new("GeometryNodeInputNormal"); normal.location = (150, -420)
    scalev = nodes.new("ShaderNodeVectorMath"); scalev.operation = "SCALE"; scalev.location = (580, -110)
    setp = nodes.new("GeometryNodeSetPosition"); setp.location = (170, 200)
    shade = nodes.new("GeometryNodeSetShadeSmooth"); shade.location = (480, 200)
    if shade.inputs.get("Shade Smooth"):
        shade.inputs["Shade Smooth"].default_value = False
    mask = named_mask(nodes, -500, 20)

    links.new(gi.outputs["Geometry"], sub.inputs["Mesh"])
    links.new(gi.outputs["Subdivision"], sub.inputs["Level"])
    links.new(sub.outputs["Mesh"], tri.inputs["Mesh"])
    links.new(tri.outputs["Mesh"], setp.inputs["Geometry"])
    links.new(pos.outputs["Position"], freq.inputs[0])
    links.new(gi.outputs["Facet Scale"], freq.inputs["Scale"])
    links.new(gi.outputs["Seed"], seed.inputs["X"])
    links.new(gi.outputs["Seed"], seed.inputs["Y"])
    links.new(gi.outputs["Seed"], seed.inputs["Z"])
    links.new(freq.outputs["Vector"], add.inputs[0])
    links.new(seed.outputs["Vector"], add.inputs[1])
    links.new(add.outputs["Vector"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], center.inputs["Value"])
    links.new(center.outputs["Result"], depth.inputs[0])
    links.new(gi.outputs["Facet Depth"], depth.inputs[1])
    links.new(normal.outputs["Normal"], scalev.inputs[0])
    links.new(depth.outputs[0], scalev.inputs["Scale"])
    links.new(scalev.outputs["Vector"], setp.inputs["Offset"])
    links.new(mask.outputs["Attribute"], setp.inputs["Selection"])
    links.new(setp.outputs["Geometry"], shade.inputs["Geometry"])
    links.new(shade.outputs["Geometry"], go.inputs["Geometry"])
    return tree


class CDA_OT_install_voronoi(bpy.types.Operator):
    bl_idname = "cda.install_voronoi"
    bl_label = "Install / Update Voronoi"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        try:
            obj = active_mesh()
            tree = build_voronoi()
            ensure_modifier(obj, VORONOI_MODIFIER_NAME, tree)
        except Exception as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}

        self.report({"INFO"}, "Voronoi tool installed/updated.")
        return {"FINISHED"}


class CDA_OT_install_diamond(bpy.types.Operator):
    bl_idname = "cda.install_diamond"
    bl_label = "Install / Update Black Diamond"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        try:
            obj = active_mesh()
            tree = build_diamond()
            ensure_modifier(obj, DIAMOND_MODIFIER_NAME, tree)
        except Exception as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}

        self.report({"INFO"}, "Black Diamond tool installed/updated.")
        return {"FINISHED"}


class CDA_OT_store_mask(bpy.types.Operator):
    bl_idname = "cda.store_mask"
    bl_label = "Store Selected Faces"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        try:
            obj = active_mesh()

            if obj.mode != "EDIT":
                raise RuntimeError("Enter Edit Mode and select faces first.")

            bm = bmesh.from_edit_mesh(obj.data)
            bm.faces.ensure_lookup_table()
            states = [bool(f.select) for f in bm.faces]
            bmesh.update_edit_mesh(obj.data)

            bpy.ops.object.mode_set(mode="OBJECT")

            attr = obj.data.attributes.get(MASK_ATTRIBUTE_NAME)
            if attr is not None and (attr.domain != "FACE" or attr.data_type != "BOOLEAN"):
                obj.data.attributes.remove(attr)
                attr = None

            if attr is None:
                attr = obj.data.attributes.new(
                    name=MASK_ATTRIBUTE_NAME,
                    type="BOOLEAN",
                    domain="FACE",
                )

            for i, state in enumerate(states):
                attr.data[i].value = state

            bpy.ops.object.mode_set(mode="EDIT")
            self.report({"INFO"}, f"Stored {sum(states)} faces.")
            return {"FINISHED"}

        except Exception as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}


class CDA_OT_clear_mask(bpy.types.Operator):
    bl_idname = "cda.clear_mask"
    bl_label = "Clear Surface Mask"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        try:
            obj = active_mesh()
            attr = obj.data.attributes.get(MASK_ATTRIBUTE_NAME)
            if attr is not None:
                obj.data.attributes.remove(attr)
        except Exception as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}

        self.report({"INFO"}, "Surface mask cleared.")
        return {"FINISHED"}


class CDA_OT_dump_state(bpy.types.Operator):
    bl_idname = "cda.dump_state"
    bl_label = "Dump GN State"

    def execute(self, context):
        try:
            obj = active_mesh()
            print("=" * 70)
            print(f"Object: {obj.name}")
            print(f"Dimensions: {tuple(obj.dimensions)}")
            for attr in obj.data.attributes:
                print(f"Attribute: {attr.name} {attr.domain} {attr.data_type}")
            for mod in obj.modifiers:
                print(
                    f"Modifier: {mod.name} type={mod.type} "
                    f"group={getattr(mod.node_group, 'name', None) if mod.type == 'NODES' else None}"
                )
            print("=" * 70)
        except Exception as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        return {"FINISHED"}


CLASSES = (
    CDA_OT_install_voronoi,
    CDA_OT_install_diamond,
    CDA_OT_store_mask,
    CDA_OT_clear_mask,
    CDA_OT_dump_state,
)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
