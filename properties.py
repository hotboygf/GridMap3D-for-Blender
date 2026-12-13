import bpy


class GRIDMAP_PG_tag(bpy.types.PropertyGroup):
    name: bpy.props.StringProperty()
    enabled: bpy.props.BoolProperty(default=False)


class GRIDMAP_PG_settings(bpy.types.PropertyGroup):
    piece_collection: bpy.props.PointerProperty(
        name="Piece Collection",
        description="Collection containing the meshes used as GridMap pieces",
        type=bpy.types.Collection,
    )
    cell_size: bpy.props.FloatProperty(
        name="Cell Size", default=2.0, min=0.01,
    )
    level: bpy.props.IntProperty(
        name="Level", default=0,
    )
    active_piece: bpy.props.StringProperty(name="Active Piece")
    edit_mode: bpy.props.EnumProperty(
        items=[
            ("PLACE",  "Place",  ""),
            ("DELETE", "Delete", ""),
            ("SELECT", "Select", ""),
        ],
        default="PLACE",
    ) 
    gridmap_obj: bpy.props.PointerProperty(
        name="Gridmap Object", type=bpy.types.Object,
    )
    replace_if_taken: bpy.props.BoolProperty(
        name="Replace If Taken", default=True,
    )
    current_vx_group: bpy.props.StringProperty(
        name="Current Vertex Group", default="",
    )
    gridmap_col: bpy.props.PointerProperty(
        name="Gridmap Collection", type=bpy.types.Collection,
    )
    settings_col: bpy.props.PointerProperty(
        name="Settings Collection", type=bpy.types.Collection,
    )
    
    new_tag: bpy.props.StringProperty(name="New Tag")
    piece_tags: bpy.props.CollectionProperty(name="Piece Tags", type=GRIDMAP_PG_tag)
    filter_tags: bpy.props.CollectionProperty(name="Filter Tags", type=GRIDMAP_PG_tag)


def register():
    if not getattr(GRIDMAP_PG_settings, "is_registered", False):
        bpy.utils.register_class(GRIDMAP_PG_settings)
    bpy.types.Scene.gridmap_settings = bpy.props.PointerProperty(
        type=GRIDMAP_PG_settings
    )


def unregister():
    del bpy.types.Scene.gridmap_settings
    bpy.utils.unregister_class(GRIDMAP_PG_settings)
    bpy.utils.unregister_class(GRIDMAP_PG_tag)