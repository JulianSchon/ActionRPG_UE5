# Sci-fi retheme (selective): restores ALL meshes to their originals, then applies the
# metallic material ONLY to natural props (trees, plants, leaf piles, rocks). Architecture,
# floors and terrain stay normal. Runs headlessly (no Material Editor window).
#
# Run from the Unreal editor Output Log command line:
#     py "C:/Claude1/ActionRPG_UE5/Scripts/scifi_retheme.py"
#
# Modes:
#   "selective" -> restore everything, then metal only on meshes matching INCLUDE_KEYWORDS
#   "revert"    -> just restore everything to original (full undo, no metal)
MODE = "selective"

# Mesh asset path/name fragments that should become metal (lower-case match).
# Vegetation only — trees/plants/leaves become alien metal flora; rocks, stone,
# walls and bricks deliberately stay natural so the cave still reads as a cave.
INCLUDE_KEYWORDS = [
    "tree", "plant", "leaf", "foliage", "bush", "stump",
    "branch", "vine", "ivy", "fern", "grass", "mushroom",
]

import unreal

MAT_PATH = "/Game/SciFi"
MAT_NAME = "M_SciFiMetal"
MAT_FULL = MAT_PATH + "/" + MAT_NAME

asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary


def make_metal_material():
    if eal.does_asset_exist(MAT_FULL):
        return unreal.load_asset(MAT_FULL)
    mat = asset_tools.create_asset(MAT_NAME, MAT_PATH, unreal.Material, unreal.MaterialFactoryNew())
    base = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -500, 0)
    base.set_editor_property("constant", unreal.LinearColor(0.50, 0.60, 0.72, 1.0))
    mel.connect_material_property(base, "", unreal.MaterialProperty.MP_BASE_COLOR)
    metal = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -500, 200)
    metal.set_editor_property("r", 1.0)
    mel.connect_material_property(metal, "", unreal.MaterialProperty.MP_METALLIC)
    rough = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -500, 320)
    rough.set_editor_property("r", 0.30)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    emis = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -500, 440)
    emis.set_editor_property("constant", unreal.LinearColor(0.00, 0.12, 0.20, 1.0))
    mel.connect_material_property(emis, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(mat)
    eal.save_asset(MAT_FULL)
    unreal.log("SciFi retheme: created %s" % MAT_FULL)
    return mat


def mesh_matches(mesh):
    p = mesh.get_path_name().lower()
    return any(k in p for k in INCLUDE_KEYWORDS)


def run():
    metal = make_metal_material() if MODE == "selective" else None
    actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors = actor_sub.get_all_level_actors()

    restored = 0
    applied = 0
    seen_names = set()
    matched_names = set()

    for actor in actors:
        for comp in actor.get_components_by_class(unreal.StaticMeshComponent):
            mesh = comp.get_editor_property("static_mesh")
            if not mesh:
                continue
            seen_names.add(mesh.get_name())
            num = comp.get_num_materials()

            # 1) Restore this component to the mesh's original default materials
            for i in range(num):
                comp.set_material(i, mesh.get_material(i))
            restored += 1

            # 2) In selective mode, re-apply metal only to matching meshes
            if MODE == "selective" and mesh_matches(mesh):
                for i in range(num):
                    comp.set_material(i, metal)
                applied += 1
                matched_names.add(mesh.get_name())

    unreal.log("SciFi retheme [%s]: restored %d components, metalized %d." % (MODE, restored, applied))
    unreal.log("SciFi retheme: metalized meshes -> %s" % (sorted(matched_names) if matched_names else "none"))
    unreal.log("SciFi retheme: ALL mesh names seen -> %s" % sorted(seen_names))
    unreal.log("SciFi retheme: DONE. Save the level (Ctrl+S) to keep changes.")


try:
    run()
except Exception as e:
    unreal.log_error("SciFi retheme FAILED: %s" % e)
