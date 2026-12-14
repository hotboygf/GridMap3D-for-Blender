# GridMap3D for Blender
### GridMap3D addon for Blender, inspired by Godot 4.x GridMap3D node.

<img src="https://github.com/hotboygf/GridMap3D-for-Blender/blob/dbc4262649765e0a31c4227b1ca5b35acfc6940e/Screenshots/GripMad%20Example.png"/>

My biggest issue with Godot's GridMap3D is the inability to assign different materials to different parts without having to make a billion copies of each piece. Blender's material management is far superior, in my opinion, but I like the quick versatility of blocking out a map with Godot's GridMap3D. So I made this!

## Features

* Set grid cell size.
* Creates a new GridMap object in Edit mode.
* Toggle block/replace so you don't accidentally overwrite cells.
* Filter pieces by tag.
* Assign to vertex groups as you place.
* Rotate on the X/Z axes with WASD.
* Quickly change levels (Z axis) with up/down arrow keys.
* Quick clean up of double vertices.
* Supports multiple gridmaps, even if they use the same piece collection.
* Add pieces to the collection after map generation.
* __New!:__ Cell selection tool for easy mesh manipulation.

## Setup
In OBJECT MODE, there is a GridMap N-panel. Select the collection of meshes you want to turn into a mesh library, and click generate gridmap. Ensure that the ORIGIN of every piece is at the CENTER of the cell in which it fits.

A new GridMap object and collection will open in edit mode.

### OBJECT MODE N_PANEL:
<img width="587" height="421" alt="Screenshot 2026-12-14 112000" src="https://github.com/user-attachments/assets/03aa9b22-a0d2-45cd-bc0e-e512e04a02aa" />


In EDIT MODE, the GridMap N-panel allows you to switch between placement/deletion, choose meshes from the library, change levels (Z axis), choose vertex group to assign (optional) and clean up the final mesh by removing double vertices at intersections.

Open the info console to view cell coordinates as you place pieces.

## Use, Controls, Features

__LMB__ to place/delete.

__ESC__ or __RMB__ to cancel.

__WASD__ to rotate pieces before placement.

__UP/DOWN__ to change Z level.

* Need a new piece after map generation? Edit the original piece collection, and when you switch back to the GridMap object, it'll populate at the end of the list.
  * May require reloading the file to work.
* Use the N_Panel to clean up cell intersections, toggle block/replace so you don't accidentally overwrite cells, and select the vertex group to assign each new piece.
* Assign tags to pieces and filter by tag so you're not bogged down with an oversized library. Tags are attached to the piece library, not the gridmap, so you can have multiple gridmaps using the same collection and the tags will transfer automatically.
* __New:__ Cell selection tool for easy mesh manipulation. Block first, add materials and groups later!

### EDIT MODE N_PANEL:
<img width="644" height="446" alt="Screenshot 2026-12-14 112015" src="https://github.com/user-attachments/assets/16b52b24-775b-432f-8e48-f5de3141fd0d" />

## Good Practices & Easy Mistakes

1. Do NOT remove cells manually by clicking & deleting vertices because they will still exist in the cell dictionary, and therefore the block/replace toggle may break.
2. Piece origins MUST be at the center of the cell in which it fits.
3. Switch to OBJECT mode to "save" your edits and avoid accidentally undoing all your progress. Switching back to EDIT mode on the object will reopen the GridMap panel.
4. Modifiers on your map pieces may not transfer to map. Recommend applying all geometry modifiers before adding to collection.
5. Materials will transfer from the piece to the GridMap object, but be aware that any pieces with no materials may take the material from the most recently placed piece. Likewise, if you have an untextured GridMap and add a piece with a Material, that Material will slot into the first index and the entire GridMap will resolve to that Material.

## Disclaimer
Parts of the code were written by AI, but every line has been READ and REVIEWED by a HUMAN. Most code has been manually assembled or rewritten. AI was used purely as a boilerplate & troubleshooting tool.

## Screenshots
<img width="757" height="371" alt="EDIT MODE N_PANEL" src="https://github.com/user-attachments/assets/9ff63b12-5a68-4437-b250-be79fb35e732" />
<img width="397" height="291" alt="OBJECT MODE N_PANEL" src="https://github.com/user-attachments/assets/896a728c-1bef-4fab-aa25-2a0bb3208aeb" />
<img width="1920" height="1032" alt="GripMad Example" src="https://github.com/user-attachments/assets/423a2b0c-d5d3-41c0-8aa6-92abbc1349d6" />


