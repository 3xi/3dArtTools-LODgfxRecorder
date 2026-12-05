# 3dArtTools-LODgfxRecorder

LODgfx Recorder creates a transparent horizontal PNG strip of radial billboard
views of selected meshes in Blender. It can be used to prepare LOD imagery for
Farming Simulator 25.

## Installation

In Blender 3.6 or newer, open **Edit > Preferences > Add-ons > Install**,
select `lodgfx_recorder.py`, and enable **LODgfx Recorder**. In newer Blender
versions, use **Install from Disk** in the add-ons preferences.

## Usage

1. Select the meshes to capture in Object Mode. Enable them for rendering and
   position them together as they should appear in the billboard.
2. Open the 3D View sidebar with **N**, then select **LODgfx**.
3. Choose an output `.png` path in an existing directory, the number of views,
   square view size, and Cycles samples. A `//` path is relative to the blend
   file; save the blend file first when using a relative path.
4. Click **Render LOD Strip**. The output is a single RGBA PNG of
   `(view size × views)` by `view size` pixels.

The first view looks toward the object from the negative Y direction. Subsequent
views move counterclockwise around the world Z axis, as viewed from above, and
are placed left to right at equal angular intervals. All views share the same
orthographic framing and transparent background. The active frame, selected
meshes, their materials, the scene world and render-enabled lights are used;
other objects are not rendered. Use suitable lighting and materials for the
desired appearance. Larger strips are limited to 16,777,216 pixels.

This tool renders color billboards; it does not generate normal/specular maps,
billboard geometry, I3D files, or configure GIANTS Engine shaders. Import and
configure the resulting texture and LOD assets separately for your FS25
workflow.
