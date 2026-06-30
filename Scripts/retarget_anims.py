# Step 2 of Murdock retargeting (headless): use RTG_Mann_To_Murdock to retarget ABP_Player
# and its animation sequences onto Murdock's skeleton, written to /Game/SciFi/MurdockAnims.
# Run:  py "C:/Claude1/ActionRPG_UE5/Scripts/retarget_anims.py"

import unreal

SRC = unreal.load_asset("/Game/Characters/Barbarous/SK_CharM_Barbarous")
TGT = unreal.load_asset("/Game/ParagonMurdock/Characters/Heroes/Murdock/Meshes/Murdock")
RTG = unreal.load_asset("/Game/SciFi/Retarget/RTG_Mann_To_Murdock")
ABP_PATH = "/Game/Characters/ABP_Player"
OUT_FOLDER = "/Game/SciFi/MurdockAnims"


def gather_assets():
    assets = [unreal.load_asset(ABP_PATH)]
    n = 0
    try:
        ar = unreal.AssetRegistryHelpers.get_asset_registry()
        opts = unreal.AssetRegistryDependencyOptions()
        try:
            opts.set_editor_property("include_hard_package_references", True)
        except Exception:
            pass
        deps = ar.get_dependencies(unreal.Name(ABP_PATH), opts) or []
        for d in deps:
            try:
                a = unreal.load_asset(str(d))
                if isinstance(a, unreal.AnimSequence):
                    assets.append(a); n += 1
            except Exception:
                pass
    except Exception as e:
        unreal.log_warning("dep scan failed: %s" % e)
    unreal.log("RETARGET: anim BP + %d anim sequences" % n)
    return assets


def run():
    assets = gather_assets()

    ctx = unreal.IKRetargetBatchOperationContext()
    unreal.log("CTX props: %s" % [m for m in dir(ctx) if not m.startswith('_')])

    # set the known fields, tolerating naming differences
    def trySet(prop, val):
        try:
            ctx.set_editor_property(prop, val); return True
        except Exception as e:
            unreal.log_warning("  set %s failed: %s" % (prop, e)); return False

    trySet("source_mesh", SRC)
    trySet("target_mesh", TGT)
    trySet("ik_retarget_asset", RTG)
    trySet("assets_to_retarget", assets)
    # output naming -> put copies in OUT_FOLDER with a _Murdock suffix
    trySet("name_rule", None)  # placeholder; refined after we see CTX props
    trySet("remap_referenced_assets", True)
    trySet("folder_path", unreal.DirectoryPath(OUT_FOLDER))

    unreal.log("BATCH ops: %s" % [m for m in dir(unreal.IKRetargetBatchOperation) if not m.startswith('_')])
    try:
        unreal.IKRetargetBatchOperation.run_retarget(ctx)
        unreal.log("RETARGET DONE")
    except Exception as e:
        unreal.log_error("run_retarget failed: %s" % e)


try:
    run()
except Exception as e:
    unreal.log_error("retarget_anims FAILED: %s" % e)
