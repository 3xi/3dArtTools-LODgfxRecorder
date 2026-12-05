bl_info = {
    "name": "3dArtTools LODgfxRecorder",
    "author": "3dArtTools Sebastian Beindorf",
    "version": (1, 0, 0),
    "blender": (5, 2, 0),
    "location": "View3D > Sidebar > 3dArtTools > LODgfxRecorder",
    "description": "Create billboard texture strips from radial model views",
    "category": "Render",
}

import math
import os
import subprocess
import tempfile
from array import array
from pathlib import Path

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, FloatVectorProperty, IntProperty, PointerProperty, StringProperty
from mathutils import Matrix, Vector


_UI_TRANSLATIONS = {
    "Modus": "Mode",
    "Einfach": "Simple",
    "Experte": "Expert",
    "Wichtige Einstellungen": "Important settings",
    "Alle Einstellungen": "All settings",
    "Aufnahmemethode": "Capture Method",
    "Kamera um Modell": "Camera around model",
    "Die Kamera umkreist das Modell": "The camera orbits around the model",
    "Modell drehen": "Rotate model",
    "Das temporäre Modell wird um seinen Ursprung gedreht": "Temporarily rotate the model around its origin",
    "Ansichten": "Views",
    "Winkelabstand": "Angle step",
    "Startwinkel": "Start angle",
    "Einzelbild Breite": "Frame width",
    "Einzelbild Höhe": "Frame height",
    "Feste Streifenbreite verwenden": "Use fixed strip width",
    "Streifen-Spalten": "Strip columns",
    "Kameradistanz (0 = automatisch)": "Camera distance (0 = automatic)",
    "Abstand zum Ziel; bei orthografischer Projektion bestimmt die Orthogröße den Bildausschnitt": "Distance to target; with orthographic projection, orthographic scale controls the framing",
    "Kamerahöhe / Elevation": "Camera height / elevation",
    "Horizontal": "Horizontal",
    "Horizontale Bildposition: positiv nach rechts, negativ nach links; 0 = zentriert": "Horizontal image position: positive moves right, negative moves left; 0 centers",
    "Vertikal": "Vertical",
    "Vertikale Bildposition: positiv nach oben, negativ nach unten; 0 = zentriert": "Vertical image position: positive moves up, negative moves down; 0 centers",
    "Orthogröße (0 = automatisch)": "Orthographic scale (0 = automatic)",
    "Projektion": "Projection",
    "Orthografisch": "Orthographic",
    "Orthografische Kamera": "Orthographic camera",
    "Perspektivisch": "Perspective",
    "Perspektivische Kamera": "Perspective camera",
    "Brennweite (mm)": "Focal length (mm)",
    "Render Samples": "Render Samples",
    "Dateiname-Präfix": "Filename prefix",
    "Transparenter Hintergrund": "Transparent background",
    "Hintergrundfarbe": "Background color",
    "Ausgabeordner": "Output folder",
    "Vorhandene Dateien überschreiben": "Overwrite existing files",
    "Texture-Gruppe": "Texture group",
    "Basis": "Basic",
    "Diffuse Color, Alpha, Normal und grundlegende Material-Maps": "Diffuse color, alpha, normal and basic material maps",
    "Oberfläche": "Surface",
    "Weitere Principled-Kanäle, Transmission und Emissionsstärke": "Additional Principled channels, transmission and emission strength",
    "Schichten": "Layers",
    "Subsurface, Coat, Sheen und Thin Film": "Subsurface, coat, sheen and thin film",
    "Geometrie": "Geometry",
    "AO, UV, Position, Tiefe und Geometrie-Normalen": "AO, UV, position, depth and geometry normals",
    "AO-Distanz": "AO distance",
    "Suchradius für Selbstverschattung am aufgenommenen Mesh": "Search radius for mesh self-shadowing",
    "Aufnahme starten": "Start capture",
    "Ausgabe": "Output",
    "Maps ausgewählt (alle Gruppen)": "Maps selected (all groups)",
    "Ein Mesh-Objekt auswählen.": "Select a mesh object.",
    "Mindestens eine Material-Map auswählen.": "Select at least one material map.",
    "Dem Mesh ein Material zuweisen.": "Assign a material to the mesh.",
    "Nicht verfügbar": "Not available",
    "Vorschaukamera aktualisieren": "Update preview camera",
    "Vorschaukamera erstellen": "Create preview camera",
    "Vorschau ansehen": "View preview",
    "Methode": "Method",
    "Distanz (0 = auto)": "Distance (0 = auto)",
    "Elevation": "Elevation",
    "Bildposition": "Image position",
    "Vorgabe": "Default",
    "Material-Maps": "Material maps",
    "Gruppe": "Group",
    "Alle": "All",
    "Keine": "None",
    "UV erfordert eine UV-Map am Mesh.": "UV requires a UV map on the mesh.",
    "Principled-Material erforderlich.": "A Principled material is required.",
    "Experten-Einstellungen": "Expert settings",
    "Präfix": "Prefix",
    "README": "README",
    "README öffnen": "Open README",
    "Deinstallieren": "Uninstall",
    "LODgfxRecorder wird vollständig aus Blender entfernt.": "LODgfxRecorder will be completely removed from Blender.",
    "Add-on entfernen": "Remove add-on",
    "Erweiterung entfernen": "Remove extension",
    "Texture-Auswahl": "Texture selection",
    "Ändert die Auswahl über alle Texture-Gruppen hinweg": "Changes the selection across all texture groups",
    "Erstellt oder aktualisiert eine dauerhafte Kamera für die erste Aufnahme; das Mesh bleibt unverändert": "Creates or updates a persistent camera for the first view; the mesh remains unchanged",
    "Zeigt die Vorschaukamera im aktuellen Viewport und setzt die Szenenauflösung auf ein Einzelbild": "Shows the preview camera in the current viewport and sets scene resolution to one frame",
    "Billboard-Maps erstellen": "Create billboard maps",
    "Nimmt radiale Ansichten auf und exportiert die gewählten Material-Maps als PNG-Streifen": "Captures radial views and exports selected material maps as PNG strips",
    "DiffuseMap": "Diffuse Map",
    "AlphaMap": "Alpha Map",
    "NormalMap": "Normal Map",
    "SpecularMap": "Specular Map",
    "RoughnessMap": "Roughness Map",
    "MetallicMap": "Metallic Map",
    "EmissivMap": "Emission Map",
    "Mindestens": "At least",
    "Spalten einstellen.": "columns required.",
    "px": "px",
}


def _ui_is_english():
    try:
        return str(bpy.app.translation.locale).lower().startswith("en")
    except Exception:
        return False


def _t(text):
    if _ui_is_english():
        return _UI_TRANSLATIONS.get(text, text)
    return text


BASIC_MAPS = (
    ("DIFFUSE", "DiffuseMap", "use_diffuse"),
    ("ALPHA", "AlphaMap", "use_alpha_map"),
    ("NORMAL", "NormalMap", "use_normal"),
    ("SPECULAR", "SpecularMap", "use_specular"),
    ("ROUGHNESS", "RoughnessMap", "use_roughness"),
    ("METALLIC", "MetallicMap", "use_metallic"),
    ("EMISSION", "EmissivMap", "use_emission"),
)
EXTRA_SOCKET_MAPS = (
    ("IOR", "IORMap", ("IOR",), "SURFACE"),
    ("THIN_WALL", "ThinWallMap", ("Thin Wall",), "SURFACE"),
    ("WEIGHT", "WeightMap", ("Weight",), "SURFACE"),
    ("DIFFUSE_ROUGHNESS", "DiffuseRoughnessMap", ("Diffuse Roughness",), "SURFACE"),
    ("SPECULAR_TINT", "SpecularTintMap", ("Specular Tint",), "SURFACE"),
    ("ANISOTROPIC", "AnisotropicMap", ("Anisotropic",), "SURFACE"),
    ("ANISOTROPIC_ROTATION", "AnisotropicRotationMap", ("Anisotropic Rotation",), "SURFACE"),
    ("TANGENT", "TangentMap", ("Tangent",), "SURFACE"),
    ("TRANSMISSION", "TransmissionMap", ("Transmission Weight", "Transmission"), "SURFACE"),
    ("EMISSION_STRENGTH", "EmissionStrengthMap", ("Emission Strength",), "SURFACE"),
    ("SUBSURFACE", "SubsurfaceMap", ("Subsurface Weight", "Subsurface"), "LAYERS"),
    ("SUBSURFACE_RADIUS", "SubsurfaceRadiusMap", ("Subsurface Radius",), "LAYERS"),
    ("SUBSURFACE_SCALE", "SubsurfaceScaleMap", ("Subsurface Scale",), "LAYERS"),
    ("SUBSURFACE_IOR", "SubsurfaceIORMap", ("Subsurface IOR",), "LAYERS"),
    ("SUBSURFACE_ANISOTROPY", "SubsurfaceAnisotropyMap", ("Subsurface Anisotropy",), "LAYERS"),
    ("COAT", "CoatMap", ("Coat Weight", "Clearcoat"), "LAYERS"),
    ("COAT_ROUGHNESS", "CoatRoughnessMap", ("Coat Roughness", "Clearcoat Roughness"), "LAYERS"),
    ("COAT_IOR", "CoatIORMap", ("Coat IOR",), "LAYERS"),
    ("COAT_TINT", "CoatTintMap", ("Coat Tint",), "LAYERS"),
    ("COAT_NORMAL", "CoatNormalMap", ("Coat Normal", "Clearcoat Normal"), "LAYERS"),
    ("SHEEN", "SheenMap", ("Sheen Weight", "Sheen"), "LAYERS"),
    ("SHEEN_ROUGHNESS", "SheenRoughnessMap", ("Sheen Roughness",), "LAYERS"),
    ("SHEEN_TINT", "SheenTintMap", ("Sheen Tint",), "LAYERS"),
    ("THIN_FILM_THICKNESS", "ThinFilmThicknessMap", ("Thin Film Thickness",), "LAYERS"),
    ("THIN_FILM_IOR", "ThinFilmIORMap", ("Thin Film IOR",), "LAYERS"),
)
GEOMETRY_MAPS = (
    ("AO", "AmbientOcclusionMap", "use_ao"),
    ("UV", "UVMap", "use_uv"),
    ("POSITION", "PositionMap", "use_position"),
    ("DEPTH", "DepthMap", "use_depth"),
    ("GEOMETRY_NORMAL", "GeometryNormalMap", "use_geometry_normal"),
)
MAPS = BASIC_MAPS + tuple(
    (key, label, f"use_{key.lower()}") for key, label, _, _ in EXTRA_SOCKET_MAPS
) + GEOMETRY_MAPS
SOCKET_NAMES = {
    "DIFFUSE": ("Base Color",),
    "ALPHA": ("Alpha",),
    "NORMAL": ("Normal",),
    "SPECULAR": ("Specular IOR Level", "Specular"),
    "ROUGHNESS": ("Roughness",),
    "METALLIC": ("Metallic",),
    "EMISSION": ("Emission Color", "Emission"),
}
SOCKET_NAMES.update({key: sockets for key, _, sockets, _ in EXTRA_SOCKET_MAPS})
COLOR_MAPS = {"DIFFUSE", "EMISSION", "SPECULAR_TINT", "COAT_TINT", "SHEEN_TINT"}
NORMAL_MAPS = {"NORMAL", "COAT_NORMAL", "GEOMETRY_NORMAL", "TANGENT"}
FLOAT_MAPS = {
    "IOR", "SUBSURFACE_RADIUS", "SUBSURFACE_SCALE", "SUBSURFACE_IOR",
    "SUBSURFACE_ANISOTROPY", "COAT_IOR", "EMISSION_STRENGTH",
    "THIN_FILM_THICKNESS", "THIN_FILM_IOR", "POSITION", "DEPTH",
}
GEOMETRY_KEYS = {key for key, _, _ in GEOMETRY_MAPS}
MAP_GROUPS = {
    **{key: "BASIC" for key, _, _ in BASIC_MAPS},
    **{key: group for key, _, _, group in EXTRA_SOCKET_MAPS},
    **{key: "GEOMETRY" for key in GEOMETRY_KEYS},
}
MAP_BY_KEY = {key: (label, property_name) for key, label, property_name in MAPS}


def _principled_node(material):
    if material and material.use_nodes and material.node_tree:
        return next((node for node in material.node_tree.nodes if node.type == "BSDF_PRINCIPLED"), None)
    return None


def _map_socket(material, map_key):
    node = _principled_node(material)
    if not node:
        return None
    for name in SOCKET_NAMES.get(map_key, ()):
        socket = next((item for item in node.inputs if item.name == name), None)
        if socket is not None:
            return socket
    return None


def _supported_maps(obj):
    supported = set()
    if not obj or obj.type != "MESH":
        return supported
    supported.update(GEOMETRY_KEYS - {"UV"})
    if obj.data.uv_layers:
        supported.add("UV")
    for slot in obj.material_slots:
        material = slot.material
        if not material:
            continue
        principled = _principled_node(material)
        if principled is None:
            supported.update(("DIFFUSE", "ALPHA"))
            continue
        supported.update(key for key in SOCKET_NAMES if _map_socket(material, key))
    return supported


def _detected_maps(obj):
    detected = set()
    defaults = {
        "ALPHA": 1.0,
        "NORMAL": (0.0, 0.0, 0.0),
        "SPECULAR": 0.5,
        "ROUGHNESS": 0.5,
        "METALLIC": 0.0,
        "EMISSION": (0.0, 0.0, 0.0, 1.0),
    }
    for slot in obj.material_slots:
        material = slot.material
        if not material:
            continue
        detected.add("DIFFUSE")
        principled = _principled_node(material)
        if principled is None:
            if material.diffuse_color[3] < 0.999:
                detected.add("ALPHA")
            continue
        for map_key, _, _ in MAPS:
            socket = _map_socket(material, map_key)
            if socket is None:
                continue
            if _find_link(material.node_tree, socket):
                detected.add(map_key)
                continue
            if map_key not in defaults:
                continue
            value = _socket_value(socket, None)
            default = defaults[map_key]
            if isinstance(value, (int, float)) and isinstance(default, (int, float)):
                changed = abs(value - default) > 0.000001
            elif isinstance(value, tuple) and isinstance(default, tuple):
                changed = any(abs(left - right) > 0.000001 for left, right in zip(value, default))
            else:
                changed = False
            if changed:
                detected.add(map_key)
    return detected


def _find_link(tree, socket):
    if socket is None:
        return None
    return next((link for link in tree.links if link.to_socket == socket), None)


def _socket_value(socket, fallback):
    if socket is None:
        return fallback
    value = socket.default_value
    if socket.type in {"VALUE", "BOOLEAN", "INT"}:
        return float(value)
    return tuple(value)


def _as_rgba(value, default=(0.0, 0.0, 0.0, 1.0)):
    if isinstance(value, (int, float)):
        return (float(value), float(value), float(value), 1.0)
    value = tuple(value)
    if len(value) == 3:
        return (*value, 1.0)
    if len(value) == 4:
        return value
    return default


def _new_principled(material):
    material.use_nodes = True
    nodes = material.node_tree.nodes
    node = next((item for item in nodes if item.type == "BSDF_PRINCIPLED"), None)
    if node is None:
        node = nodes.new("ShaderNodeBsdfPrincipled")
        node.location = (0, 0)
        node.inputs["Base Color"].default_value = material.diffuse_color
        node.inputs["Alpha"].default_value = material.diffuse_color[3]
    return node


def _default_channel(material, map_key, socket):
    if material and not material.use_nodes and map_key == "DIFFUSE":
        return tuple(material.diffuse_color)
    if material and not material.use_nodes and map_key == "ALPHA":
        return float(material.diffuse_color[3])
    if socket is not None:
        return _socket_value(socket, 0.0)
    if map_key == "NORMAL":
        return (0.0, 0.0, 1.0)
    return 0.0


def _make_emission_material(source_material, map_key, slot_index, settings=None):
    if source_material:
        material = source_material.copy()
        material.name = f"LODgfx_{slot_index}_{map_key}_{source_material.name}"
    else:
        material = bpy.data.materials.new(f"LODgfx_{slot_index}_{map_key}_Default")
        material.diffuse_color = (0.8, 0.8, 0.8, 1.0)
    material.use_nodes = True
    tree = material.node_tree
    nodes = tree.nodes
    principled = _new_principled(material)
    source_socket = _map_socket(material, map_key)
    alpha_socket = principled.inputs.get("Alpha")
    source_link = _find_link(tree, source_socket)
    alpha_link = _find_link(tree, alpha_socket)
    source_type = source_socket.type if source_socket else None
    source_output = source_link.from_socket if source_link else None
    alpha_output = alpha_link.from_socket if alpha_link else None
    value = _default_channel(source_material, map_key, source_socket)
    alpha_value = _socket_value(alpha_socket, 1.0)
    if not isinstance(alpha_value, (int, float)):
        alpha_value = 1.0

    needed = set()

    def keep_dependencies(node):
        if node in needed:
            return
        needed.add(node)
        for input_socket in node.inputs:
            link = _find_link(tree, input_socket)
            if link:
                keep_dependencies(link.from_node)

    for link in (source_link, alpha_link):
        if link:
            keep_dependencies(link.from_node)
    for node in list(nodes):
        if node not in needed:
            nodes.remove(node)

    if map_key == "AO":
        ao = nodes.new("ShaderNodeAmbientOcclusion")
        ao.only_local = True
        ao.samples = 16
        ao.inputs["Distance"].default_value = settings.ao_distance if settings else 1.0
        source_output = ao.outputs["AO"]
        source_type = "VALUE"
        value = 1.0
    elif map_key == "UV":
        source_output = nodes.new("ShaderNodeTexCoord").outputs["UV"]
    elif map_key == "POSITION":
        source_output = nodes.new("ShaderNodeNewGeometry").outputs["Position"]
    elif map_key == "DEPTH":
        source_output = nodes.new("ShaderNodeCameraData").outputs["View Z Depth"]
        source_type = "VALUE"
    elif map_key in NORMAL_MAPS and source_output is None:
        geometry = nodes.new("ShaderNodeNewGeometry")
        source_output = geometry.outputs["Tangent" if map_key == "TANGENT" else "Normal"]

    emission = nodes.new("ShaderNodeEmission")
    emission.location = (280, 100)
    emission.inputs["Strength"].default_value = 1.0
    if map_key in NORMAL_MAPS:
        scale = nodes.new("ShaderNodeVectorMath")
        scale.operation = "SCALE"
        scale.inputs["Scale"].default_value = 0.5
        tree.links.new(source_output, scale.inputs[0])
        add = nodes.new("ShaderNodeVectorMath")
        add.operation = "ADD"
        add.inputs[1].default_value = (0.5, 0.5, 0.5)
        tree.links.new(scale.outputs[0], add.inputs[0])
        tree.links.new(add.outputs[0], emission.inputs["Color"])
    elif source_type in {"VALUE", "BOOLEAN", "INT"}:
        combined = nodes.new("ShaderNodeCombineColor")
        combined.mode = "RGB"
        if not isinstance(value, (int, float)):
            raise ValueError(f"Der Materialeingang {map_key} liefert keinen Skalarwert.")
        for channel in ("Red", "Green", "Blue"):
            combined.inputs[channel].default_value = float(value)
            if source_output:
                tree.links.new(source_output, combined.inputs[channel])
        tree.links.new(combined.outputs[0], emission.inputs["Color"])
    elif source_output:
        tree.links.new(source_output, emission.inputs["Color"])
    else:
        emission.inputs["Color"].default_value = _as_rgba(value)

    transparent = nodes.new("ShaderNodeBsdfTransparent")
    transparent.location = (280, -100)
    mix = nodes.new("ShaderNodeMixShader")
    mix.location = (500, 60)
    mix.inputs[0].default_value = float(alpha_value)
    if alpha_output:
        tree.links.new(alpha_output, mix.inputs[0])
    tree.links.new(transparent.outputs[0], mix.inputs[1])
    tree.links.new(emission.outputs[0], mix.inputs[2])
    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (700, 60)
    tree.links.new(mix.outputs[0], output.inputs["Surface"])
    return material


def _bounds_center_and_size(obj):
    points = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    minimum = Vector((min(point[i] for point in points) for i in range(3)))
    maximum = Vector((max(point[i] for point in points) for i in range(3)))
    return (minimum + maximum) * 0.5, maximum - minimum


def _target_object(context):
    settings = context.scene.lodgfx_settings
    obj = context.active_object
    if obj and obj.type == "MESH":
        return obj
    if obj and obj == settings.preview_camera:
        target = settings.preview_target
        if target and target.type == "MESH" and target.name in context.scene.objects:
            return target
    return None


def _sync_maps(settings, obj):
    if obj is None:
        return
    available = _supported_maps(obj)
    detected = _detected_maps(obj)
    signature = ":".join(
        [str(obj.as_pointer())]
        + [str(slot.material.as_pointer()) if slot.material else "-" for slot in obj.material_slots]
        + [",".join(sorted(available)), ",".join(sorted(detected))]
    )
    if settings.map_signature != signature:
        for key, _, property_name in MAPS:
            setattr(settings, property_name, key in detected)
        settings.map_signature = signature


def _configure_view(camera, obj, settings, view_index=0, preview=False):
    center, dimensions = _bounds_center_and_size(obj)
    diagonal = max(dimensions.length, 0.1)
    distance = settings.camera_distance or diagonal * 2.5
    aspect_ratio = settings.frame_width / settings.frame_height
    camera.data.type = settings.projection
    camera.data.lens = settings.camera_lens
    camera.data.shift_x = -settings.camera_horizontal_position
    camera.data.shift_y = -settings.camera_vertical_position
    camera.data.ortho_scale = settings.camera_ortho_scale or diagonal * max(1.0, aspect_ratio) * 1.15
    camera.data.clip_start = max(0.001, distance * 0.001)
    camera.data.clip_end = max(1000.0, distance * 10.0)
    camera.data.dof.use_dof = False
    angle = settings.start_angle + view_index * settings.angle_step
    elevation = settings.camera_elevation
    azimuth = angle if settings.capture_method == "CAMERA_ORBIT" else 0.0
    horizontal = math.cos(elevation)
    offset = Vector((math.sin(azimuth) * horizontal, -math.cos(azimuth) * horizontal, math.sin(elevation))) * distance
    location = center + offset
    camera.matrix_world = Matrix.Translation(location) @ (center - location).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    base_matrix = obj.matrix_world.copy()
    if settings.capture_method == "OBJECT_ROTATE":
        pivot = base_matrix.translation
        rotation = Matrix.Translation(pivot) @ Matrix.Rotation(angle, 4, "Z") @ Matrix.Translation(-pivot)
        if preview:
            # Move the preview camera inversely instead of rotating the source mesh.
            camera.matrix_world = rotation.inverted() @ camera.matrix_world
        return rotation @ base_matrix
    return base_matrix


def _preview_signature(obj, settings):
    return (
        obj.as_pointer(),
        tuple(value for row in obj.matrix_world for value in row),
        tuple(tuple(corner) for corner in obj.bound_box),
        settings.capture_method, settings.start_angle, settings.camera_distance,
        settings.camera_elevation, settings.projection, settings.camera_lens,
        settings.camera_ortho_scale, settings.frame_width, settings.frame_height,
        settings.camera_horizontal_position, settings.camera_vertical_position,
    )


_preview_states = {}


def _sync_recorder():
    context = bpy.context
    if context.scene and hasattr(context.scene, "lodgfx_settings") and not bpy.app.is_job_running("RENDER"):
        settings = context.scene.lodgfx_settings
        _sync_maps(settings, _target_object(context))
        camera = settings.preview_camera
        target = settings.preview_target
        if camera and camera.type == "CAMERA" and camera.name in context.scene.objects and target and target.type == "MESH" and target.name in context.scene.objects:
            signature = _preview_signature(target, settings)
            if _preview_states.get(camera.as_pointer()) != signature:
                _configure_view(camera, target, settings, preview=True)
                _preview_states[camera.as_pointer()] = signature
                for area in context.screen.areas if context.screen else ():
                    if area.type == "VIEW_3D":
                        area.tag_redraw()
    return 0.25


def _output_dimensions(settings):
    if settings.pad_to_slots and settings.strip_slots < settings.view_count:
        raise ValueError("Zu wenige Streifen-Spalten.")
    slots = settings.strip_slots if settings.pad_to_slots else settings.view_count
    width = settings.frame_width * slots
    height = settings.frame_height
    if width * height > 16_777_216:
        raise ValueError("Die Ausgabe überschreitet das Limit von 16 Megapixeln.")
    return width, height


def _suggest_output_directory(obj):
    if obj:
        for slot in obj.material_slots:
            material = slot.material
            if material and material.use_nodes and material.node_tree:
                for node in material.node_tree.nodes:
                    if node.type == "TEX_IMAGE" and node.image and node.image.filepath:
                        return os.path.dirname(bpy.path.abspath(node.image.filepath))
    if bpy.data.filepath:
        return os.path.dirname(bpy.data.filepath)
    return os.getcwd()


def _unique_output_path(directory, object_name, label, overwrite, prefix="", extension=".png"):
    base_name = bpy.path.clean_name(prefix or object_name) or "LODgfx"
    file_name = f"{base_name}_{label}{extension}"
    path = Path(directory) / file_name
    if overwrite or not path.exists():
        return path
    index = 1
    while True:
        candidate = path.with_name(f"{path.stem}_{index:03d}{path.suffix}")
        if not candidate.exists():
            return candidate
        index += 1


def _prepare_png_pixels(pixels, map_key):
    # EXR contains premultiplied linear RGB; byte PNG needs straight RGB.
    color_map = map_key in COLOR_MAPS
    for offset in range(0, len(pixels), 4):
        alpha = pixels[offset + 3]
        for channel in range(3):
            value = pixels[offset + channel] / alpha if alpha > 0.0 else 0.0
            value = max(0.0, min(1.0, value))
            if color_map:
                value = 12.92 * value if value <= 0.0031308 else 1.055 * value ** (1.0 / 2.4) - 0.055
            pixels[offset + channel] = value


def _render_capture(context, obj, settings, map_keys, output_directory):
    scene = context.scene
    frame_width = settings.frame_width
    frame_height = settings.frame_height
    output_width, output_height = _output_dimensions(settings)
    old_settings = {
        "camera": scene.camera,
        "engine": scene.render.engine,
        "resolution_x": scene.render.resolution_x,
        "resolution_y": scene.render.resolution_y,
        "resolution_percentage": scene.render.resolution_percentage,
        "film_transparent": scene.render.film_transparent,
        "use_compositing": scene.render.use_compositing,
        "use_sequencer": scene.render.use_sequencer,
        "view_transform": scene.view_settings.view_transform,
        "cycles_samples": scene.cycles.samples if hasattr(scene, "cycles") else None,
        "cycles_use_denoising": scene.cycles.use_denoising,
        "cycles_use_adaptive_sampling": scene.cycles.use_adaptive_sampling,
        "world": scene.world,
        "use_border": scene.render.use_border,
        "use_crop_to_border": scene.render.use_crop_to_border,
        "pixel_aspect_x": scene.render.pixel_aspect_x,
        "pixel_aspect_y": scene.render.pixel_aspect_y,
        "filepath": scene.render.filepath,
        "file_format": scene.render.image_settings.file_format,
        "color_mode": scene.render.image_settings.color_mode,
        "color_depth": scene.render.image_settings.color_depth,
    }
    old_visibility = [(item, item.hide_render) for item in scene.objects]
    camera_data = None
    camera = None
    duplicate = None
    duplicate_mesh = None
    temporary_materials = []
    temporary_world = None
    output_files = []

    try:
        camera_data = bpy.data.cameras.new("LODgfxRecorderCamera")
        camera = bpy.data.objects.new("LODgfxRecorderCamera", camera_data)
        scene.collection.objects.link(camera)
        scene.camera = camera
        _configure_view(camera, obj, settings)

        duplicate = obj.copy()
        duplicate.data = obj.data.copy()
        duplicate_mesh = duplicate.data
        duplicate.name = f"{obj.name}_LODgfxTemporary"
        duplicate.parent = None
        duplicate.matrix_world = obj.matrix_world.copy()
        scene.collection.objects.link(duplicate)
        if not duplicate.material_slots:
            raise ValueError("Das ausgewählte Mesh benötigt mindestens einen Material-Slot.")

        for item in scene.objects:
            if item is not camera and item is not duplicate:
                item.hide_render = True
        duplicate.hide_render = False
        camera.hide_render = False

        temporary_world = old_settings["world"].copy() if old_settings["world"] else bpy.data.worlds.new("LODgfxRecorderWorld")
        temporary_world.name = "LODgfxRecorderWorld_Temporary"
        temporary_world.use_nodes = True
        background = temporary_world.node_tree.nodes.get("Background")
        if background:
            background.inputs["Color"].default_value = settings.background_color
            background.inputs["Strength"].default_value = 1.0
        scene.world = temporary_world

        scene.render.engine = "CYCLES"
        scene.cycles.samples = settings.samples
        scene.cycles.use_denoising = False
        scene.cycles.use_adaptive_sampling = False
        scene.render.resolution_x = frame_width
        scene.render.resolution_y = frame_height
        scene.render.resolution_percentage = 100
        scene.render.film_transparent = settings.transparent_background
        scene.render.use_compositing = False
        scene.render.use_sequencer = False
        scene.render.use_border = False
        scene.render.use_crop_to_border = False
        scene.render.pixel_aspect_x = 1.0
        scene.render.pixel_aspect_y = 1.0
        scene.render.image_settings.file_format = "OPEN_EXR"
        scene.render.image_settings.color_mode = "RGBA"
        scene.render.image_settings.color_depth = "32"
        scene.view_settings.view_transform = "Standard"
        for map_key in map_keys:
            label = MAP_BY_KEY[map_key][0]
            for index, slot in enumerate(duplicate.material_slots):
                replacement = _make_emission_material(obj.material_slots[index].material, map_key, index, settings)
                temporary_materials.append(replacement)
                slot.material = replacement

            pixels = array("f", [0.0]) * (output_width * output_height * 4)
            if not settings.transparent_background:
                background_pixel = (*settings.background_color[:3], 1.0)
                background_row = array("f", background_pixel) * output_width
                row_length = len(background_row)
                for row in range(output_height):
                    start = row * row_length
                    pixels[start:start + row_length] = background_row

            for view_index in range(settings.view_count):
                duplicate.matrix_world = _configure_view(camera, obj, settings, view_index)
                context.view_layer.update()
                # Render Result pixels are not exposed reliably in background Blender.
                with tempfile.TemporaryDirectory(prefix="lodgfx_frame_") as temporary:
                    scene.render.filepath = str(Path(temporary) / "frame.exr")
                    result = bpy.ops.render.render(write_still=True)
                    if "FINISHED" not in result:
                        raise RuntimeError(f"Rendern von Ansicht {view_index + 1} ist fehlgeschlagen.")
                    render_result = bpy.data.images.load(scene.render.filepath, check_existing=False)
                    try:
                        if tuple(render_result.size) != (frame_width, frame_height):
                            raise RuntimeError("Blender hat kein Render-Ergebnis in der erwarteten Auflösung geliefert.")
                        frame = array("f", [0.0]) * (frame_width * frame_height * 4)
                        render_result.pixels.foreach_get(frame)
                    finally:
                        bpy.data.images.remove(render_result)
                row_length = frame_width * 4
                for row in range(frame_height):
                    source_start = row * row_length
                    target_start = (row * output_width + view_index * frame_width) * 4
                    pixels[target_start:target_start + row_length] = frame[source_start:source_start + row_length]

            output_path = _unique_output_path(
                output_directory, obj.name, label, settings.overwrite_existing, settings.file_prefix,
                extension=".exr" if map_key in FLOAT_MAPS else ".png",
            )
            image = bpy.data.images.new(
                f"LODgfx_{label}",
                width=output_width,
                height=output_height,
                alpha=True,
                float_buffer=map_key in FLOAT_MAPS,
                is_data=map_key not in COLOR_MAPS,
            )
            try:
                if map_key not in FLOAT_MAPS:
                    _prepare_png_pixels(pixels, map_key)
                image.pixels.foreach_set(pixels)
                image.filepath_raw = str(output_path)
                image.file_format = "OPEN_EXR" if map_key in FLOAT_MAPS else "PNG"
                image.alpha_mode = "PREMUL" if map_key in FLOAT_MAPS else "STRAIGHT"
                image.save()
                if not output_path.is_file():
                    raise OSError(f"Blender hat die Datei nicht geschrieben: {output_path}")
                output_files.append(output_path)
            finally:
                bpy.data.images.remove(image)

        return output_files
    except (RuntimeError, ValueError, OSError):
        if not settings.overwrite_existing:
            for path in output_files:
                if path.is_file():
                    path.unlink()
        raise
    finally:
        scene.camera = old_settings["camera"]
        scene.render.engine = old_settings["engine"]
        scene.render.resolution_x = old_settings["resolution_x"]
        scene.render.resolution_y = old_settings["resolution_y"]
        scene.render.resolution_percentage = old_settings["resolution_percentage"]
        scene.render.film_transparent = old_settings["film_transparent"]
        scene.render.use_compositing = old_settings["use_compositing"]
        scene.render.use_sequencer = old_settings["use_sequencer"]
        scene.view_settings.view_transform = old_settings["view_transform"]
        if old_settings["cycles_samples"] is not None:
            scene.cycles.samples = old_settings["cycles_samples"]
        scene.cycles.use_denoising = old_settings["cycles_use_denoising"]
        scene.cycles.use_adaptive_sampling = old_settings["cycles_use_adaptive_sampling"]
        scene.world = old_settings["world"]
        for name in ("use_border", "use_crop_to_border", "pixel_aspect_x", "pixel_aspect_y", "filepath"):
            setattr(scene.render, name, old_settings[name])
        for name in ("file_format", "color_mode", "color_depth"):
            setattr(scene.render.image_settings, name, old_settings[name])
        for item, hidden in old_visibility:
            if item.name in bpy.data.objects:
                item.hide_render = hidden
        if duplicate:
            bpy.data.objects.remove(duplicate, do_unlink=True)
        if duplicate_mesh and duplicate_mesh.users == 0:
            bpy.data.meshes.remove(duplicate_mesh)
        if camera:
            bpy.data.objects.remove(camera, do_unlink=True)
        if camera_data and camera_data.users == 0:
            bpy.data.cameras.remove(camera_data)
        for material in temporary_materials:
            if material.users == 0:
                bpy.data.materials.remove(material)
        if temporary_world and temporary_world.users == 0:
            bpy.data.worlds.remove(temporary_world)


class LODGFX_PG_Settings(bpy.types.PropertyGroup):
    mode: EnumProperty(
        name=_t("Modus"),
        items=(( "SIMPLE", _t("Einfach"), _t("Wichtige Einstellungen")), ("EXPERT", _t("Experte"), _t("Alle Einstellungen"))),
        default="SIMPLE",
    )
    capture_method: EnumProperty(
        name=_t("Aufnahmemethode"),
        items=(("CAMERA_ORBIT", _t("Kamera um Modell"), _t("Die Kamera umkreist das Modell")), ("OBJECT_ROTATE", _t("Modell drehen"), _t("Das temporäre Modell wird um seinen Ursprung gedreht"))),
        default="CAMERA_ORBIT",
    )
    view_count: IntProperty(name=_t("Ansichten"), default=8, min=1, max=64)
    angle_step: FloatProperty(name=_t("Winkelabstand"), default=math.radians(45.0), min=math.radians(0.1), max=math.tau, subtype="ANGLE")
    start_angle: FloatProperty(name=_t("Startwinkel"), default=0.0, min=0.0, max=math.tau, subtype="ANGLE")
    frame_width: IntProperty(name=_t("Einzelbild Breite"), default=256, min=8, max=2048)
    frame_height: IntProperty(name=_t("Einzelbild Höhe"), default=256, min=8, max=2048)
    pad_to_slots: BoolProperty(name=_t("Feste Streifenbreite verwenden"), default=True)
    strip_slots: IntProperty(name=_t("Streifen-Spalten"), default=8, min=1, max=64)
    camera_distance: FloatProperty(
        name=_t("Kameradistanz (0 = automatisch)"),
        description=_t("Abstand zum Ziel; bei orthografischer Projektion bestimmt die Orthogröße den Bildausschnitt"),
        default=0.0,
        min=0.0,
        max=100000.0,
        subtype="DISTANCE",
        unit="LENGTH",
    )
    camera_elevation: FloatProperty(name=_t("Kamerahöhe / Elevation"), default=0.0, min=math.radians(-89.0), max=math.radians(89.0), subtype="ANGLE")
    camera_horizontal_position: FloatProperty(
        name=_t("Horizontal"),
        description=_t("Horizontale Bildposition: positiv nach rechts, negativ nach links; 0 = zentriert"),
        default=0.0, soft_min=-1.0, soft_max=1.0,
    )
    camera_vertical_position: FloatProperty(
        name=_t("Vertikal"),
        description=_t("Vertikale Bildposition: positiv nach oben, negativ nach unten; 0 = zentriert"),
        default=0.0, soft_min=-1.0, soft_max=1.0,
    )
    camera_ortho_scale: FloatProperty(name=_t("Orthogröße (0 = automatisch)"), default=0.0, min=0.0, max=100000.0, subtype="DISTANCE", unit="LENGTH")
    projection: EnumProperty(name=_t("Projektion"), items=(("ORTHO", _t("Orthografisch"), _t("Orthografische Kamera")), ("PERSP", _t("Perspektivisch"), _t("Perspektivische Kamera"))), default="ORTHO")
    camera_lens: FloatProperty(name=_t("Brennweite (mm)"), default=50.0, min=1.0, max=300.0)
    samples: IntProperty(name=_t("Render Samples"), default=8, min=1, max=256)
    file_prefix: StringProperty(name=_t("Dateiname-Präfix"), default="")
    transparent_background: BoolProperty(name=_t("Transparenter Hintergrund"), default=True)
    background_color: FloatVectorProperty(name=_t("Hintergrundfarbe"), subtype="COLOR", size=4, min=0.0, max=1.0, default=(0.0, 0.0, 0.0, 1.0))
    output_directory: StringProperty(name=_t("Ausgabeordner"), subtype="DIR_PATH", default="")
    overwrite_existing: BoolProperty(name=_t("Vorhandene Dateien überschreiben"), default=False)
    map_signature: StringProperty(default="", options={"HIDDEN"})
    preview_camera: PointerProperty(type=bpy.types.Object, options={"HIDDEN"})
    preview_target: PointerProperty(type=bpy.types.Object, options={"HIDDEN"})
    use_diffuse: BoolProperty(name=_t("DiffuseMap"), default=True)
    use_alpha_map: BoolProperty(name=_t("AlphaMap"), default=False)
    use_normal: BoolProperty(name=_t("NormalMap"), default=False)
    use_specular: BoolProperty(name=_t("SpecularMap"), default=False)
    use_roughness: BoolProperty(name=_t("RoughnessMap"), default=False)
    use_metallic: BoolProperty(name=_t("MetallicMap"), default=False)
    use_emission: BoolProperty(name=_t("EmissivMap"), default=False)
    map_group: EnumProperty(
        name=_t("Texture-Gruppe"),
        items=(
            ("BASIC", _t("Basis"), _t("Diffuse Color, Alpha, Normal und grundlegende Material-Maps")),
            ("SURFACE", _t("Oberfläche"), _t("Weitere Principled-Kanäle, Transmission und Emissionsstärke")),
            ("LAYERS", _t("Schichten"), _t("Subsurface, Coat, Sheen und Thin Film")),
            ("GEOMETRY", _t("Geometrie"), _t("AO, UV, Position, Tiefe und Geometrie-Normalen")),
        ),
        default="BASIC",
    )
    ao_distance: FloatProperty(
        name=_t("AO-Distanz"), description=_t("Suchradius für Selbstverschattung am aufgenommenen Mesh"),
        default=1.0, min=0.001, subtype="DISTANCE", unit="LENGTH",
    )


for _key, _label, _property in MAPS[len(BASIC_MAPS):]:
    LODGFX_PG_Settings.__annotations__[_property] = BoolProperty(
        name=_t(_label),
        description=f"{_t(_label)}: " + (
            "Linear Float-EXR output without limiting values to 0–1"
            if _ui_is_english() and _key in FLOAT_MAPS else
            "Lineare Float-EXR-Ausgabe ohne Begrenzung auf 0 bis 1"
            if _key in FLOAT_MAPS else
            "sRGB color texture as PNG" if _ui_is_english() and _key in COLOR_MAPS else
            "sRGB-Farbtextur als PNG" if _key in COLOR_MAPS else
            "Normals/tangents: world coordinates from -1 to 1 mapped to RGB 0 to 1"
            if _ui_is_english() and _key in NORMAL_MAPS else
            "Normalen/Tangenten: Weltkoordinaten von -1 bis 1 auf RGB 0 bis 1 abgebildet"
            if _key in NORMAL_MAPS else "Linear data map as PNG"
            if _ui_is_english() else "Lineare Daten-Map als PNG"
        ),
        default=False,
    )


class LODGFX_OT_open_readme(bpy.types.Operator):
    bl_idname = "lodgfx.open_readme"
    bl_label = "README"
    bl_description = "Open the LODgfxRecorder documentation"
    bl_options = {"REGISTER"}

    def execute(self, context):
        readme_name = "README_EN.md" if _ui_is_english() else "README.md"
        readme_path = Path(__file__).resolve().parent / readme_name
        if not readme_path.is_file():
            readme_path = Path(__file__).resolve().parent / "README.md"
        if not readme_path.is_file():
            self.report({"ERROR"}, "README not found." if _ui_is_english() else "README nicht gefunden.")
            return {"CANCELLED"}
        try:
            if os.name == "nt":
                subprocess.Popen(["notepad.exe", str(readme_path)])
            elif hasattr(os, "startfile"):
                os.startfile(str(readme_path))
            else:
                subprocess.Popen(["xdg-open", str(readme_path)])
        except (OSError, subprocess.SubprocessError) as error:
            self.report({"ERROR"}, str(error))
            return {"CANCELLED"}
        return {"FINISHED"}


_EXTENSION_ID = "lodgfx_recorder"
_ADDON_MODULE = _EXTENSION_ID


class LODGFX_OT_uninstall(bpy.types.Operator):
    bl_idname = "lodgfx.uninstall"
    bl_label = _t("Deinstallieren")
    bl_description = _t("LODgfxRecorder wird vollständig aus Blender entfernt.")
    bl_options = {"REGISTER"}

    def invoke(self, context, event):
        return context.window_manager.invoke_confirm(
            self,
            event,
            title=_t("Deinstallieren"),
            confirm_text=_t("Deinstallieren"),
            message=_t("LODgfxRecorder wird vollständig aus Blender entfernt."),
        )

    def execute(self, context):
        try:
            if hasattr(bpy.ops, "extensions") and hasattr(bpy.ops.extensions, "package_uninstall"):
                result = bpy.ops.extensions.package_uninstall(
                    repo_directory=str(Path(__file__).resolve().parents[2]),
                    pkg_id=_EXTENSION_ID,
                )
                if "FINISHED" in result:
                    self.report({"INFO"}, "LODgfxRecorder deinstalled." if _ui_is_english() else "LODgfxRecorder wurde deinstalliert.")
                    return {"FINISHED"}
        except (RuntimeError, AttributeError):
            pass

        try:
            bpy.ops.preferences.addon_disable(module=_ADDON_MODULE)
            result = bpy.ops.preferences.addon_remove(module=_ADDON_MODULE)
            if "FINISHED" in result:
                self.report({"INFO"}, "LODgfxRecorder deinstalled." if _ui_is_english() else "LODgfxRecorder wurde deinstalliert.")
                return {"FINISHED"}
        except (RuntimeError, AttributeError) as error:
            self.report({"ERROR"}, str(error))
            return {"CANCELLED"}

        self.report({"ERROR"}, "LODgfxRecorder could not be removed." if _ui_is_english() else "LODgfxRecorder konnte nicht entfernt werden.")
        return {"CANCELLED"}


class LODGFX_AddonPreferences(bpy.types.AddonPreferences):
    bl_idname = _ADDON_MODULE

    def draw(self, context):
        layout = self.layout
        box = layout.box()
        box.label(text="LODgfxRecorder", icon="PLUGIN")
        box.label(text="Author: Sebastian Beindorf (3xi)")
        box.label(text=f"Version: {'.'.join(str(part) for part in bl_info['version'])}")
        box.separator()
        box.operator(
            LODGFX_OT_uninstall.bl_idname,
            text=_t("Deinstallieren"),
            icon="TRASH",
        )


class LODGFX_OT_select_maps(bpy.types.Operator):
    bl_idname = "lodgfx.select_maps"
    bl_label = _t("Texture-Auswahl")
    bl_description = _t("Ändert die Auswahl über alle Texture-Gruppen hinweg")
    bl_options = {"REGISTER", "UNDO"}
    action: EnumProperty(items=(("ALL", "Alle", ""), ("NONE", "Keine", "")), default="ALL")

    @classmethod
    def poll(cls, context):
        return bool(context.scene and _target_object(context))

    def execute(self, context):
        settings = context.scene.lodgfx_settings
        obj = _target_object(context)
        _sync_maps(settings, obj)
        available = _supported_maps(obj)
        for key, _, prop in MAPS:
            setattr(settings, prop, self.action == "ALL" and key in available)
        self.report({"INFO"}, "Alle verfügbaren Maps ausgewählt." if self.action == "ALL" else "Texture-Auswahl geleert.")
        return {"FINISHED"}


class LODGFX_OT_preview(bpy.types.Operator):
    bl_idname = "lodgfx.preview"
    bl_label = _t("Vorschaukamera erstellen")
    bl_description = _t("Erstellt oder aktualisiert eine dauerhafte Kamera für die erste Aufnahme; das Mesh bleibt unverändert")
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return bool(context.scene and _target_object(context))

    def execute(self, context):
        settings = context.scene.lodgfx_settings
        obj = _target_object(context)
        camera = settings.preview_camera
        if not camera or camera.type != "CAMERA" or camera.name not in context.scene.objects:
            camera_data = bpy.data.cameras.new("LODgfxRecorderPreview")
            camera = bpy.data.objects.new("LODgfxRecorderPreview", camera_data)
            context.scene.collection.objects.link(camera)
            settings.preview_camera = camera
        settings.preview_target = obj
        _configure_view(camera, obj, settings, preview=True)
        _preview_states[camera.as_pointer()] = _preview_signature(obj, settings)
        _sync_maps(settings, obj)
        self.report({"INFO"}, "Vorschaukamera erstellt/aktualisiert. Kameraeinstellungen werden live übernommen.")
        return {"FINISHED"}


class LODGFX_OT_preview_view(bpy.types.Operator):
    bl_idname = "lodgfx.preview_view"
    bl_label = _t("Vorschau ansehen")
    bl_description = _t("Zeigt die Vorschaukamera im aktuellen Viewport und setzt die Szenenauflösung auf ein Einzelbild")
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        if not context.scene or not context.area or context.area.type != "VIEW_3D":
            return False
        camera = context.scene.lodgfx_settings.preview_camera
        return bool(camera and camera.type == "CAMERA" and camera.name in context.scene.objects)

    def execute(self, context):
        settings = context.scene.lodgfx_settings
        _sync_recorder()
        space = context.space_data
        space.use_local_camera = True
        space.camera = settings.preview_camera
        space.region_3d.view_perspective = "CAMERA"
        context.scene.render.resolution_x = settings.frame_width
        context.scene.render.resolution_y = settings.frame_height
        context.scene.render.resolution_percentage = 100
        context.scene.render.pixel_aspect_x = 1.0
        context.scene.render.pixel_aspect_y = 1.0
        return {"FINISHED"}


class LODGFX_OT_capture(bpy.types.Operator):
    bl_idname = "lodgfx.capture"
    bl_label = _t("Billboard-Maps erstellen")
    bl_description = _t("Nimmt radiale Ansichten auf und exportiert die gewählten Material-Maps als PNG-Streifen")
    bl_options = {"REGISTER"}

    @classmethod
    def poll(cls, context):
        return bool(context.scene and _target_object(context))

    def execute(self, context):
        obj = _target_object(context)
        settings = context.scene.lodgfx_settings
        selected_maps = [key for key, _, prop in MAPS if getattr(settings, prop)]
        if not selected_maps:
            self.report({"ERROR"}, "Bitte mindestens eine Map auswählen.")
            return {"CANCELLED"}
        if not obj.material_slots or not any(slot.material for slot in obj.material_slots):
            self.report({"ERROR"}, "Das ausgewählte Mesh benötigt mindestens ein Material.")
            return {"CANCELLED"}
        available_maps = _supported_maps(obj)
        unsupported = [MAP_BY_KEY[key][0] for key in selected_maps if key not in available_maps]
        if unsupported:
            self.report({"ERROR"}, "Nicht im Material gefunden: " + ", ".join(unsupported))
            return {"CANCELLED"}
        try:
            _output_dimensions(settings)
            directory = bpy.path.abspath(settings.output_directory) if settings.output_directory else _suggest_output_directory(obj)
            Path(directory).mkdir(parents=True, exist_ok=True)
            output_files = _render_capture(context, obj, settings, selected_maps, directory)
        except (RuntimeError, ValueError, OSError) as error:
            self.report({"ERROR"}, str(error))
            return {"CANCELLED"}
        self.report({"INFO"}, f"{len(output_files)} Texture-Datei(en) gespeichert in {directory}")
        return {"FINISHED"}


class LODGFX_PT_recorder(bpy.types.Panel):
    bl_label = "LODgfxRecorder"
    bl_idname = "LODGFX_PT_recorder"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "3dArtTools"

    def draw(self, context):
        layout = self.layout
        settings = context.scene.lodgfx_settings
        obj = _target_object(context)
        layout.operator(LODGFX_OT_open_readme.bl_idname, text=_t("README öffnen"), icon="HELP")
        layout.prop(settings, "mode", expand=True)
        available = _supported_maps(obj)
        selected = [key for key, _, prop in MAPS if getattr(settings, prop)]
        error = None
        try:
            width, height = _output_dimensions(settings)
        except ValueError as exception:
            error = str(exception)
        row = layout.row()
        row.scale_y = 1.5
        has_material = bool(obj and any(slot.material for slot in obj.material_slots))
        row.enabled = bool(has_material and selected and set(selected).issubset(available) and not error)
        row.operator(LODGFX_OT_capture.bl_idname, text=_t("Aufnahme starten"), icon="RENDER_STILL")
        if error:
            layout.label(text=error, icon="ERROR")
            if settings.pad_to_slots and settings.strip_slots < settings.view_count:
                layout.label(text=(
                    f"At least {settings.view_count} columns required."
                    if _ui_is_english() else
                    f"Mindestens {settings.view_count} Spalten einstellen."
                ))
        else:
            formats = "PNG"
            if set(selected) & FLOAT_MAPS:
                formats = "PNG + EXR" if set(selected) - FLOAT_MAPS else "EXR"
            layout.label(text=f"{_t('Ausgabe')}: {width} × {height} {_t('px')}, {formats}")
        layout.label(text=f"{len(selected)} {_t('Maps ausgewählt (alle Gruppen)')}")
        if not obj or obj.type != "MESH":
            layout.label(text=_t("Ein Mesh-Objekt auswählen."), icon="INFO")
            return
        if not selected:
            layout.label(text=_t("Mindestens eine Material-Map auswählen."), icon="INFO")
        if not has_material:
            layout.label(text=_t("Dem Mesh ein Material zuweisen."), icon="ERROR")
        for key in selected:
            if key not in available:
                layout.label(text=f"{_t('Nicht verfügbar')}: {_t(MAP_BY_KEY[key][0])}", icon="ERROR")

        preview_label = (
            _t("Vorschaukamera aktualisieren") if settings.preview_camera
            else _t("Vorschaukamera erstellen")
        )
        layout.operator(LODGFX_OT_preview.bl_idname, text=preview_label, icon="CAMERA_DATA")
        if settings.preview_camera:
            layout.operator(LODGFX_OT_preview_view.bl_idname, icon="VIEW_CAMERA")
        layout.prop(settings, "capture_method", text=_t("Methode"))
        layout.prop(settings, "view_count")
        layout.prop(settings, "angle_step")
        layout.prop(settings, "camera_distance", text=_t("Distanz (0 = auto)") if "Distanz (0 = auto)" in _UI_TRANSLATIONS else "Distance (0 = auto)")
        layout.prop(settings, "camera_elevation", text=_t("Elevation"))
        layout.prop(settings, "projection")
        if settings.projection == "ORTHO":
            layout.prop(settings, "camera_ortho_scale")
        else:
            layout.prop(settings, "camera_lens")
        layout.label(text=_t("Bildposition"))
        layout.prop(settings, "camera_horizontal_position")
        layout.prop(settings, "camera_vertical_position")
        layout.prop(settings, "transparent_background")
        layout.label(text=_t("Ausgabeordner"))
        layout.prop(settings, "output_directory", text="")
        if not settings.output_directory:
            layout.label(text=f"{_t('Vorgabe')}: {_suggest_output_directory(obj)}", icon="FILE_FOLDER")

        box = layout.box()
        box.label(text=_t("Material-Maps"), icon="MATERIAL")
        box.prop(settings, "map_group", text=_t("Gruppe"))
        row = box.row()
        row.operator(LODGFX_OT_select_maps.bl_idname, text=_t("Alle")).action = "ALL"
        row.operator(LODGFX_OT_select_maps.bl_idname, text=_t("Keine")).action = "NONE"
        for key, label, property_name in MAPS:
            if MAP_GROUPS[key] != settings.map_group:
                continue
            row = box.row()
            row.enabled = key in available
            row.prop(settings, property_name, text=_t(label) + (" (EXR)" if key in FLOAT_MAPS else ""))
        if settings.map_group == "GEOMETRY":
            box.prop(settings, "ao_distance")
            box.label(text=_t("UV erfordert eine UV-Map am Mesh."))
        if not obj.material_slots or not any(slot.material for slot in obj.material_slots):
            box.label(text=_t("Principled-Material erforderlich."), icon="ERROR")

        if settings.mode == "EXPERT":
            expert = layout.box()
            expert.label(text=_t("Experten-Einstellungen"), icon="PREFERENCES")
            expert.prop(settings, "start_angle")
            expert.prop(settings, "frame_width")
            expert.prop(settings, "frame_height")
            expert.prop(settings, "pad_to_slots")
            if settings.pad_to_slots:
                expert.prop(settings, "strip_slots")
            expert.prop(settings, "samples")
            expert.prop(settings, "file_prefix", text=_t("Präfix"))
            expert.prop(settings, "background_color")
            expert.prop(settings, "overwrite_existing")

CLASSES = (
    LODGFX_PG_Settings,
    LODGFX_AddonPreferences,
    LODGFX_OT_open_readme,
    LODGFX_OT_uninstall,
    LODGFX_OT_select_maps,
    LODGFX_OT_preview,
    LODGFX_OT_preview_view,
    LODGFX_OT_capture,
    LODGFX_PT_recorder,
)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.Scene.lodgfx_settings = PointerProperty(type=LODGFX_PG_Settings)
    bpy.app.timers.register(_sync_recorder, first_interval=0.25, persistent=True)


def unregister():
    if bpy.app.timers.is_registered(_sync_recorder):
        bpy.app.timers.unregister(_sync_recorder)
    _preview_states.clear()
    if hasattr(bpy.types.Scene, "lodgfx_settings"):
        del bpy.types.Scene.lodgfx_settings
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
