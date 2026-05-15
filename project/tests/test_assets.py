import os
from pathlib import Path

os.environ.setdefault("NUMBA_DISABLE_JIT", "1")

from openarmx_rl.assets import configure_robosuite_assets


def test_openarmx_assets_resolve_inside_package():
    from robosuite.utils import mjcf_utils

    asset_root = configure_robosuite_assets()
    robot_xml = Path(mjcf_utils.xml_path_completion("robots/openarmx/robot.xml"))
    gripper_xml = Path(mjcf_utils.xml_path_completion("grippers/openarmx_gripper.xml"))
    base_xml = Path(mjcf_utils.xml_path_completion("bases/null_mount.xml"))

    assert robot_xml.exists()
    assert gripper_xml.exists()
    assert base_xml.exists()
    assert robot_xml.is_relative_to(asset_root)
    assert gripper_xml.is_relative_to(asset_root)
    assert not base_xml.is_relative_to(asset_root)
