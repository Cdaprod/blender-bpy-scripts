import bpy


class CDA_PT_geometry_tools(bpy.types.Panel):
    bl_label = "CDAProd Geometry Tools"
    bl_idname = "CDA_PT_geometry_tools"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "CDAProd"

    def draw(self, context):
        layout = self.layout

        col = layout.column(align=True)
        col.label(text="Procedural Surface Tools")
        col.operator("cda.install_voronoi", icon="MOD_DISPLACE")
        col.operator("cda.install_diamond", icon="MOD_TRIANGULATE")

        layout.separator()

        col = layout.column(align=True)
        col.label(text="Selective Application")
        col.operator("cda.store_mask", icon="RESTRICT_SELECT_OFF")
        col.operator("cda.clear_mask", icon="X")

        layout.separator()
        layout.operator("cda.dump_state", icon="CONSOLE")


def register():
    bpy.utils.register_class(CDA_PT_geometry_tools)


def unregister():
    bpy.utils.unregister_class(CDA_PT_geometry_tools)
