# Adds a starfield to the MegaCity night sky: a bright unlit-emissive material on a few
# hundred tiny spheres scattered across the upper sky dome. Bloom turns them into stars.
# Re-runnable: removes previously-added stars (tagged "MegaCityStar") first.
#
# Run from the editor Output Log:  py "C:/Claude1/ActionRPG_UE5/Scripts/add_stars.py"

import unreal
import random
import math

MAP_PATH = "/Game/Maps/MegaCity"
STAR_TAG = "MegaCityStar"
COUNT = 280
DOME_RADIUS = 80000.0
CENTER = unreal.Vector(8000.0, 0.0, 0.0)

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
at = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary


def star_material():
    full = "/Game/SciFi/M_StarEmissive"
    if eal.does_asset_exist(full):
        return unreal.load_asset(full)
    mat = at.create_asset("M_StarEmissive", "/Game/SciFi", unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    emis = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -400, 0)
    emis.set_editor_property("constant", unreal.LinearColor(16.0, 16.0, 20.0, 1.0))  # bright, slightly blue
    mel.connect_material_property(emis, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(mat)
    eal.save_asset(full)
    return mat


def run():
    if not eal.does_asset_exist(MAP_PATH):
        unreal.log_error("Stars: %s doesn't exist — build the city first." % MAP_PATH)
        return
    les.load_level(MAP_PATH)

    # remove old stars
    removed = 0
    for a in actors.get_all_level_actors():
        tags = a.get_editor_property("tags") or []
        if any(str(t) == STAR_TAG for t in tags):
            actors.destroy_actor(a)
            removed += 1
    unreal.log("Stars: removed %d old stars" % removed)

    mat = star_material()
    sphere = unreal.load_asset("/Engine/BasicShapes/Sphere.Sphere")

    placed = 0
    for i in range(COUNT):
        az = math.radians(random.uniform(0.0, 360.0))
        el = math.radians(random.uniform(18.0, 86.0))   # keep them high, above the horizon fog
        x = CENTER.x + DOME_RADIUS * math.cos(el) * math.cos(az)
        y = CENTER.y + DOME_RADIUS * math.cos(el) * math.sin(az)
        z = CENTER.z + DOME_RADIUS * math.sin(el)
        a = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, y, z), unreal.Rotator())
        comp = a.get_editor_property("static_mesh_component")
        comp.set_static_mesh(sphere)
        comp.set_material(0, mat)
        comp.set_mobility(unreal.ComponentMobility.MOVABLE)   # no lightmap needed
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        s = random.uniform(1.0, 3.2)                          # vary apparent star size/brightness
        a.set_actor_scale3d(unreal.Vector(s, s, s))
        a.set_editor_property("tags", [unreal.Name(STAR_TAG)])
        placed += 1

    les.save_current_level()
    unreal.log("Stars: placed %d stars. DONE." % placed)


try:
    run()
except Exception as e:
    unreal.log_error("Stars FAILED: %s" % e)
