from __future__ import annotations

import os
from pathlib import Path


def package_root() -> Path:
    return Path(__file__).resolve().parents[2]


def bundled_asset_root() -> Path:
    return package_root() / "third_party" / "robosuite_assets"


def _bundle_relative_path(xml_path: str) -> Path | None:
    candidates = (
        "robots/openarmx/",
        "robots/openarmx_urdf/",
        "grippers/openarmx_gripper.xml",
    )
    if any(xml_path.startswith(candidate) for candidate in candidates):
        return bundled_asset_root() / xml_path
    return None


def configure_robosuite_assets() -> Path:
    """
    Make robosuite resolve OpenArmX-specific XML / mesh paths from the package bundle.

    Only OpenArmX-specific paths are redirected. All other robosuite assets keep
    using the installed package defaults, so generic bases / arenas / objects
    still resolve correctly.
    """
    asset_root = bundled_asset_root()
    os.environ.setdefault("NUMBA_DISABLE_JIT", "1")

    import robosuite.models
    from robosuite.utils import mjcf_utils

    if getattr(mjcf_utils.xml_path_completion, "_openarmx_patched", False):
        return asset_root

    original_xml_path_completion = mjcf_utils.xml_path_completion

    def patched_xml_path_completion(xml_path, root=None):
        if not xml_path.startswith("/"):
            bundle_path = _bundle_relative_path(xml_path)
            if bundle_path is not None and bundle_path.exists():
                return str(bundle_path)
        return original_xml_path_completion(xml_path, root=root)

    patched_xml_path_completion._openarmx_patched = True  # type: ignore[attr-defined]
    mjcf_utils.xml_path_completion = patched_xml_path_completion
    from openarmx_rl.robosuite_models import register_openarmx_models

    register_openarmx_models()
    return asset_root
