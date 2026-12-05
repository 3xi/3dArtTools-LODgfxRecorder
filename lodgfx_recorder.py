bl_info = {
    "name": "LODgfx Recorder",
    "author": "3dArtTools",
    "version": (1, 0, 0),
    "blender": (3, 6, 0),
    "location": "View3D > Sidebar > LODgfx",
    "description": "Render radial billboard views into a horizontal PNG strip",
    "category": "Render",
}

import math
import os
import tempfile
from array import array

import bpy
from bpy.props import IntProperty, PointerProperty, StringProperty
from mathutils import Vector


class LODGFX_Settings(bpy.types.PropertyGroup):
    output_path: StringProperty(
        name="Output PNG", subtype="FILE_PATH", default="//lod_strip.png"
    )
    views: IntProperty(name="Views", default=8, min=1, max=64)
    resolution: IntProperty(
        name="View Size", description="Width and height of each view in pixels",
        default=256, min=16, max=4096,
    )
    samples: IntProperty(name="Samples", default=16, min=1, max=1024)


def render_strip(context, settings):
    objects = [obj for obj in context.selected_objects if obj.type == "MESH"]
    if not objects:
        raise ValueError("Select at least one mesh")
    if any(obj.hide_render for obj in objects):
        raise ValueError("Selected meshes must be enabled for rendering")
    size = settings.resolution
    if size * size * settings.views > 16_777_216:
        raise ValueError("Strip is too large; reduce the view size or count")
    path = bpy.path.abspath(settings.output_path)
    if not path or not path.lower().endswith(".png"):
        raise ValueError("Choose an output path ending in .png")
    if not os.path.isdir(os.path.dirname(path)):
        raise ValueError("The output directory does not exist")

    depsgraph = context.evaluated_depsgraph_get()
    corners = [
        evaluated.matrix_world @ Vector(corner)
        for obj in objects
        for evaluated in [obj.evaluated_get(depsgraph)]
        for corner in evaluated.bound_box
    ]
    minimum = Vector(tuple(min(c[i] for c in corners) for i in range(3)))
    maximum = Vector(tuple(max(c[i] for c in corners) for i in range(3)))
    extent = maximum - minimum
    scale = max(math.hypot(extent.x, extent.y), extent.z) * 1.1
    if scale < 1e-6:
        raise ValueError("Selected meshes have no usable bounds")
    center = (minimum + maximum) / 2
    distance = scale * 2

    scene = None
    camera_data = None
    camera = None
    atlas = None
    try:
        scene = bpy.data.scenes.new("LODgfx temporary scene")
        for obj in objects:
            scene.collection.objects.link(obj)
        for obj in context.scene.objects:
            if obj.type == "LIGHT" and not obj.hide_render:
                scene.collection.objects.link(obj)
        scene.world = context.scene.world
        scene.frame_set(context.scene.frame_current, subframe=context.scene.frame_subframe)
        scene.render.engine = "CYCLES"
        scene.cycles.samples = settings.samples
        scene.cycles.use_denoising = False
        scene.render.film_transparent = True
        scene.render.resolution_x = size
        scene.render.resolution_y = size
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_mode = "RGBA"
        scene.render.image_settings.color_depth = "8"

        camera_data = bpy.data.cameras.new("LODgfx temporary camera")
        camera_data.type = "ORTHO"
        camera_data.ortho_scale = scale
        camera_data.clip_start = max(distance / 1000, 0.00001)
        camera_data.clip_end = distance + scale * 2
        camera = bpy.data.objects.new("LODgfx temporary camera", camera_data)
        scene.collection.objects.link(camera)
        scene.camera = camera

        row_size = size * 4
        pixels = array("f", [0.0]) * (row_size * size * settings.views)
        with tempfile.TemporaryDirectory(prefix="lodgfx_") as temporary:
            for index in range(settings.views):
                angle = 2 * math.pi * index / settings.views
                camera.location = center + Vector((
                    math.sin(angle) * distance, -math.cos(angle) * distance, 0
                ))
                camera.rotation_euler = (center - camera.location).to_track_quat(
                    "-Z", "Y"
                ).to_euler()
                scene.render.filepath = os.path.join(temporary, "view.png")
                bpy.ops.render.render(scene=scene.name, write_still=True)
                image = bpy.data.images.load(scene.render.filepath, check_existing=False)
                try:
                    view = array("f", [0.0]) * (row_size * size)
                    image.pixels.foreach_get(view)
                    for row in range(size):
                        source = row * row_size
                        target = (row * settings.views + index) * row_size
                        pixels[target:target + row_size] = view[source:source + row_size]
                finally:
                    bpy.data.images.remove(image)

        atlas = bpy.data.images.new(
            "LODgfx strip", width=size * settings.views, height=size, alpha=True
        )
        atlas.pixels.foreach_set(pixels)
        atlas.filepath_raw = path
        atlas.file_format = "PNG"
        atlas.save()
    finally:
        if atlas is not None:
            bpy.data.images.remove(atlas)
        if scene is not None:
            bpy.data.scenes.remove(scene)
        if camera is not None:
            bpy.data.objects.remove(camera)
        if camera_data is not None:
            bpy.data.cameras.remove(camera_data)


class LODGFX_OT_render(bpy.types.Operator):
    bl_idname = "lodgfx.render_strip"
    bl_label = "Render LOD Strip"
    bl_description = "Render the selected meshes from evenly spaced horizontal angles"

    def execute(self, context):
        try:
            render_strip(context, context.scene.lodgfx_settings)
        except (ValueError, RuntimeError, OSError) as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        self.report({"INFO"}, "LOD strip saved")
        return {"FINISHED"}


class LODGFX_PT_panel(bpy.types.Panel):
    bl_label = "LODgfx Recorder"
    bl_idname = "LODGFX_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "LODgfx"

    def draw(self, context):
        layout = self.layout
        settings = context.scene.lodgfx_settings
        layout.prop(settings, "output_path")
        layout.prop(settings, "views")
        layout.prop(settings, "resolution")
        layout.prop(settings, "samples")
        layout.operator("lodgfx.render_strip")


classes = (LODGFX_Settings, LODGFX_OT_render, LODGFX_PT_panel)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.lodgfx_settings = PointerProperty(type=LODGFX_Settings)


def unregister():
    del bpy.types.Scene.lodgfx_settings
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
