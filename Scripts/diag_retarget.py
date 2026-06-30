# Probe: what retarget APIs exist in this build?
# Run:  py "C:/Claude1/ActionRPG_UE5/Scripts/diag_retarget.py"
import unreal

unreal.log("UNREAL retarget attrs: %s" % sorted([a for a in dir(unreal) if "retarget" in a.lower()]))
unreal.log("UNREAL batch/anim-export attrs: %s" % sorted([a for a in dir(unreal) if "batch" in a.lower() or ("anim" in a.lower() and ("export" in a.lower() or "library" in a.lower()))]))

try:
    rtg = unreal.load_asset("/Game/SciFi/Retarget/RTG_Mann_To_Murdock")
    c = unreal.IKRetargeterController.get_controller(rtg)
    unreal.log("IKRetargeterController methods: %s" % [m for m in dir(c) if not m.startswith('_')])
except Exception as e:
    unreal.log("controller probe failed: %s" % e)

# Common helper libraries that sometimes carry retarget/export functions
for cls in ["IKRetargetBatchOperation", "AnimationBlueprintLibrary", "EditorAnimationLibrary", "AnimationLibrary"]:
    try:
        o = getattr(unreal, cls)
        unreal.log("HAS %s -> %s" % (cls, [m for m in dir(o) if not m.startswith('_')][:40]))
    except Exception as e:
        unreal.log("NO %s" % cls)
