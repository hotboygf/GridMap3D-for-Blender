import bpy

class GRIDMAP_PG_settings(bpy.types.PropertyGroup):
    piece_collection: bpy.props.PointerProperty(
        name="Piece Collection",
        type=bpy.types.Collection,
        description="Collection containing the meshes used as GridMap pieces",
    )
    cell_size: bpy.props.FloatProperty(
        name="Cell Size",
        default=2.0,
        min=0.01,
        description="Size of a single grid cell",
    )
    level: bpy.props.IntProperty(
        name="Level",
        default=0,
        description="Current vertical layer (0 = ground)",
    )
    active_piece: bpy.props.StringProperty(
        name="Active Piece",
        description="Piece that will be placed with the next click",
    )
    delete_mode: bpy.props.BoolProperty(
        name="Delete mode enabled",
        default=False
    )
    gridmap_obj: bpy.props.PointerProperty(
        name="Gridmap Object",
        type=bpy.types.Object,
        description="Gridmap object data"
    )
    replace_if_taken: bpy.props.BoolProperty(
        name="Replace If Taken",
        description="Replace cell with new piece. Uncheck to block instead of replace.",
        default=True,
    )
    current_vx_group: bpy.props.StringProperty(
        name="Current Vertex Group",
        description="Vertex group to assign to placed pieces",
        default="",
    )



def register():
    # Ensure the PropertyGroup class is registered first
    if not getattr(GRIDMAP_PG_settings, "is_registered", False):
        bpy.utils.register_class(GRIDMAP_PG_settings)
    # Then bind to Scene
    bpy.types.Scene.gridmap_settings = bpy.props.PointerProperty(
        type=GRIDMAP_PG_settings
    )

def unregister():
    del bpy.types.Scene.gridmap_settings
    bpy.utils.unregister_class(GRIDMAP_PG_settings)