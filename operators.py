import bpy, bmesh, mathutils, blf, math
from bpy_extras import view3d_utils
from mathutils import Vector, Matrix, Quaternion

_modal_active = False


class GRIDMAP_OT_generate(bpy.types.Operator):
    bl_idname = "gridmap.generate"
    bl_label = "Generate GridMap"
    bl_options = {"REGISTER", "UNDO"}

    gridmap_obj = None

    def execute(self, context):
        scene = context.scene
        settings = scene.gridmap_settings

        if not settings.piece_collection:
            self.report({'ERROR'}, "No piece collection selected.")
            return {'CANCELLED'}

        # 1. Create a new collection for the GridMap
        gridmap_col = bpy.data.collections.get("GridMap_Collection")
        settings_col = bpy.data.collections.get("GridMap_Settings")
        if not settings_col:
            settings_col = bpy.data.collections.new('GridMap_Settings')
            context.collection.children.link(settings_col)
            settings.settings_col = settings_col
            settings_col.hide_render = True
            settings_col.hide_select = True
            
        if not gridmap_col:
            gridmap_col = bpy.data.collections.new("GridMap_Collection")
            context.collection.children.link(gridmap_col)
            settings.gridmap_col = gridmap_col

        # 2. Create the GridMap mesh object
        mesh = bpy.data.meshes.new(f"GridMap")
        gridmap_obj = bpy.data.objects.new(f"GridMap", mesh)
        settings.gridmap_obj = gridmap_obj
        gridmap_col.objects.link(gridmap_obj)

        # 3. Store configuration & cell data
        gridmap_obj["cell_size"] = settings.cell_size
        gridmap_obj["cells"] = {}  # dict: { "layer_x_y": "PieceObjectName" }
        gridmap_obj['piece_col'] = settings.piece_collection.name # tie the piece collection to the gridmap object

        # 4. Initialize mesh with an empty bmesh
        bm = bmesh.new()
        bm.faces.layers.string.new("cell_key") # assign a face layer to store cell keys
        bm.to_mesh(mesh)
        bm.free()

        # 5. Select and enter Edit Mode
        bpy.ops.object.select_all(action='DESELECT')
        gridmap_obj.select_set(True)
        context.view_layer.objects.active = gridmap_obj
        bpy.ops.object.mode_set(mode='EDIT')

        # Add modifier stack
        if settings.add_decimate:
            decimate = gridmap_obj.modifiers.new(name="Decimate", type='DECIMATE')
            decimate.decimate_type = 'DISSOLVE'

        if settings.add_subsurf:
            subsurf = gridmap_obj.modifiers.new(name="Subdivision", type='SUBSURF')
            if settings.subsurf_options == 'ROUND':
                subsurf.subdivision_type = 'CATMULL_CLARK'
            elif settings.subsurf_options == 'SIMPLE':
                subsurf.subdivision_type = 'SIMPLE'

        return {'FINISHED'}


class GRIDMAP_OT_place_piece(bpy.types.Operator):
    bl_idname = "gridmap.place_piece"
    bl_label = "Place Piece"
    bl_options = {"REGISTER", "UNDO"}

    piece_name: bpy.props.StringProperty()
    cell_coord: bpy.props.IntVectorProperty(size=3)
    rotation: bpy.props.FloatVectorProperty(size=4)
    vx_group: bpy.props.StringProperty(default="")

    def execute(self, context):
        settings = context.scene.gridmap_settings
        obj = settings.gridmap_obj
        if not obj or obj.type != "MESH":
            self.report({"ERROR"}, "No active GridMap mesh object.")
            return {"CANCELLED"}
   
        self._build_piece(obj, settings)
        
        return {"FINISHED"}

    def _build_piece(self, obj, settings):
        # --- 1. Determine target cell -------------------------------------
        size = obj.get("cell_size", 2.0)
        cx, cy, cz = self.cell_coord
        cell_center = Vector((cx + 0.5, cy + 0.5, cz + 0.5)) * size
        cell_key = f"{cx}_{cy}_{cz}"
        
        # --- 2. Fetch the source piece -------------------------------------
        source = bpy.data.objects.get(self.piece_name)
        if source is None or source.type != "MESH":
            self.report({"ERROR"}, f"Piece '{self.piece_name}' not found.")
            return {"CANCELLED"}

        # copy material info
        mat = source.active_material
        mat_index = _get_or_create_material_slot(obj, material=mat)

        # --- 3. Merge geometry into the GridMap mesh -----------------------
        # Get the source mesh data.
        source_mesh = source.to_mesh()
        if source_mesh is None:
            self.report({"ERROR"}, "Could not get mesh data from piece.")
            return {"CANCELLED"}

        # Work on the edit-mode bmesh.
        bm = bmesh.from_edit_mesh(obj.data)

        # set the current cell key as a face layer
        key_layer = bm.faces.layers.string.get("cell_key") or bm.faces.layers.string.new("cell_key")

        # map vertices from source to new vertices in the GridMap mesh
        R = Quaternion(self.rotation).to_matrix()

        vert_map = {}
        for v in source_mesh.vertices:
            co = R @ v.co + cell_center
            vert_map[v.index] = bm.verts.new(co)

        # build the piece
        for poly in source_mesh.polygons:
            try:
                new_face = bm.faces.new(
                    [vert_map[vi] for vi in poly.vertices]
                )
                new_face.material_index = mat_index
                new_face[key_layer] = cell_key.encode(encoding="utf-8")
            except ValueError:
                pass

        # assign to vertex group if specified
        vg_name = settings.current_vx_group
        vg = obj.vertex_groups.get(vg_name) if vg_name else None
        if vg:
            bm.verts.ensure_lookup_table()
            deform_layer = bm.verts.layers.deform.verify()
            # Re-fetch verts by index to avoid stale references
            for idx in vert_map.keys():
                v = bm.verts[idx]
                if v.is_valid:
                    v[deform_layer][vg.index] = 1.0

        # update mesh
        
        bmesh.update_edit_mesh(obj.data)
        source.to_mesh_clear()

        # --- 4. Record cell → piece name -----------------------------------
        cells = obj.get("cells", {})
        cells[cell_key] = self.piece_name
        settings.gridmap_obj["cells"] = cells

        # Add piece name to the list of pieces in the gridmap
        pieces = settings.gridmap_obj.get("pieces", {})
        if self.piece_name not in pieces:
            pieces[self.piece_name] = []
            settings.gridmap_obj["pieces"] = pieces

        return

# transfer materials from piece to gridmap
def _get_or_create_material_slot(obj, material):
    # Return the slot index for material on obj, adding a slot if needed.
    if material is None: return 0

    for i, slot in enumerate(obj.material_slots):
        if slot.material == material: return i

    # Not found: append a new slot.
    obj.data.materials.append(material)
    return len(obj.material_slots) - 1


class GRIDMAP_OT_place_modal(bpy.types.Operator):
    bl_idname = "gridmap.place_modal"
    bl_label = "Place Pieces (Modal)"
    bl_options = {"REGISTER", "UNDO"}

    piece_name: bpy.props.StringProperty()
    edit_mode: bpy.props.EnumProperty(
        items=[
            ("PLACE",  "Place",  ""),
            ("DELETE", "Delete", ""),
            ("SELECT", "Select", ""),
        ],
        default="PLACE",
    )

    def invoke(self, context, event):
        global _modal_active
        settings = context.scene.gridmap_settings
        if _modal_active:
            if self.piece_name:
                settings.active_piece = self.piece_name
                settings.edit_mode = "PLACE"
            elif self.edit_mode != "PLACE":
                settings.edit_mode = self.edit_mode
            return {"FINISHED"}
        _modal_active = True

        if self.edit_mode != "PLACE":
            settings.edit_mode = self.edit_mode

        elif self.piece_name:
            settings.active_piece = self.piece_name
            settings.edit_mode = "PLACE"

        self.ghost_obj = None
        self._ghost_mat = None
        self._current_piece = None
        self._last_cell = None
        self._c_local = None
        self._rotation_matrix = Matrix.Identity(3)
        self._dragging = False
        self._last_placed_cell = None

        args = (self, context)
        self._draw_handle = bpy.types.SpaceView3D.draw_handler_add(
            self._draw_text, args, 'WINDOW', 'POST_PIXEL'
        )
        context.window_manager.modal_handler_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, context):
        return self.invoke(context, event=None)

    def modal(self, context, event):
        settings = context.scene.gridmap_settings
        ROT_STEP = math.pi / 2

        ## General Controls
        # Cancel on Esc / Right‑click
        if event.type == "ESC" or (event.type == "RIGHTMOUSE" and event.value == "PRESS"):
            bpy.types.SpaceView3D.draw_handler_remove(self._draw_handle, 'WINDOW')
            self._cleanup_ghost(context)
            return {"CANCELLED"}

        # Recreate ghost when the active piece or edit mode changes
        if settings.active_piece != self._current_piece or settings.edit_mode != self._current_mode:
            self._cleanup_ghost(context)
            self._current_piece = settings.active_piece
            self._current_mode = settings.edit_mode
            if settings.edit_mode != "PLACE" or settings.active_piece:
                self._last_cell = self._get_cell_coord(context, event)
                self.ghost_obj = self._create_ghost(context, piece_name=settings.active_piece)
                self._update_ghost_position(settings.cell_size)

        if event.type == "MOUSEMOVE" and self.ghost_obj:
            self._last_cell = self._get_cell_coord(context, event)
            if self._last_cell:
                self._update_ghost_position(settings.cell_size)
                if self._dragging:
                    self._place_at_current_cell(context)

        # Update ghost position to the hovered cell
        if event.type == "MOUSEMOVE" and self.ghost_obj:
            self._last_cell = self._get_cell_coord(context, event)
            if self._last_cell:
                self._update_ghost_position(cell_size=settings.cell_size)
                if self._dragging:
                    self._place_at_current_cell(context)

        # up/down to change Z level
        if event.type in {'UP_ARROW','DOWN_ARROW'} and event.value == 'PRESS':
            if event.type == 'UP_ARROW': settings.level += 1
            else: settings.level -= 1
            if self.ghost_obj:
                if self._last_cell is not None:
                    self._update_ghost_position(cell_size=settings.cell_size)
            context.area.tag_redraw()


        ## Place piece controls
        if settings.edit_mode =='PLACE':
             if event.type in {"W", "A", "S", "D"} and event.value == "PRESS":
                if event.type == "W":   Δ = Matrix.Rotation(-ROT_STEP, 3, 'X')
                elif event.type == "S": Δ = Matrix.Rotation( ROT_STEP, 3, 'X')
                elif event.type == "A": Δ = Matrix.Rotation(-ROT_STEP, 3, 'Z')
                elif event.type == "D": Δ = Matrix.Rotation( ROT_STEP, 3, 'Z')
                self._rotation_matrix = Δ @ self._rotation_matrix
            
                if self.ghost_obj:
                    self.ghost_obj.rotation_mode = 'QUATERNION'
                    self.ghost_obj.rotation_quaternion = self._rotation_matrix.to_quaternion()
                    if self._last_cell is not None:
                        self._update_ghost_position(cell_size=settings.cell_size)
                context.area.tag_redraw()

        if event.type == "LEFTMOUSE" and event.value == "PRESS":
            self._dragging = True
            self._last_placed_cell = None
            quat = self._rotation_matrix.to_quaternion()

            obj = settings.gridmap_obj
            cells = obj.get('cells',{})
            cell_coord=self._last_cell
            cell_key=f"{self._last_cell[0]}_{self._last_cell[1]}_{self._last_cell[2]}"

            replace_bool = settings.replace_if_taken

            ## Delete mode controls
            if settings.edit_mode == 'DELETE' and self._last_cell:
                bpy.ops.gridmap.delete_piece(
                    cell_coord=cell_coord,
                    cell_key=cell_key,
                )
            elif settings.edit_mode == 'PLACE' and settings.active_piece and self._last_cell:
                if not replace_bool:
                    if cell_key not in cells:
                        bpy.ops.gridmap.place_piece(
                            piece_name=settings.active_piece,
                            cell_coord=self._last_cell,
                            rotation=quat[:],
                        )
                else:
                    if cell_key in cells:
                        bpy.ops.gridmap.delete_piece(
                            cell_coord=cell_coord,
                            cell_key=cell_key
                        )
                    bpy.ops.gridmap.place_piece(
                        piece_name=settings.active_piece,
                        cell_coord=self._last_cell,
                        rotation=quat[:],
                    )
            elif settings.edit_mode == 'SELECT' and self._last_cell:
                bpy.ops.gridmap.select_cell(
                    cell_coord=cell_coord,
                    cell_key=cell_key,
                    extend=event.shift,
                )

        if event.type == "LEFTMOUSE" and event.value == "RELEASE":
            self._dragging = False
            self._last_placed_cell = None

        return {'RUNNING_MODAL'}

    def _get_cell_coord(self, context, event):
        # Get mouse coordinates
        mouse_pos = (event.mouse_region_x, event.mouse_region_y)
        region = context.region
        region3d = context.space_data.region_3d
        settings = context.scene.gridmap_settings
        
        # Calculate ray
        view_point = view3d_utils.region_2d_to_origin_3d(region, region3d, mouse_pos)
        view_vector = view3d_utils.region_2d_to_vector_3d(region, region3d, mouse_pos)
        
        # Raycast to grid plane (example assumes X/Y plane at z=0)
        # You can adjust the plane based on your grid orientation
        from mathutils.geometry import intersect_line_plane
        hit = intersect_line_plane(view_point, view_point + view_vector, 
                                   Vector((0,0,0)), Vector((0,0,1)))
        
        if hit:
            cell = settings.cell_size
            return (math.floor(hit.x / cell),
                    math.floor(hit.y / cell),
                    settings.level)
        return None

    def _place_at_current_cell(self, context):
        settings = context.scene.gridmap_settings
        cell = self._last_cell
        if not cell:
            return
        if cell == self._last_placed_cell:
            return

        cell_key = f"{cell[0]}_{cell[1]}_{cell[2]}"
        mode = settings.edit_mode

        if mode == "SELECT":
            bpy.ops.gridmap.select_cell(
                cell_coord=cell,
                cell_key=cell_key,
                extend=True if self._dragging else False,
            )
            self._last_placed_cell = cell
            return

        obj = settings.gridmap_obj
        cells = obj.get("cells", {})
        quat = self._rotation_matrix.to_quaternion()

        if mode == "DELETE":
            if cell_key in cells:
                bpy.ops.gridmap.delete_piece(cell_coord=cell, cell_key=cell_key)
        elif mode == "PLACE" and settings.active_piece:
            if cell_key in cells:
                if not settings.replace_if_taken:
                    return
                bpy.ops.gridmap.delete_piece(cell_coord=cell, cell_key=cell_key)
            bpy.ops.gridmap.place_piece(
                piece_name=settings.active_piece,
                cell_coord=cell,
                rotation=quat[:],
            )

        self._last_placed_cell = cell

    def _create_ghost(self, context, piece_name):
        settings = context.scene.gridmap_settings
        settings_col = settings.settings_col

        if settings.edit_mode in {"DELETE", "SELECT"}:
            # wireframe cube preview
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=settings.cell_size)
            mesh = bpy.data.meshes.new("__ghost_cube_mesh")
            bm.to_mesh(mesh)
            bm.free()

            ghost = bpy.data.objects.new("__ghost_cube", mesh)
            settings_col.objects.link(ghost)
            ghost.hide_render = True
            ghost.hide_select = True
            ghost.show_in_front = True
            ghost.display_type = "WIRE"

            self.ghost_obj = ghost
            self._c_local = Vector((0.0, 0.0, 0.0))
            return ghost
            

        source = bpy.data.objects.get(piece_name)
        if source is None or source.type != "MESH":
            return None

        # 1. Duplicate the object as a ghost
        ghost = source.copy()
        ghost.name = f"__ghost_{piece_name}"
        ghost.data = source.data.copy()
        
        self._c_local = Vector((0.0, 0.0, 0.0))

        # 2. Link into the current view layer's active collection.
        settings_col.objects.link(ghost)

        # 3. Make it non-interactive / non-renderable.
        ghost.hide_render = True
        ghost.hide_select = True
        # ghost.show_in_front = True

        # 4. Give it a translucent "hologram" material.
        ghost_mat = bpy.data.materials.new("__ghost_mat")
        ghost_mat.diffuse_color = (0.0,0.5,0.8,0.6)
        ghost_mat.blend_method = 'BLEND'
        ghost.data.materials.clear()
        ghost.data.materials.append(ghost_mat)

        self._ghost_material = ghost_mat      # keep ref for cleanup
        return ghost

    def _update_ghost_position(self, cell_size):
        if self.ghost_obj is None or self._last_cell is None:
            return
        cx, cy, cz = self._last_cell
        self.ghost_obj.location = Vector((cx + 0.5, cy + 0.5, cz + 0.5)) * cell_size

    def _remove_ghost(self):
        if getattr(self, "ghost_obj", None):
            mesh = self.ghost_obj.data
            bpy.data.objects.remove(self.ghost_obj, do_unlink=True)
            if mesh and mesh.users == 0:
                bpy.data.meshes.remove(mesh)
            self.ghost_obj = None
        if getattr(self, "_ghost_material", None):
            if self._ghost_material.users == 0:
                bpy.data.materials.remove(self._ghost_material)
            self._ghost_material = None

    def _cleanup_ghost(self, context):
        self._remove_ghost()
        global _modal_active
        _modal_active = False

    def _draw_text(self, self_op, context):
        font_id = 0  # Default font
        blf.position(font_id, 20, 20, 0)  # Lower-left corner
        blf.size(font_id, 20.0)
        blf.color(font_id, 0.82, 0.82, 0.82, 1.0)
        blf.draw(font_id, "Esc / RMB to cancel. WASD to rotate. Up/Down to change level.")


class GRIDMAP_OT_level_step(bpy.types.Operator):
    bl_idname = "gridmap.level_step"
    bl_label = "Change Grid Level"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        settings = context.scene.gridmap_settings
        settings.level = max(0, settings.level + 1)

        return {"FINISHED"}


class GRIDMAP_OT_clean_up(bpy.types.Operator):
    bl_idname = "gridmap.clean_up"
    bl_label = "Clean Up GridMap"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        obj = context.active_object
        bm = bmesh.from_edit_mesh(obj.data)

        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0001)
        bmesh.update_edit_mesh(obj.data)

        return {"FINISHED"}


class GRIDMAP_OT_delete_piece(bpy.types.Operator):
    bl_idname = "gridmap.delete_piece"
    bl_label = "Delete Piece"
    bl_options = {"REGISTER", "UNDO"}

    piece_name: bpy.props.StringProperty()
    cell_coord: bpy.props.IntVectorProperty(size=3)
    cell_key: bpy.props.StringProperty()

    def execute(self, context):
        obj = context.active_object
        if not obj or obj.type != "MESH":
            return {"CANCELLED"}

        bm = bmesh.from_edit_mesh(obj.data)
        layer = bm.faces.layers.string.get("cell_key")
        target = self.cell_key.encode("utf-8")
        if layer is None:
            return {"CANCELLED"}

        doomed = [f for f in bm.faces if f[layer] == target]
        if not doomed:
            return {"CANCELLED"}

        bmesh.ops.delete(bm, geom=doomed, context="FACES")

        # also remove any verts that are now orphans
        orphan_verts = [v for v in bm.verts if not v.link_faces]
        if orphan_verts:
            bmesh.ops.delete(bm, geom=orphan_verts, context="VERTS")

        bmesh.update_edit_mesh(obj.data)

        # drop the cell record
        cells = obj.get("cells", {})
        cells.pop(self.cell_key, None)
        obj["cells"] = cells

        return {"FINISHED"}


class GRIDMAP_OT_edit_tags(bpy.types.Operator):
    bl_idname = "gridmap.edit_tags"
    bl_label = "Edit Tags"
    bl_options = {"REGISTER", "UNDO"}

    piece_name: bpy.props.StringProperty()

    def invoke(self, context, event):
        settings = context.scene.gridmap_settings
        tags = settings.piece_tags
        piece = bpy.data.objects.get(self.piece_name)
        if not piece:
            self.report({"ERROR"}, "Piece not found.")
            return {"CANCELLED"}

        # populate the tag list from the piece + any tags used elsewhere
        settings.piece_tags.clear()
        existing = set(piece.get("tags", []))
        for name in sorted(existing):
            t = tags.add()
            t.name = name
            t.enabled = True

        # also offer tags that exist on other pieces, unchecked
        for other in settings.piece_collection.objects:
            for name in other.get("tags", []):
                if not any(t.name == name for t in tags):
                    t = tags.add()
                    t.name = name
                    t.enabled = False

        return context.window_manager.invoke_props_dialog(self, width=240)

    def draw(self, context):
        settings = context.scene.gridmap_settings
        tags = settings.piece_tags
        layout = self.layout
        layout.label(text=f"Tags for '{self.piece_name}'")
        for i, t in enumerate(tags):
            row = layout.row(align=True)
            row.prop(t, "enabled", text=t.name)
            op = row.operator("gridmap.remove_tag", text="", icon="X")
            op.index = i
        layout.separator()
        row = layout.row(align=True)
        row.prop(settings, "new_tag", text="")
        op = row.operator("gridmap.add_tag", text="", icon="ADD")

    def execute(self, context):
        piece = bpy.data.objects.get(self.piece_name)
        if not piece:
            return {"CANCELLED"}
        tags = context.scene.gridmap_settings.piece_tags
        piece["tags"] = [t.name for t in tags if t.enabled]
        return {"FINISHED"}


class GRIDMAP_OT_add_tag(bpy.types.Operator):
    bl_idname = "gridmap.add_tag"
    bl_label = "Add Tag"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        settings = context.scene.gridmap_settings
        name = settings.new_tag.strip()
        if not name:
            return {"CANCELLED"}
        tags = context.scene.gridmap_settings.piece_tags
        if any(t.name == name for t in tags):
            return {"CANCELLED"}
        t = tags.add()
        t.name = name
        t.enabled = True
        settings.new_tag = ""
        return {"FINISHED"}


class GRIDMAP_OT_remove_tag(bpy.types.Operator):
    bl_idname = "gridmap.remove_tag"
    bl_label = "Remove Tag"
    bl_options = {"REGISTER", "UNDO"}

    index: bpy.props.IntProperty()

    def execute(self, context):
        tags = context.scene.gridmap_settings.piece_tags
        if 0 <= self.index < len(tags):
            tags.remove(self.index)
        return {"FINISHED"}


class GRIDMAP_OT_filter_pieces(bpy.types.Operator):
    bl_idname = "gridmap.filter_pieces"
    bl_label = "Filter Pieces by Tag"
    bl_options = {"REGISTER", "UNDO"}

    def invoke(self, context, event):
        settings = context.scene.gridmap_settings
        tags = settings.piece_tags
        tag_names = sorted({t.name for t in tags})
        if not tag_names:
            self.report({"INFO"}, "No tags available to filter.")
            return {"CANCELLED"}
        return context.window_manager.invoke_props_dialog(self, width=240)

    def draw(self, context):
        layout = self.layout
        settings = context.scene.gridmap_settings
        layout.label(text="Filter Pieces by Tag")
        for t in settings.piece_tags:
            layout.prop(t, "enabled", text=t.name)

    def execute(self, context):
        settings = context.scene.gridmap_settings
        filter_tags = {t.name for t in settings.piece_tags if t.enabled}
        settings.filter_tags.clear()
        for name in filter_tags:
            t = settings.filter_tags.add()
            t.name = name
            t.enabled = True
        return {"FINISHED"}


class GRIDMAP_OT_select_cell(bpy.types.Operator):
    bl_idname = "gridmap.select_cell"
    bl_label = "Select Cell"
    bl_options = {"REGISTER", "UNDO"}

    cell_coord: bpy.props.IntVectorProperty(size=3)
    cell_key: bpy.props.StringProperty()
    extend: bpy.props.BoolProperty(default=False)   # shift-click behavior

    def execute(self, context):
        obj = context.active_object
        if not obj or obj.type != "MESH":
            return {"CANCELLED"}

        bm = bmesh.from_edit_mesh(obj.data)
        layer = bm.faces.layers.string.get("cell_key")
        if layer is None:
            return {"CANCELLED"}

        target = self.cell_key.encode("utf-8")

        if not self.extend:
            for v in bm.verts: v.select = False
            for e in bm.edges: e.select = False
            for f in bm.faces: f.select = False

        matched = [f for f in bm.faces if f[layer] == target]
        for f in matched:
            f.select = True

        bm.select_flush(True)          # faces → edges, verts
        bm.select_flush_mode()         # honour current select_mode
        bmesh.update_edit_mesh(obj.data)

        return {"FINISHED"}