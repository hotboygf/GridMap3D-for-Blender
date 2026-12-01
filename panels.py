# panels.py
import bpy

class GRIDMAP_PT_setup(bpy.types.Panel):
    bl_label = "GridMap Setup"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "GridMap"

    @classmethod
    def poll(cls, context):
        return context.mode == "OBJECT"

    def draw(self, context):
        layout = self.layout
        settings = context.scene.gridmap_settings

        box = layout.box()
        box.prop(settings, "piece_collection")
        box.prop(settings, "cell_size")
        layout.operator("gridmap.generate", text="Generate GridMap")


class GRIDMAP_PT_pieces(bpy.types.Panel):
    bl_label = "GridMap Settings"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "GridMap"

    @classmethod
    def poll(cls, context):
        if context.scene.gridmap_settings.gridmap_obj != None:
            return context.mode == "EDIT_MESH"

    def draw(self, context):
        layout = self.layout
        settings = context.scene.gridmap_settings
        source = settings.piece_collection
        obj = settings.gridmap_obj

        # settings
        row = layout.row(align=True)
        row.label_markdown(text='## Settings:')
        row = layout.row(align=True)
        row.prop(settings, 'replace_if_taken', text="Replace if cell is taken",toggle=0)
        layout.label_markdown(text='_Uncheck to block placement_')
        row = layout.row(align=True)
        row.label(text="Level:")
        row.prop(settings, "level", text="")

        if source is None:
            layout.label(text="No piece collection selected.", icon="INFO")
            return


        layout.label_markdown(text='## Actions:')

        # delete mode
        row = layout.row(align=True)
        row.label(text="Delete mode:")
        op = row.operator("gridmap.place_modal", text="Enable", icon="REMOVE")
        op.delete_mode = True

        # clean up
        row = layout.row(align=True)
        row.label(text="Cleanup:")
        row.operator("gridmap.clean_up", text="Merge Vertices", icon="AUTOMERGE_ON")
        layout.separator()


        if settings.active_piece:
            layout.label(text=f"Placing: {settings.active_piece}", icon="CURSOR")
        else:
            layout.label(text="Select a piece below, then click to place.")

        layout.grid_flow(columns=2,even_columns=True)
        panel = layout.panel(idname="pieces")
        # List every mesh object in the source collection as a button.
        panel[0].label(text='Piece Library:',icon="GEOMETRY_SET")
        for obj in source.objects:
            if obj.type != "MESH":
                continue
            layout = panel[1]
            op = layout.operator(
                "gridmap.place_modal",
                text=obj.name
            )
            op.piece_name = obj.name


class GRIDMAP_PT_modify(bpy.types.Panel):
    bl_label = "Modify GridMap"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "GridMap"

    @classmethod
    def poll(cls, context):
        if context.scene.gridmap_settings.gridmap_obj != None:
            return context.mode == "OBJECT"

    def draw(self, context):
        layout = self.layout
        settings = context.scene.gridmap_settings
        source = settings.piece_collection
        obj = settings.gridmap_obj

        layout.label_markdown(text="# Vertex Groups")
        layout.label_markdown(text="# Material Manager")
        layout.label_markdown(text="# Advanced Settings")