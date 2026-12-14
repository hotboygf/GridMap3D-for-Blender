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

        if context.active_object != None and 'piece_col' in context.active_object:
            row = layout.row()
            row.label(text="Actions",icon="TOOL_SETTINGS")

            row = layout.row(align=True)
            row.label(text="Cleanup:")
            row.operator("gridmap.clean_up", text="Merge Vertices", icon="AUTOMERGE_ON")
            layout.separator()

        else:
            layout.label(text='Step 1:')
            box = layout.box()
            box.prop(settings, "piece_collection")
            box.prop(settings, "cell_size")

            layout.label(text='Step 2:')
            box = layout.box()
            box.label(text='Modifier Stack')
            box.prop(settings, 'add_subsurf',icon='MOD_SUBSURF')
            if settings.add_subsurf:
                box.prop(settings, 'subsurf_options',icon='MOD_SMOOTH')
            box.prop(settings, 'add_decimate',icon='MOD_DECIM')
            layout.operator("gridmap.generate", text="Generate GridMap")


class GRIDMAP_PT_modal(bpy.types.Panel):
    bl_label = "GridMap Settings"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "GridMap"

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        return (context.mode == "EDIT_MESH"
                and obj is not None
                and "cell_size" in obj
                and 'piece_col' in obj)
    
    def draw(self, context):
        layout = self.layout
        settings = context.scene.gridmap_settings
        obj = context.active_object
        source = bpy.data.collections.get(obj['piece_col'])

        # settings
        row = layout.row()
        row.label(text="Settings",icon="SETTINGS")

        row = layout.row(align=True)
        row.prop(settings, 'replace_if_taken', text="Replace if cell is taken",toggle=0,icon='AREA_SWAP')
        layout.label_markdown(text='_Uncheck to block placement_')

        row = layout.row(align=True)
        row.label(text="Level:")
        row.prop(settings, "level", text="")

        row = layout.row(align=True)
        row.label(text='Vertex Group:')
        row.prop_search(settings, "current_vx_group", obj, "vertex_groups", text="")

        layout.separator()

        if source is None:
            layout.label(text="No piece collection selected.", icon="INFO")
            return

        # actions

        row = layout.row()
        row.label(text="Actions",icon="TOOL_SETTINGS")

        # delete mode
        row = layout.row(align=True)
        row.label(text="Delete mode:")
        op = row.operator("gridmap.place_modal", text="Delete Pieces", icon="REMOVE")
        op.edit_mode = 'DELETE'

        # select mode
        row = layout.row(align=True)
        row.label(text='Select mode:')
        op = row.operator('gridmap.place_modal', text='Select Cells', icon='RESTRICT_SELECT_OFF')
        op.edit_mode = 'SELECT'

        # clean up
        row = layout.row(align=True)
        row.label(text="Cleanup:")
        row.operator("gridmap.clean_up", text="Merge Vertices", icon="AUTOMERGE_ON")
        layout.separator()


        if settings.active_piece:
            layout.label(text=f"Placing: {settings.active_piece}", icon="CURSOR")
        else:
            layout.label(text="Select a piece below, then click to place.")
        layout.separator()

        # piece library
        layout.operator('gridmap.filter_pieces', text="Filter by Tag", icon="FILTER")
        panel = layout.panel(idname="pieces")
        panel[0].label(text='Piece Library:',icon="GEOMETRY_SET")
        sorted_objects = sorted(source.objects, key=lambda o: o.name)
        for obj in sorted_objects:
            if obj.type != "MESH":
                continue
            if settings.filter_tags and not any(
                t.name in obj.get("tags", []) for t in settings.filter_tags if t.enabled
            ):
                continue
            if panel[1] is not None:
                row = panel[1].row(align=True)
                op = row.operator(
                    "gridmap.place_modal",
                    text=obj.name
                )
                op.piece_name = obj.name
                row.operator('gridmap.edit_tags', text="", icon="GREASEPENCIL").piece_name = obj.name
