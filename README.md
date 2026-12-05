# 3dArtTools LODgfxRecorder

**Author:** Sebastian Beindorf ([@3xi](https://github.com/3xi))

LODgfxRecorder creates horizontal billboard texture strips from radial views
of a selected mesh in Blender.

The default output is eight `256 × 256` px views arranged in a
`2048 × 256` px PNG or EXR file.

## Requirements

- Blender 5.2.0 or newer
- A selected mesh object
- At least one material
- A Principled BSDF material is recommended

## Installation

1. Open Blender.
2. Open **Edit > Preferences > Get Extensions**.
3. Select **Install from Disk**.
4. Install `3dArtTools_LODgfxRecorder-0.2.0.zip` from `dist`.
5. Enable the extension.

The **Open README** button opens the documentation in **Notepad**.

### Uninstallation

Open **Edit > Preferences > Add-ons or Extensions**, select
**3dArtTools LODgfxRecorder** and use the confirmed **Uninstall** button in
the add-on preferences.

Open the panel in the 3D Viewport sidebar:

**N > 3dArtTools > LODgfxRecorder**

The **Open README** button opens this documentation in the configured
interface language.

## Quick Start

1. Select the target mesh.
2. Configure the capture settings.
3. Select the desired maps under **Material maps**.
4. Optionally select **Create preview camera**.
5. Select **View preview** to inspect the first view.
6. Select **Start capture**.

## Capture Methods

### Camera around model

The camera orbits around the model. This is the default method.

### Rotate model

The model is temporarily rotated around its origin for comparison captures.
The source object is restored after capture.

## Settings

| Setting | Description |
| --- | --- |
| Capture method | Orbit the camera or rotate the model |
| Views | Number of radial captures |
| Angle step | Angle between two captures |
| Camera distance | `0` selects an automatic distance |
| Elevation | Camera height relative to the horizontal plane |
| Projection | Orthographic or perspective |
| Orthographic scale | Framing for orthographic captures |
| Focal length | Lens setting for perspective captures |
| Image position | Model offset using lens shift |
| Transparent background | Alpha background for the output |
| Output folder | Target directory; empty uses automatic selection |

Horizontal and vertical position values are dimensionless lens-shift values.
Positive horizontal values move the model right; negative values move it left.
Positive vertical values move it up; negative values move it down.

## Expert Mode

Expert mode provides:

- Start angle
- Individual frame width and height
- Fixed or variable strip width
- Strip column count
- Cycles render samples
- Filename prefix
- Background color
- Overwrite existing files

Fixed strip width pads missing views to the configured column count. Variable
strip width produces exactly the number of captured views.

The final output is limited to 16 megapixels.

## Output Folder

A manually selected output folder takes priority.

When the field is empty, LODgfxRecorder uses:

1. the directory of the first image texture found in the material;
2. the directory of the saved `.blend` file;
3. the current working directory for an unsaved scene.

## Filenames

By default, files use:

```text
<ObjectName>_<MapName>.png
<ObjectName>_<MapName>.exr
```

A custom prefix can be set in Expert mode:

```text
<Prefix>_<ObjectName>_<MapName>.png
```

Existing files are preserved unless overwriting is enabled. When overwriting
is disabled, a numbered filename is created instead.

## Map Selection

LODgfxRecorder provides 37 map variants:

| Group | Maps |
| --- | --- |
| Basic | Diffuse, Alpha, Normal, Specular IOR Level, Roughness, Metallic, Emission |
| Surface | IOR, Thin Wall, Weight, Diffuse Roughness, Specular Tint, Anisotropic, Rotation, Tangent, Transmission, Emission Strength |
| Layers | Subsurface, Radius, Scale, IOR, Anisotropy, Coat, Coat Roughness, Coat IOR, Coat Tint, Coat Normal, Sheen, Sheen Roughness, Sheen Tint, Thin Film Thickness, Thin Film IOR |
| Geometry | Ambient Occlusion, UV, Position, Depth, Geometry Normal |

Unsupported or missing material channels are disabled. Connected channels and
channels changed from Principled BSDF defaults may be preselected when the
target mesh changes.

### PNG

PNG output is 8-bit RGBA. Diffuse, emission and tint maps are treated as sRGB
textures. Other data maps are exported as linear values.

Alpha premultiplication is removed before PNG export so partially transparent
colors are not darkened.

### Float EXR

The following values are exported as Float EXR:

- IOR
- Subsurface Radius
- Subsurface Scale
- Subsurface IOR
- Subsurface Anisotropy
- Coat IOR
- Emission Strength
- Thin-Film Thickness
- Thin-Film IOR
- Position
- Depth

EXR preserves values outside the PNG `0–1` range. With partial transparency,
RGB values follow the render premultiplication convention.

## Important Notes

- This tool is a **camera-based view capture**, not a UV texture bake.
- It does not export compositor passes, Cryptomatte or arbitrary shader outputs.
- Diffuse Color is exported without illumination.
- Normal, Coat Normal and Tangent use RGB-normal-vector representations.
- Position contains world coordinates.
- Depth contains camera-relative depth.
- UV exports `U`, `V`, `0` as RGB. It requires a UV map and is not suitable for
  preserving UDIM or multi-tiled coordinates unchanged.
- The PNG and EXR files are source textures for further shader preparation.
  Channel layout, normal conventions and target format must match the game shader.

  

## License

GPL-3.0-or-later


# 3dArtTools LODgfxRecorder

**Author:** Sebastian Beindorf ([@3xi](https://github.com/3xi))

LODgfxRecorder creates horizontal billboard texture strips from radial views
of a selected mesh in Blender.

The default output is eight `256 × 256` px views arranged in a
`2048 × 256` px PNG or EXR file.

## Requirements

- Blender 5.2.0 or newer
- A selected mesh object
- At least one material
- A Principled BSDF material is recommended

## Installation

1. Open Blender.
2. Open **Edit > Preferences > Get Extensions**.
3. Select **Install from Disk**.
4. Install `3dArtTools_LODgfxRecorder-0.2.0.zip` from `dist`.
5. Enable the extension.

The **Open README** button opens the documentation in **Notepad**.

### Uninstallation

Open **Edit > Preferences > Add-ons or Extensions**, select
**3dArtTools LODgfxRecorder** and use the confirmed **Uninstall** button in
the add-on preferences.

Open the panel in the 3D Viewport sidebar:

**N > 3dArtTools > LODgfxRecorder**

The **Open README** button opens this documentation in the configured
interface language.

## Quick Start

1. Select the target mesh.
2. Configure the capture settings.
3. Select the desired maps under **Material maps**.
4. Optionally select **Create preview camera**.
5. Select **View preview** to inspect the first view.
6. Select **Start capture**.

## Capture Methods

### Camera around model

The camera orbits around the model. This is the default method.

### Rotate model

The model is temporarily rotated around its origin for comparison captures.
The source object is restored after capture.

## Settings

| Setting | Description |
| --- | --- |
| Capture method | Orbit the camera or rotate the model |
| Views | Number of radial captures |
| Angle step | Angle between two captures |
| Camera distance | `0` selects an automatic distance |
| Elevation | Camera height relative to the horizontal plane |
| Projection | Orthographic or perspective |
| Orthographic scale | Framing for orthographic captures |
| Focal length | Lens setting for perspective captures |
| Image position | Model offset using lens shift |
| Transparent background | Alpha background for the output |
| Output folder | Target directory; empty uses automatic selection |

Horizontal and vertical position values are dimensionless lens-shift values.
Positive horizontal values move the model right; negative values move it left.
Positive vertical values move it up; negative values move it down.

## Expert Mode

Expert mode provides:

- Start angle
- Individual frame width and height
- Fixed or variable strip width
- Strip column count
- Cycles render samples
- Filename prefix
- Background color
- Overwrite existing files

Fixed strip width pads missing views to the configured column count. Variable
strip width produces exactly the number of captured views.

The final output is limited to 16 megapixels.

## Output Folder

A manually selected output folder takes priority.

When the field is empty, LODgfxRecorder uses:

1. the directory of the first image texture found in the material;
2. the directory of the saved `.blend` file;
3. the current working directory for an unsaved scene.

## Filenames

By default, files use:

```text
<ObjectName>_<MapName>.png
<ObjectName>_<MapName>.exr
```

A custom prefix can be set in Expert mode:

```text
<Prefix>_<ObjectName>_<MapName>.png
```

Existing files are preserved unless overwriting is enabled. When overwriting
is disabled, a numbered filename is created instead.

## Map Selection

LODgfxRecorder provides 37 map variants:

| Group | Maps |
| --- | --- |
| Basic | Diffuse, Alpha, Normal, Specular IOR Level, Roughness, Metallic, Emission |
| Surface | IOR, Thin Wall, Weight, Diffuse Roughness, Specular Tint, Anisotropic, Rotation, Tangent, Transmission, Emission Strength |
| Layers | Subsurface, Radius, Scale, IOR, Anisotropy, Coat, Coat Roughness, Coat IOR, Coat Tint, Coat Normal, Sheen, Sheen Roughness, Sheen Tint, Thin Film Thickness, Thin Film IOR |
| Geometry | Ambient Occlusion, UV, Position, Depth, Geometry Normal |

Unsupported or missing material channels are disabled. Connected channels and
channels changed from Principled BSDF defaults may be preselected when the
target mesh changes.

### PNG

PNG output is 8-bit RGBA. Diffuse, emission and tint maps are treated as sRGB
textures. Other data maps are exported as linear values.

Alpha premultiplication is removed before PNG export so partially transparent
colors are not darkened.

### Float EXR

The following values are exported as Float EXR:

- IOR
- Subsurface Radius
- Subsurface Scale
- Subsurface IOR
- Subsurface Anisotropy
- Coat IOR
- Emission Strength
- Thin-Film Thickness
- Thin-Film IOR
- Position
- Depth

EXR preserves values outside the PNG `0–1` range. With partial transparency,
RGB values follow the render premultiplication convention.

## Important Notes

- This tool is a **camera-based view capture**, not a UV texture bake.
- It does not export compositor passes, Cryptomatte or arbitrary shader outputs.
- Diffuse Color is exported without illumination.
- Normal, Coat Normal and Tangent use RGB-normal-vector representations.
- Position contains world coordinates.
- Depth contains camera-relative depth.
- UV exports `U`, `V`, `0` as RGB. It requires a UV map and is not suitable for
  preserving UDIM or multi-tiled coordinates unchanged.
- The PNG and EXR files are source textures for further shader preparation.
  Channel layout, normal conventions and target format must match the game shader.


## License

GPL-3.0-or-later

