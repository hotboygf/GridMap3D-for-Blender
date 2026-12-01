# GridMap3D for Blender
### GridMap3D addon for Blender, inspired by Godot 4.x GridMap3D node.

<img src="https://github.com/hotboygf/GridMap3D-for-Blender/blob/dbc4262649765e0a31c4227b1ca5b35acfc6940e/Screenshots/GripMad%20Example.png"/>

My biggest issue with Godot's GridMap3D is the inability to assign different materials to different parts without having to make a billion copies of each piece. Blender's material management is far superior, in my opinion, but I like the quick versatility of blocking out a map with Godot's GridMap3D. So I made this!

Several key features yet to be implemented (see TODOS).

## Features

* Set grid cell size.
* Creates a new GridMap object in Edit mode.
* Toggle block/replace so you don't accidentally overwrite cells.
* Assign to vertex groups as you place.
* Rotate on the X/Z axes with WASD.
* Quickly change levels (Z axis) with up/down arrow keys.
* Quick clean up of double vertices.
* Supports multiple gridmaps, even if they use the same piece collection.
* Add pieces to the collection after map generation.

## Setup
In OBJECT MODE, there is a GridMap N-panel. Select the collection of meshes you want to turn into a mesh library, and click generate gridmap. Ensure that the ORIGIN of every piece is at the CENTER of the cell in which it fits.

A new GridMap object and collection will open in edit mode.

### OBJECT MODE N_PANEL:
<img src="https://github.com/hotboygf/GridMap3D-for-Blender/blob/main/Screenshots/OBJECT%20MODE%20N_PANEL.png"/>

In EDIT MODE, the GridMap N-panel allows you to switch between placement/deletion, choose meshes from the library, change levels (Z axis), choose vertex group to assign (optional) and clean up the final mesh by removing double vertices at intersections.

Open the info console to view cell coordinates as you place pieces.

## Use, Controls, Features

__LMB__ to place/delete.

__ESC__ or __CTRL+RMB__ to cancel.

__WASD__ to rotate pieces before placement.

__UP/DOWN__ to change Z level.

* Need a new piece after map generation? Edit the original piece collection, and when you switch back to the GridMap object, it'll populate at the end of the list.
* * May require reloading the file to work.
* Use the N_Panel to clean up cell intersections, toggle block/replace so you don't accidentally overwrite cells, and select the vertex group to assign each new piece.

### EDIT MODE N_PANEL:
<img width="307" height="310" alt="Screenshot 2026-12-01 095703" src="https://github.com/user-attachments/assets/2bcea9e1-87c5-4b2d-9fb1-c300d09d0d8c" />

## Good Practices & Easy Mistakes

1. Do NOT remove cells manually by clicking & deleting vertices because they will still exist in the cell dictionary, and therefore the block/replace toggle will break.
2. Piece origins MUST be at the center of the cell in which it fits.
3. Switch to OBJECT mode to "save" your edits and avoid accidentally undoing all your progress. Switching back to EDIT mode on the object will reopen the GridMap panel.
4. Modifiers on your map pieces may not transfer to map. Recommend applying all geometry modifiers before adding to collection.

## TODOS
Future features:
* Click and drag to place meshes in cells.
* ~~Rotate pieces with WASD before placement.~~   ___Done!___
* ~~Assign materials to cell slots. Revamp: Assign cells to vertex groups on placement.~~ ___Done!___
* ~~Replace cell on click / block placement if cell is full. (Maybe a toggle option in the N-panel?)~~   ___Done!___
* Add level/cell grid visualization

## Disclaimer
Parts of the code were written by AI, but every line has been READ and REVIEWED by a HUMAN. Most code has been manually assembled or rewritten. AI was used purely as a boilerplate & troubleshooting tool.

## Screenshots
<img width="1920" height="1032" alt="Screenshot 2026-11-26 165823" src="https://github.com/user-attachments/assets/21378770-eae8-458e-91c7-a918bb0be528" />

<img width="1920" height="1032" alt="Screenshot 2026-11-26 165836" src="https://github.com/user-attachments/assets/aa633234-36a2-4955-a729-97945b97ed16" />

<img width="1920" height="1032" alt="Screenshot 2026-11-26 165931" src="https://github.com/user-attachments/assets/13d22ebe-1255-49dc-98f5-c2a3cb478f9e" />

<img width="1118" height="448" alt="image" src="https://github.com/user-attachments/assets/9078656d-bf3e-43ae-982e-a4475367c8d9" />

