# Murdock retargeting step 1 (headless): build IK Rigs for the mannequin + Murdock using
# UE's own auto-characterization, then an IK Retargeter that auto-maps the chains.
# Run:  py "C:/Claude1/ActionRPG_UE5/Scripts/retarget_murdock.py"

import unreal

SRC_MESH = "/Game/Characters/Barbarous/SK_CharM_Barbarous"
TGT_MESH = "/Game/ParagonMurdock/Characters/Heroes/Murdock/Meshes/Murdock"
OUT = "/Game/SciFi/Retarget"

at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary


def make_rig(name, mesh_path):
    full = OUT + "/" + name
    if eal.does_asset_exist(full):
        eal.delete_asset(full)
    rig = at.create_asset(name, OUT, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    ctrl = unreal.IKRigController.get_controller(rig)
    ctrl.set_skeletal_mesh(unreal.load_asset(mesh_path))
    try:
        ctrl.apply_auto_generated_retarget_definition()   # UE auto-detects spine/arms/legs/head + root
    except Exception as e:
        unreal.log_error("%s: auto retarget definition failed: %s" % (name, e))
    root = ctrl.get_retarget_root()
    chains = ctrl.get_retarget_chains()
    cnames = []
    for c in chains:
        try:
            cnames.append(str(c.get_editor_property("chain_name")))
        except Exception:
            cnames.append(str(c))
    unreal.log("RIG %s: root=%s, %d chains: %s" % (name, root, len(chains), cnames))
    eal.save_asset(full)
    return rig


def run():
    src = make_rig("IK_Mannequin", SRC_MESH)
    tgt = make_rig("IK_Murdock", TGT_MESH)

    rfull = OUT + "/RTG_Mann_To_Murdock"
    if eal.does_asset_exist(rfull):
        eal.delete_asset(rfull)
    rtg = at.create_asset("RTG_Mann_To_Murdock", OUT, unreal.IKRetargeter, unreal.IKRetargetFactory())
    rc = unreal.IKRetargeterController.get_controller(rtg)
    rc.set_ik_rig(unreal.RetargetSourceOrTarget.SOURCE, src)
    rc.set_ik_rig(unreal.RetargetSourceOrTarget.TARGET, tgt)
    rc.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
    eal.save_asset(rfull)
    unreal.log("retarget_murdock: RTG_Mann_To_Murdock built. DONE.")


try:
    run()
except Exception as e:
    unreal.log_error("retarget_murdock FAILED: %s" % e)
