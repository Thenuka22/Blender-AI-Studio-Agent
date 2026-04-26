from __future__ import annotations

import os

import bpy

from .models import CameraSpec, LightSpec, MaterialSpec, SceneObjectSpec, ScenePlan


class BlenderSceneCleaner:
    def clear(self) -> None:
        bpy.ops.object.select_all(action="SELECT")
        bpy.ops.object.delete()


class MaterialBuilder:
    def create(self, spec: MaterialSpec) -> bpy.types.Material:
        material = bpy.data.materials.new(spec.name)
        color = self._polished_color(spec)
        material.diffuse_color = color
        material.use_nodes = True
        if spec.color[3] < 1.0:
            material.blend_method = "BLEND"

        shader = material.node_tree.nodes.get("Principled BSDF")
        if shader:
            self._set_shader_input(shader, "Base Color", color)
            self._set_shader_input(shader, "Roughness", max(spec.roughness, 0.38))
            self._set_shader_input(shader, "Metallic", spec.metallic)

        return material

    def _set_shader_input(self, shader: bpy.types.Node, name: str, value: object) -> None:
        if name in shader.inputs:
            shader.inputs[name].default_value = value

    def _polished_color(self, spec: MaterialSpec) -> tuple[float, float, float, float]:
        r, g, b, a = spec.color
        if max(r, g, b) - min(r, g, b) < 0.04:
            return (min(r * 1.06, 1.0), min(g * 1.04, 1.0), min(b * 0.98, 1.0), a)

        return (
            min(r * 1.03, 1.0),
            min(g * 1.02, 1.0),
            min(b * 1.01, 1.0),
            a,
        )


class MeshObjectBuilder:
    def __init__(self, material_builder: MaterialBuilder) -> None:
        self._material_builder = material_builder

    def create(self, spec: SceneObjectSpec) -> bpy.types.Object:
        creator = self._creators().get(spec.kind.lower())
        if creator is None:
            creator = self._create_cube

        obj = creator(spec)
        obj.name = spec.name
        obj.rotation_euler = spec.rotation_euler
        obj.scale = spec.scale

        material = self._material_builder.create(spec.material)
        if hasattr(obj.data, "materials"):
            obj.data.materials.append(material)
        return obj

    def _creators(self):
        return {
            "cube": self._create_cube,
            "plane": self._create_plane,
            "sphere": self._create_sphere,
            "cylinder": self._create_cylinder,
            "cone": self._create_cone,
            "asset": self._create_asset,
        }

    def _create_cube(self, spec: SceneObjectSpec) -> bpy.types.Object:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=spec.location)
        return bpy.context.object

    def _create_plane(self, spec: SceneObjectSpec) -> bpy.types.Object:
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=spec.location)
        return bpy.context.object

    def _create_sphere(self, spec: SceneObjectSpec) -> bpy.types.Object:
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=32,
            ring_count=16,
            location=spec.location,
        )
        return bpy.context.object

    def _create_cylinder(self, spec: SceneObjectSpec) -> bpy.types.Object:
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=32,
            radius=1.0,
            depth=1.0,
            location=spec.location,
        )
        return bpy.context.object

    def _create_cone(self, spec: SceneObjectSpec) -> bpy.types.Object:
        bpy.ops.mesh.primitive_cone_add(
            vertices=32,
            radius1=1.0,
            depth=1.0,
            location=spec.location,
        )
        return bpy.context.object

    def _create_asset(self, spec: SceneObjectSpec) -> bpy.types.Object:
        if not spec.asset_path.strip():
            raise ValueError(f"Asset object '{spec.name}' has no asset_path.")

        filepath = bpy.path.abspath(spec.asset_path)
        if not os.path.exists(filepath):
            raise ValueError(f"Asset path does not exist: {filepath}")

        before = set(bpy.context.scene.objects)
        suffix = os.path.splitext(filepath)[1].lower()
        if suffix in {".glb", ".gltf"}:
            bpy.ops.import_scene.gltf(filepath=filepath)
        elif suffix == ".fbx":
            bpy.ops.import_scene.fbx(filepath=filepath)
        elif suffix == ".blend":
            with bpy.data.libraries.load(filepath, link=False) as (source, target):
                target.objects = source.objects[:1]
            for obj in target.objects:
                if obj:
                    bpy.context.collection.objects.link(obj)
        else:
            raise ValueError(f"Unsupported asset format: {suffix}")

        imported = [obj for obj in bpy.context.scene.objects if obj not in before]
        if not imported:
            raise ValueError(f"No objects were imported from: {filepath}")

        root = imported[0]
        root.location = spec.location
        root.rotation_euler = spec.rotation_euler
        root.scale = spec.scale
        return root


class ObjectPolisher:
    def polish(self, obj: bpy.types.Object, spec: SceneObjectSpec) -> None:
        kind = spec.kind.lower()
        if kind == "cube":
            self._add_bevel(obj, min(max(min(spec.scale) * 0.08, 0.015), 0.08))
            self._add_weighted_normals(obj)
        elif kind in {"sphere", "cylinder", "cone"}:
            self._shade_smooth(obj)
            self._add_weighted_normals(obj)

    def _add_bevel(self, obj: bpy.types.Object, width: float) -> None:
        if not hasattr(obj, "modifiers"):
            return

        modifier = obj.modifiers.new("Soft Bevel", "BEVEL")
        modifier.width = width
        modifier.segments = 3
        modifier.affect = "EDGES"

    def _add_weighted_normals(self, obj: bpy.types.Object) -> None:
        if not hasattr(obj, "modifiers"):
            return

        obj.modifiers.new("Weighted Normals", "WEIGHTED_NORMAL")

    def _shade_smooth(self, obj: bpy.types.Object) -> None:
        mesh = getattr(obj, "data", None)
        polygons = getattr(mesh, "polygons", None)
        if polygons is None:
            return

        for polygon in polygons:
            polygon.use_smooth = True


class LightingBuilder:
    def create(self, spec: LightSpec) -> bpy.types.Object:
        light_type = spec.type.upper()
        bpy.ops.object.light_add(type=light_type, location=spec.location)

        light = bpy.context.object
        light.name = spec.name
        light.data.energy = max(spec.energy, 500.0 if light_type == "AREA" else 85.0)
        light.data.color = (1.0, 0.88, 0.72)

        if hasattr(light.data, "size"):
            light.data.size = max(spec.size, 3.0 if light_type == "AREA" else 1.0)

        if light_type == "SUN" and hasattr(light.data, "angle"):
            light.data.angle = spec.size

        return light


class CameraBuilder:
    def create(self, spec: CameraSpec) -> bpy.types.Object:
        bpy.ops.object.camera_add(location=spec.location, rotation=spec.rotation_euler)

        camera = bpy.context.object
        camera.name = spec.name
        camera.data.lens = spec.lens
        bpy.context.scene.camera = camera
        return camera


class RenderConfigurator:
    def apply_preview_settings(self, plan: ScenePlan) -> None:
        scene = bpy.context.scene
        scene.render.resolution_x = plan.render_resolution[0]
        scene.render.resolution_y = plan.render_resolution[1]

        # Prefer fast preview-friendly defaults while tolerating Blender API changes.
        self._set_fast_render_engine(scene)
        if hasattr(scene, "eevee"):
            self._set_if_available(scene.eevee, "use_gtao", True)
            self._set_if_available(scene.eevee, "gtao_distance", 3)
            self._set_if_available(scene.eevee, "gtao_factor", 1.5)

        if scene.world:
            scene.world.color = (0.045, 0.048, 0.052)

    def _set_fast_render_engine(self, scene: bpy.types.Scene) -> None:
        engines = scene.render.bl_rna.properties["engine"].enum_items
        engine_ids = {item.identifier for item in engines}

        if "BLENDER_EEVEE_NEXT" in engine_ids:
            scene.render.engine = "BLENDER_EEVEE_NEXT"
        elif "BLENDER_EEVEE" in engine_ids:
            scene.render.engine = "BLENDER_EEVEE"

    def _set_if_available(self, target: object, property_name: str, value: object) -> None:
        if hasattr(target, property_name):
            setattr(target, property_name, value)


class SceneExecutor:
    def __init__(self, clear_scene: bool = True) -> None:
        self._clear_scene = clear_scene
        self._cleaner = BlenderSceneCleaner()
        self._material_builder = MaterialBuilder()
        self._object_builder = MeshObjectBuilder(self._material_builder)
        self._object_polisher = ObjectPolisher()
        self._lighting_builder = LightingBuilder()
        self._camera_builder = CameraBuilder()
        self._render_configurator = RenderConfigurator()

    def execute(self, plan: ScenePlan) -> None:
        if self._clear_scene:
            self._cleaner.clear()

        for obj in plan.objects:
            created = self._object_builder.create(obj)
            self._object_polisher.polish(created, obj)

        for light in plan.lights:
            self._lighting_builder.create(light)

        self._camera_builder.create(plan.camera)
        self._render_configurator.apply_preview_settings(plan)
