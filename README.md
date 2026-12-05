
# 3dArtTools LODgfxRecorder Blender Addon
### Author Sebastian Beindorf

<img width="2420" height="1300" alt="LODgfxRecorder_ShaderMaps" src="https://github.com/user-attachments/assets/7482dc37-3c0f-43ba-a29a-1aff2d1838ad" />

Blender Addon download
https://drive.google.com/file/d/1dIMsi7AKSPoVnW9oIHxAXiSTda_DWEb0/view?usp=drive_link

## English

**LODgfxRecorder** creates horizontal billboard texture strips from radial views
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


## Deutsch

**LODgfxRecorder** erstellt aus einem ausgewählten Mesh horizontal angeordnete
Billboard-Texturstreifen. Das Add-on erfasst das Modell aus mehreren radialen
Ansichten und exportiert für jede ausgewählte Principled-BSDF- oder
Geometrie-Map eine eigene Datei.

Standardausgabe: acht Ansichten mit je `256 × 256` Pixel in einer
`2048 × 256` px großen PNG- oder EXR-Datei.

## Voraussetzungen

- Blender 5.2.0 oder neuer
- Ein ausgewähltes Mesh-Objekt
- Mindestens ein Material
- Empfohlen: ein Principled-BSDF-Material

## Installation

1. Blender öffnen.
2. Zu **Edit > Preferences > Get Extensions** wechseln.
3. **Install from Disk** auswählen.
4. Das ZIP-Paket `3dArtTools_LODgfxRecorder-0.2.0.zip` aus `dist` wählen.
5. Die Erweiterung aktivieren.

Über **README öffnen** wird die Dokumentation in **Notepad** geöffnet.

### Deinstallation

Unter **Edit > Preferences > Add-ons oder Extensions** die Erweiterung
**3dArtTools LODgfxRecorder** auswählen. Dort steht in den Add-on-Einstellungen
der bestätigte Button **Deinstallieren** zur Verfügung.

Das Panel befindet sich in der 3D-Viewport-Seitenleiste:
**N > 3dArtTools > LODgfxRecorder**


## Schnellstart

1. Das Ziel-Mesh auswählen.
2. Die Aufnahmeparameter im Panel einstellen.
3. Die gewünschten Maps unter **Material-Maps** auswählen.
4. Optional **Vorschaukamera erstellen** anklicken.
5. Mit **Vorschau ansehen** den ersten Aufnahmewinkel prüfen.
6. **Aufnahme starten** anklicken.

Die Vorschaukamera wird in der Szene gespeichert und kann mit
**Vorschaukamera aktualisieren** erneut auf die aktuellen Einstellungen
eingestellt werden. Aufgezeichnet werden die Parameter des Panels. Eine freie
Transformation der Vorschaukamera wird nicht als Arbeitsweise vorausgesetzt.

## Aufnahmeverfahren

### Kamera um Modell bewegen

Die Kamera läuft um das Modell. Dies ist das Standardverfahren.

### Modell drehen

Das Modell wird für Vergleichsaufnahmen um seinen Ursprung gedreht. Das Objekt
bleibt nach der Aufnahme unverändert.


## Grundeinstellungen

| Einstellung | Bedeutung |
| --- | --- |
| Aufnahmemethode | Kamera orbitieren oder Modell drehen |
| Ansichten | Anzahl der aufgenommenen radialen Ansichten |
| Winkelabstand | Winkel zwischen zwei Aufnahmen |
| Distanz | Kameradistanz; `0` verwendet eine automatische Distanz |
| Elevation | Kamerahöhe relativ zur Horizontalebene |
| Projektion | Orthografisch oder perspektivisch |
| Orthogröße | Bildausschnitt für orthografische Aufnahmen |
| Brennweite | Kameralinseneinstellung für perspektivische Aufnahmen |
| Bildposition | Verschiebung des Modells durch Lens Shift |
| Transparenter Hintergrund | Alpha-Hintergrund in der Ausgabe |
| Ausgabeordner | Zielverzeichnis; leer bedeutet automatische Auswahl |

Die Werte für **Horizontal** und **Vertikal** sind dimensionslose
Lens-Shift-Werte. Positive Werte verschieben das Modell nach rechts bzw. oben,
negative Werte entsprechend nach links bzw. unten.

## Expertenmodus

Im Expertenmodus stehen zusätzliche Einstellungen zur Verfügung:

- Startwinkel
- Breite und Höhe eines Einzelbilds
- feste oder variable Streifenbreite
- Anzahl der Streifen-Spalten
- Cycles-Samples
- Dateinamen-Präfix
- Hintergrundfarbe
- Überschreiben vorhandener Dateien

Bei einer festen Streifenbreite wird die Ausgabe auf die eingestellte Spaltenzahl
aufgefüllt. Bei variabler Streifenbreite enthält die Datei genau die Anzahl der
aufgenommenen Ansichten.

Der gesamte Ausgabeumfang ist auf 16 Megapixel begrenzt.

## Ausgabeordner

Ein manuell gewählter Ausgabeordner hat Vorrang.

Wenn kein Ausgabeordner gesetzt ist, verwendet das Add-on:

1. das Verzeichnis der ersten gefundenen Bildtextur des Materials;
2. das Verzeichnis der gespeicherten `.blend`-Datei;
3. bei einer nicht gespeicherten Szene das aktuelle Arbeitsverzeichnis.

## Dateinamen

Standardmäßig werden Dateien nach folgendem Schema erstellt:

```text
<Objektname>_<MapName>.png
<Objektname>_<MapName>.exr
```

Ein eigenes Präfix kann im Expertenmodus gesetzt werden:

```text
<Präfix>_<Objektname>_<MapName>.png
```

Vorhandene Dateien werden standardmäßig nicht überschrieben. Stattdessen erhält
eine neue Datei einen nummerierten Namen.

## TextureMap-Auswahl

LODgfxRecorder stellt 37 Map-Varianten bereit:

| Gruppe | Enthaltene Maps |
| --- | --- |
| Basis | Diffuse, Alpha, Normal, Specular IOR Level, Roughness, Metallic, Emission |
| Oberfläche | IOR, Thin Wall, Weight, Diffuse Roughness, Specular Tint, Anisotropic, Rotation, Tangent, Transmission, Emission Strength |
| Schichten | Subsurface, Radius, Scale, IOR, Anisotropy, Coat, Coat Roughness, Coat IOR, Coat Tint, Coat Normal, Sheen, Sheen Roughness, Sheen Tint, Thin Film Thickness, Thin Film IOR |
| Geometrie | Ambient Occlusion, UV, Position, Depth, Geometry Normal |

Nicht unterstützte oder im verwendeten Material fehlende Kanäle werden
deaktiviert. Verbundene beziehungsweise gegenüber dem Principled-Standardwert
veränderte Kanäle können beim Wechsel des Ziel-Meshes automatisch vorausgewählt
werden.

### PNG

PNG-Dateien sind 8-Bit-RGBA-Ausgaben. Diffuse, Emission und Material-Tint-Maps
werden als sRGB-Farbtexturen behandelt. Alle übrigen normalen Daten-Maps werden
linear exportiert.

Vor dem PNG-Export wird Alpha-Vormultiplikation entfernt, damit halbtransparente
Farben nicht zusätzlich abgedunkelt werden.

### Float-EXR

Folgende Werte werden als Float-EXR exportiert:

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

EXR behält Werte außerhalb des PNG-Bereichs `0–1`. Bei Teiltransparenz werden
die RGB-Werte der Render-Konvention entsprechend vormultipliziert; zum Lesen
unassoziierter Daten können die Werte durch Alpha geteilt werden.

## Wichtige Hinweise

- Das Tool ist eine **kamerabasierte Ansichtserfassung**, kein UV-Textur-Bake.
- Es rendert keine Compositor-Passes, Cryptomatte oder beliebigen
  Shader-Ausgänge.
- Diffuse Color wird unbeleuchtet exportiert.
- Normal, Coat Normal und Tangent werden als RGB-Normalvektoren berechnet.
- Position enthält Weltkoordinaten.
- Depth enthält kamerabezogene Z-Tiefe.
- UV exportiert `U`, `V`, `0` als RGB. Ohne UV-Layer am Mesh ist die Map nicht
  verfügbar und wird nicht für unveränderte UDIM- oder mehrfach gekachelte
  Koordinaten empfohlen.
- Die Ausgaben sind Ausgangsmaterial für eine weitere Shader-Aufbereitung.
  Kanalbelegung, Normal-Konvention und Zielformat müssen zum Zielshader passen.


## Lizenz
GPL-3.0-or-later
