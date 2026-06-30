# Builds / rebuilds a tidy neon-city street level: /Game/Maps/MegaCity
# Auto-detects the kit's import scale (it's modeled tiny) and scales every piece to a
# realistic size, then lays a tight street: flat asphalt, buildings both sides, Torii
# gate, lamps, Player Start, GameMode override, SciFiAtmosphere.
# Re-runnable: if the level exists it is cleared and rebuilt.
#
# Run from the editor Output Log:  py "C:/Claude1/ActionRPG_UE5/Scripts/build_megacity.py"

import unreal

KIT = "/Game/Fab/Neo_Asian_Megacity_Urban_environment_Modular_Kit"
GAMEMODE = "/Game/Blueprints/BP_GameMode"
MAP_PATH = "/Game/Maps/MegaCity"

# Tuning
TARGET_FIRST_BUILDING_HEIGHT = 2000.0   # ~20 m; scale is derived to hit this
HALF_STREET = 900.0                     # half-width of the street between building faces
BLD_GAP = 300.0                         # gap between buildings along the street
NIGHT = True                            # neon-night look (dim blue moonlight + colored street lights)

NEON_COLORS = [
    unreal.LinearColor(1.0, 0.12, 0.6, 1.0),   # magenta
    unreal.LinearColor(0.1, 0.85, 1.0, 1.0),   # cyan
    unreal.LinearColor(0.7, 0.25, 1.0, 1.0),   # violet
]

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
at = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary


def mesh(name):
    return unreal.load_asset("%s/%s/StaticMeshes/%s.%s" % (KIT, name, name, name))


def rot(yaw=0.0, pitch=0.0):
    r = unreal.Rotator(); r.yaw = yaw; r.pitch = pitch; return r


def ground_z(m):
    b = m.get_bounds(); return b.box_extent.z - b.origin.z


def place(m, x, y, yaw=0.0, scale=1.0):
    if not m:
        return None
    z = ground_z(m) * scale
    a = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x, y, z), rot(yaw))
    a.get_editor_property("static_mesh_component").set_static_mesh(m)
    if scale != 1.0:
        a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    return a


def make_asphalt():
    full = "/Game/SciFi/M_Asphalt"
    if eal.does_asset_exist(full):
        return unreal.load_asset(full)
    mat = at.create_asset("M_Asphalt", "/Game/SciFi", unreal.Material, unreal.MaterialFactoryNew())
    base = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, -500, 0)
    base.set_editor_property("constant", unreal.LinearColor(0.02, 0.02, 0.03, 1.0))
    mel.connect_material_property(base, "", unreal.MaterialProperty.MP_BASE_COLOR)
    r = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -500, 200); r.set_editor_property("r", 0.55)
    mel.connect_material_property(r, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mt = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, -500, 300); mt.set_editor_property("r", 0.1)
    mel.connect_material_property(mt, "", unreal.MaterialProperty.MP_METALLIC)
    mel.recompile_material(mat); eal.save_asset(full)
    return mat


def reset_level():
    if eal.does_asset_exist(MAP_PATH):
        les.load_level(MAP_PATH)
        for a in actors.get_all_level_actors():
            if not isinstance(a, unreal.WorldSettings):
                actors.destroy_actor(a)
        unreal.log("MegaCity: cleared existing level")
    else:
        les.new_level(MAP_PATH)
        unreal.log("MegaCity: new level created")


def build():
    reset_level()

    # lighting
    try:
        sun = actors.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 2000),
                                            rot(50.0, -12.0) if NIGHT else rot(45.0, -45.0))
        slc = sun.get_editor_property("directional_light_component")
        slc.set_editor_property("atmosphere_sun_light", True)
        if NIGHT:
            slc.set_intensity(0.5)
            slc.set_light_color(unreal.LinearColor(0.42, 0.55, 0.95, 1.0))   # cool moonlight
        else:
            slc.set_intensity(4.0)

        actors.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0), rot())

        skyl = actors.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 1500), rot())
        skcomp = skyl.get_editor_property("light_component")
        skcomp.set_editor_property("real_time_capture", True)
        if NIGHT:
            try:
                skcomp.set_intensity(0.6)
            except Exception:
                pass

        fog = actors.spawn_actor_from_class(unreal.ExponentialHeightFog, unreal.Vector(0, 0, 200), rot())
        if NIGHT:
            try:
                fc = fog.get_editor_property("component")
                fc.set_editor_property("fog_density", 0.04)
                fc.set_editor_property("volumetric_fog", True)
            except Exception as fe:
                unreal.log_warning("MegaCity: fog tweak skipped: %s" % fe)
    except Exception as e:
        unreal.log_error("MegaCity lighting failed (continuing): %s" % e)

    building_names = [
        "Building_Shop_Facade_Asian_A", "Building_Hotel_Luxury_A", "Building_Residential_Asian_A",
        "Building_Pagoda_A", "Building_Skyscraper_Base_A", "Building_Temple_Modern_Asian_A",
        "Building_Skyscraper_Mid_A", "Building_Parking_Structure_A",
    ]
    buildings = [b for b in (mesh(n) for n in building_names) if b]
    if not buildings:
        unreal.log_error("MegaCity: no building meshes loaded — check KIT path")
        return

    # ---- auto-detect scale from the first building ----
    sample_h = buildings[0].get_bounds().box_extent.z * 2.0
    SCALE = (TARGET_FIRST_BUILDING_HEIGHT / sample_h) if sample_h > 0.001 else 100.0
    unreal.log("MegaCity: first building raw height %.2f -> SCALE %.2f" % (sample_h, SCALE))

    per_side = 7
    seq = [buildings[i % len(buildings)] for i in range(per_side)]
    street_len = sum(b.get_bounds().box_extent.x * 2.0 * SCALE + BLD_GAP for b in seq)

    # flat dark-asphalt ground
    try:
        slab = unreal.load_asset("/Engine/BasicShapes/Cube.Cube")
        gp = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(street_len * 0.5, 0, -50.0), rot())
        gpc = gp.get_editor_property("static_mesh_component")
        gpc.set_static_mesh(slab)
        # Cube is 100uu; a Z-scale of 1.0 gives a 100uu-thick slab whose TOP sits at z=0
        gp.set_actor_scale3d(unreal.Vector(street_len / 100.0 + 40.0, (HALF_STREET * 2 + 8000) / 100.0, 1.0))
        gpc.set_material(0, make_asphalt())
        gpc.set_collision_profile_name("BlockAll")  # solid box collision -> player stands on it
    except Exception as e:
        unreal.log_error("MegaCity ground failed (continuing): %s" % e)

    # buildings tight down both sides, scaled, facing the street
    for side in (1, -1):
        x = 0.0
        for i in range(per_side):
            b = seq[i]
            bb = b.get_bounds()
            half_w = bb.box_extent.x * SCALE
            y = side * (HALF_STREET + bb.box_extent.y * SCALE)
            place(b, x + half_w, y, 180.0 if side > 0 else 0.0, SCALE)
            x += half_w * 2.0 + BLD_GAP

    # Torii entrance + street lamps (same scale). NOTE: layout positions are world units,
    # NOT multiplied by SCALE (only the mesh size scales).
    place(mesh("Landmark_Torii_Gate_A"), -400.0, 0.0, 0.0, SCALE)
    lamp = mesh("Lighting_Street_Lamp_Asian_A")
    step = max(street_len / 6.0, 1500.0)
    if lamp:
        x = step
        while x < street_len:
            place(lamp, x, HALF_STREET - 100.0, 0.0, SCALE)
            place(lamp, x, -(HALF_STREET - 100.0), 180.0, SCALE)
            x += step

    # neon street glow (night): colored point lights down both kerbs
    if NIGHT:
        x = step * 0.5
        ci = 0
        while x < street_len:
            for side in (1, -1):
                pl = actors.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, side * (HALF_STREET - 80.0), 400.0), rot())
                plc = pl.get_editor_property("point_light_component")
                plc.set_light_color(NEON_COLORS[ci % len(NEON_COLORS)])
                plc.set_intensity(2800.0)
                try:
                    plc.set_attenuation_radius(1600.0)
                except Exception:
                    pass
                ci += 1
            x += step * 0.5

    # Player Start in the MIDDLE of the street (clear of the giant Torii + buildings so the
    # GameMode rates it valid), grounded just above the floor slab.
    actors.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(street_len * 0.5, 0.0, 200.0), rot(0.0))

    # SciFiAtmosphere (with chromatic aberration / vignette toned down)
    try:
        atmo = unreal.load_class(None, "/Script/ActionRPG.SciFiAtmosphere")
        if atmo:
            a = actors.spawn_actor_from_class(atmo, unreal.Vector(street_len * 0.5, 0, 300), rot())
            try:
                ppc = a.get_component_by_class(unreal.PostProcessComponent)
                s = ppc.get_editor_property("settings")
                if NIGHT:
                    s.set_editor_property("override_bloom_intensity", True)
                    s.set_editor_property("bloom_intensity", 1.5)               # neon signs bloom (gentle)
                    s.set_editor_property("scene_fringe_intensity", 0.25)
                    s.set_editor_property("vignette_intensity", 0.5)
                    s.set_editor_property("scene_color_tint", unreal.LinearColor(0.65, 0.80, 1.25, 1.0))
                    s.set_editor_property("override_auto_exposure_bias", True)
                    s.set_editor_property("auto_exposure_bias", -1.5)           # keep the street dark
                else:
                    s.set_editor_property("scene_fringe_intensity", 0.3)
                    s.set_editor_property("vignette_intensity", 0.3)
                ppc.set_editor_property("settings", s)
            except Exception as e:
                unreal.log_warning("MegaCity: atmosphere fine-tune skipped: %s" % e)
    except Exception as e:
        unreal.log_error("MegaCity atmosphere failed (continuing): %s" % e)

    # GameMode override
    try:
        gm = unreal.load_asset(GAMEMODE)
        gm_cls = gm.generated_class() if gm else None
        ws = next((a for a in actors.get_all_level_actors() if isinstance(a, unreal.WorldSettings)), None)
        if ws and gm_cls:
            ws.set_editor_property("default_game_mode", gm_cls)
            unreal.log("MegaCity: GameMode override set")
        else:
            unreal.log_warning("MegaCity: set GameMode override in World Settings manually")
    except Exception as e:
        unreal.log_error("MegaCity GameMode failed: %s" % e)

    les.save_current_level()
    unreal.log("MegaCity: DONE (SCALE %.2f, street_len %.0f). Press Play." % (SCALE, street_len))


try:
    build()
except Exception as e:
    unreal.log_error("MegaCity build FAILED: %s" % e)
