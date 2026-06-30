# Probe: discover the correct IK Rig / skeleton bone-name API in this engine build.
# Run:  py "C:/Claude1/ActionRPG_UE5/Scripts/diag_ik.py"
import unreal

def names(o):
    return [m for m in dir(o) if not m.startswith("_")]

mesh = unreal.load_asset("/Game/ParagonMurdock/Characters/Heroes/Murdock/Meshes/Murdock")
unreal.log("PROBE mesh: %s  type=%s" % (mesh, type(mesh).__name__))
unreal.log("PROBE mesh bone/skel methods: %s" % [m for m in names(mesh) if "bone" in m.lower() or "skel" in m.lower()])

try:
    sk = mesh.get_editor_property("skeleton")
    unreal.log("PROBE skeleton asset: %s" % sk)
    unreal.log("PROBE skeleton methods: %s" % [m for m in names(sk) if "bone" in m.lower() or "ref" in m.lower()])
except Exception as e:
    unreal.log("PROBE skeleton get failed: %s" % e)

rig = unreal.AssetToolsHelpers.get_asset_tools().create_asset("IK_DIAG", "/Game/SciFi/Retarget", unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
ctrl = unreal.IKRigController.get_controller(rig)
unreal.log("PROBE IKRigController methods: %s" % names(ctrl))
try:
    ctrl.set_skeletal_mesh(mesh)
    unreal.log("PROBE set_skeletal_mesh OK")
except Exception as e:
    unreal.log("PROBE set_skeletal_mesh failed: %s" % e)

# try to read bones several ways
for desc, fn in [
    ("rig.skeleton.bone_names", lambda: list(rig.get_editor_property("skeleton").get_editor_property("bone_names"))),
    ("ctrl.get_skeleton().bone_names", lambda: list(ctrl.get_skeleton().bone_names)),
    ("IKRigController.get_bone_names(rig)", lambda: list(unreal.IKRigController.get_bone_names(rig))),
]:
    try:
        b = fn()
        unreal.log("PROBE OK [%s]: %d bones, first=%s" % (desc, len(b), b[:6]))
    except Exception as e:
        unreal.log("PROBE FAIL [%s]: %s" % (desc, e))

# Static helper library that often works:
try:
    b = unreal.IKRigController.get_controller(rig).get_skeletal_mesh()
    unreal.log("PROBE ctrl.get_skeletal_mesh -> %s" % b)
except Exception as e:
    unreal.log("PROBE get_skeletal_mesh fail: %s" % e)
