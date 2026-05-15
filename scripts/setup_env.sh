#!/usr/bin/env bash
set -euo pipefail

ENV_NAME="${OPENARMX_RL_ENV_NAME:-openarmx_rl}"
PYTHON_VERSION="${OPENARMX_RL_PYTHON_VERSION:-3.11}"
PACKAGE_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

usage() {
  cat <<EOF
Usage: $0 [--env-name NAME] [--python VERSION] [--verify]

Creates a conda environment for this OpenArmX robosuite RL package.

Options:
  --env-name NAME    Conda environment name. Default: ${ENV_NAME}
  --python VERSION   Python version. Default: ${PYTHON_VERSION}
  --verify           Run scripts/verify_env.sh after installation.
  -h, --help         Show this help.
EOF
}

RUN_VERIFY=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --env-name)
      ENV_NAME="$2"
      shift 2
      ;;
    --python)
      PYTHON_VERSION="$2"
      shift 2
      ;;
    --verify)
      RUN_VERIFY=1
      shift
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

if ! command -v conda >/dev/null 2>&1; then
  echo "conda was not found. Install Miniconda or Anaconda first." >&2
  exit 1
fi

eval "$(conda shell.bash hook)"

if conda env list | awk '{print $1}' | grep -qx "${ENV_NAME}"; then
  echo "Using existing conda environment: ${ENV_NAME}"
else
  conda create -n "${ENV_NAME}" "python=${PYTHON_VERSION}" -y
fi

conda activate "${ENV_NAME}"

python -m pip install -U pip setuptools wheel
python -m pip install numpy mujoco
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install Pillow opencv-python
python -m pip install "robosuite==1.5.2"

echo
echo "Environment ready: ${ENV_NAME}"
echo "Package root: ${PACKAGE_ROOT}"
echo
echo "To verify:"
echo "  conda activate ${ENV_NAME}"
echo "  ${PACKAGE_ROOT}/scripts/verify_env.sh --env-name ${ENV_NAME}"

if [[ "${RUN_VERIFY}" == "1" ]]; then
  "${PACKAGE_ROOT}/scripts/verify_env.sh" --env-name "${ENV_NAME}"
fi
