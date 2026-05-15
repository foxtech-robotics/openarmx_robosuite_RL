#!/usr/bin/env bash
set -euo pipefail

ENV_NAME="${OPENARMX_RL_ENV_NAME:-openarmx_rl}"
PACKAGE_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROJECT_DIR="${PACKAGE_ROOT}/project"
EPISODES="${OPENARMX_RL_VERIFY_EPISODES:-1}"
MAX_STEPS="${OPENARMX_RL_VERIFY_MAX_STEPS:-240}"

usage() {
  cat <<EOF
Usage: $0 [--env-name NAME] [--episodes N] [--max-steps N]

Verifies that this package can import OpenArmX from its bundled assets and run
one policy evaluation episode.
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --env-name)
      ENV_NAME="$2"
      shift 2
      ;;
    --episodes)
      EPISODES="$2"
      shift 2
      ;;
    --max-steps)
      MAX_STEPS="$2"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

eval "$(conda shell.bash hook)"
conda activate "${ENV_NAME}"

cd "${PROJECT_DIR}"

export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
export NUMBA_DISABLE_JIT=1

python - <<'PY'
from openarmx_rl.assets import configure_robosuite_assets

configure_robosuite_assets()

from robosuite.models.robots import create_robot
from robosuite.utils import mjcf_utils

print("robot_class=", create_robot("OpenArmX").__class__.__name__, sep="")
print("openarmx_xml=", mjcf_utils.xml_path_completion("robots/openarmx/robot.xml"), sep="")
print("base_xml=", mjcf_utils.xml_path_completion("bases/null_mount.xml"), sep="")
PY

python evaluate_openarmx_policy.py \
  --checkpoint checkpoints/openarmx_visual_actor_random.pth \
  --episodes "${EPISODES}" \
  --max-steps "${MAX_STEPS}" \
  --random-cube-pos
