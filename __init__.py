# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTIBILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU
# General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <http://www.gnu.org/licenses/>.

bl_info = {
    "name": "GridMap3D",
    "author": "Juno Paige",
    "description": "",
    "blender": (4, 20, 0),
    "version": (1, 6, 0),
    "location": "",
    "warning": "",
    "category": "Generic",
}

import bpy
from . import operators, panels, properties

classes = [
    properties.GRIDMAP_PG_tag,
    properties.GRIDMAP_PG_settings,
    operators.GRIDMAP_OT_generate,
    operators.GRIDMAP_OT_place_piece,
    operators.GRIDMAP_OT_place_modal,
    operators.GRIDMAP_OT_delete_piece,
    operators.GRIDMAP_OT_level_step,
    operators.GRIDMAP_OT_clean_up,
    operators.GRIDMAP_OT_edit_tags,
    operators.GRIDMAP_OT_add_tag,
    operators.GRIDMAP_OT_remove_tag,
    operators.GRIDMAP_OT_filter_pieces,
    operators.GRIDMAP_OT_select_cell,
    panels.GRIDMAP_PT_setup,
    panels.GRIDMAP_PT_modal,
]

def register():
    for cls in classes:
        if not getattr(cls,'is_registered',False):
            bpy.utils.register_class(cls)
    bpy.types.Scene.gridmap_settings = bpy.props.PointerProperty(
        type=properties.GRIDMAP_PG_settings
    )

def unregister():
    del bpy.types.Scene.gridmap_settings
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)