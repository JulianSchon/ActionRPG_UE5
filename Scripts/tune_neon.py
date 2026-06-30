# In-place neon tuner for the MegaCity level: lowers the colored point-light intensity and
# the atmosphere bloom WITHOUT rebuilding (so stars and layout are preserved).
# Tweak the two numbers below and re-run to taste.
#
# Run from the editor Output Log:  py "C:/Claude1/ActionRPG_UE5/Scripts/tune_neon.py"

import unreal

NEON_INTENSITY = 2800.0   # colored street point-lights (was 6000)
BLOOM = 1.5               # atmosphere bloom (was 2.6)

MAP_PATH = "/Game/Maps/MegaCity"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary


def run():
    if eal.does_asset_exist(MAP_PATH):
        les.load_level(MAP_PATH)

    lights = 0
    atmos = 0
    for a in actors.get_all_level_actors():
        if isinstance(a, unreal.PointLight):
            try:
                a.get_editor_property("point_light_component").set_intensity(NEON_INTENSITY)
                lights += 1
            except Exception as e:
                unreal.log_warning("neon: light skip: %s" % e)
            continue
        ppc = a.get_component_by_class(unreal.PostProcessComponent)
        if ppc:
            try:
                s = ppc.get_editor_property("settings")
                s.set_editor_property("override_bloom_intensity", True)
                s.set_editor_property("bloom_intensity", BLOOM)
                ppc.set_editor_property("settings", s)
                atmos += 1
            except Exception as e:
                unreal.log_warning("neon: atmosphere skip: %s" % e)

    les.save_current_level()
    unreal.log("neon: set %d point-lights to %.0f, bloom %.2f on %d post-process volume(s). DONE." % (lights, NEON_INTENSITY, BLOOM, atmos))


try:
    run()
except Exception as e:
    unreal.log_error("neon tune FAILED: %s" % e)
