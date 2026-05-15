# openarmx_robosuite_RL User Guide

[English](README.md) | [中文](README_CN.md)

## 1. Package Positioning

`openarmx_robosuite_RL` is a robosuite-based reinforcement learning package for OpenArmX cube grasping experiments.

The package provides a runnable experiment snapshot, including the OpenArmX robosuite robot assets, training and evaluation scripts, trained checkpoints, and demo media. The current task uses the OpenArmX dual-arm robot model, while the right arm and right gripper perform the grasp and the left arm remains parked.

Current stable demo: **visual-assisted centered grasping with an RL policy**.

This should be distinguished from a pure MuJoCo contact-only grasp solution. A pure-physics mode is included for debugging, but it is not the stable delivery path of this package.

<div align="center">
  <img src="assets/openarmx_visual_grasp_demo.gif" alt="OpenArmX visual-assisted grasp demo">
</div>

## 2. Package Structure

```text
openarmx_robosuite_RL/
├── README.md
├── README_CN.md
├── environment.yml
├── assets/
│   ├── openarmx_visual_grasp_demo.gif
│   └── openarmx_visual_grasp_demo_poster.jpg
├── docs/
│   └── blog_openarmx_robosuite_rl_grasp.md
├── models/
│   ├── openarmx_visual_actor.pth
│   └── openarmx_visual_actor_random.pth
├── scripts/
│   ├── setup_env.sh
│   └── verify_env.sh
├── third_party/
│   └── robosuite_assets/
│       ├── grippers/
│       │   └── openarmx_gripper.xml
│       └── robots/
│           ├── openarmx/
│           │   ├── robot.xml
│           │   └── mujoco_meshes/
│           └── openarmx_urdf/
│               ├── robot.xml
│               └── mujoco_meshes/
└── project/
    ├── collect_openarmx_data.py
    ├── evaluate_openarmx_policy.py
    ├── record_openarmx_policy_video.py
    ├── run_openarmx_standalone_viewer.py
    ├── train_openarmx_ddpg_bc.py
    ├── checkpoints/
    │   ├── openarmx_visual_actor.pth
    │   └── openarmx_visual_actor_random.pth
    └── openarmx_rl/
        ├── __init__.py
        ├── assets.py
        ├── ddpg_bc.py
        ├── env.py
        └── robosuite_models.py
```

Main directories:

| Path | Description |
|------|-------------|
| `project/` | Training, evaluation, rendering, and data collection scripts |
| `project/openarmx_rl/` | Environment wrapper, DDPG+BC implementation, and OpenArmX robosuite registration |
| `project/checkpoints/` | Checkpoints used directly by the scripts |
| `models/` | Checkpoint copies for external delivery or archiving |
| `third_party/robosuite_assets/` | Bundled OpenArmX robot XML, gripper XML, and mesh assets |
| `assets/` | Demo GIF and poster image |
| `scripts/` | Environment setup and verification scripts |

## 3. System Pipeline

The experiment pipeline is:

1. Register the bundled OpenArmX robot and gripper models in robosuite.
2. Build a tabletop cube-grasping simulation scene.
3. Generate expert demonstration transitions with the scripted visual-grasp logic.
4. Save demonstration data as `.npz` datasets.
5. Train a policy with DDPG + behavior cloning.
6. Evaluate the trained actor or record rollout videos.

## 4. Main Functions

1. Registers `OpenArmX` and `OpenArmXGripper` from package-relative assets.
2. Supports fixed-position and randomized-position cube grasping experiments.
3. Provides data collection, training, evaluation, video recording, and standalone viewer scripts.
4. Includes trained checkpoints for immediate smoke testing.
5. Includes a setup script that can recreate a usable conda environment from this folder.

## 5. Environment Setup

### Recommended Setup

On a new machine, prepare:

1. This complete package folder.
2. Conda or Miniconda.
3. Network access to pip and the PyTorch package index.

Run:

```bash
cd /path/to/openarmx_robosuite_RL
./scripts/setup_env.sh --env-name openarmx_rl --verify
```

The script creates a conda environment, installs `robosuite==1.5.2`, installs the required Python packages, and runs a smoke test using the bundled OpenArmX assets and checkpoint.

### Manual Setup

```bash
conda create -n openarmx_rl python=3.11 -y
conda activate openarmx_rl

python -m pip install -U pip setuptools wheel
python -m pip install numpy mujoco
python -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
python -m pip install robosuite==1.5.2
```

The environment can also be recreated from `environment.yml` if preferred.

## 6. Quick Start

### Enter The Project

```bash
conda activate openarmx_rl
cd /path/to/openarmx_robosuite_RL/project
```

### Verify Robot Registration

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 NUMBA_DISABLE_JIT=1 \
python -c "from openarmx_rl import configure_robosuite_assets; configure_robosuite_assets(); from robosuite.models.robots import create_robot; print(create_robot('OpenArmX').__class__.__name__)"
```

Expected output:

```text
OpenArmX
```

### Run The Verified Evaluation

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 NUMBA_DISABLE_JIT=1 \
python evaluate_openarmx_policy.py \
  --checkpoint checkpoints/openarmx_visual_actor_random.pth \
  --episodes 1 \
  --max-steps 240 \
  --random-cube-pos
```

Expected summary includes:

```text
success_rate=1.000
```

For smoke testing, keep the episode budget around `220` to `240` steps. Very short episodes may fail even when the environment and checkpoint are working correctly.

## 7. Common Commands

### Evaluate The Random-Position Policy

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 NUMBA_DISABLE_JIT=1 \
python evaluate_openarmx_policy.py \
  --checkpoint checkpoints/openarmx_visual_actor_random.pth \
  --episodes 10 \
  --max-steps 240 \
  --random-cube-pos \
  --render \
  --render-delay 0.03
```

### Evaluate The Fixed-Position Policy

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 NUMBA_DISABLE_JIT=1 \
python evaluate_openarmx_policy.py \
  --checkpoint checkpoints/openarmx_visual_actor.pth \
  --episodes 5 \
  --max-steps 220
```

### Collect Demonstration Data

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 NUMBA_DISABLE_JIT=1 \
python collect_openarmx_data.py \
  --output-dir openarmx_visual_grasp_dataset_random_tight \
  --episodes 50 \
  --max-steps 220 \
  --random-cube-pos
```

### Train The Random-Position Policy

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 NUMBA_DISABLE_JIT=1 \
python train_openarmx_ddpg_bc.py \
  --dataset-dir openarmx_visual_grasp_dataset_random_tight \
  --checkpoint checkpoints/openarmx_visual_actor_random.pth \
  --pretrain-steps 300 \
  --total-steps 1500 \
  --random-cube-pos
```

### Record A Policy Rollout Video

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 NUMBA_DISABLE_JIT=1 \
python record_openarmx_policy_video.py \
  --checkpoint checkpoints/openarmx_visual_actor_random.pth \
  --output openarmx_policy_rollout_random.mp4 \
  --frames-dir openarmx_policy_frames_random \
  --episodes 10 \
  --max-steps 220
```

### Open The Pure-Physics Debug Viewer

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 NUMBA_DISABLE_JIT=1 \
python run_openarmx_standalone_viewer.py --pure-physics --debug-state
```

## 8. Experiment Configuration

Default randomized cube range:

```text
x: -0.305 to -0.270
y: -0.160 to -0.120
z: fixed at 0.815
```

This is a constrained randomized region selected for the current expert and trained policy. It is not a full-table randomization range.

OpenArmX-specific assets are loaded from:

```text
third_party/robosuite_assets/
```

Generic robosuite assets, such as `bases/null_mount.xml`, are still loaded from the installed `robosuite` package. No separate `/home/y/robosuite` source tree is required for normal package use.

## 9. Verified Environment

The package has been verified with:

```text
Python: 3.11.15
PyTorch: 2.11.0+cpu
robosuite: 1.5.2
MuJoCo: 3.8.0
NumPy: 2.4.4
```

It has also been verified in a fresh conda environment using only this folder plus the pip package `robosuite==1.5.2`.

Run the packaged verification script with:

```bash
cd /path/to/openarmx_robosuite_RL
./scripts/verify_env.sh --env-name openarmx_rl
```

Successful output includes the registered robot class, package-local OpenArmX XML path, robosuite base XML path, and evaluation `success_rate`.

## 10. FAQ

### Why use `NUMBA_DISABLE_JIT=1`?

Some robosuite / numba combinations behave differently during import. Setting `NUMBA_DISABLE_JIT=1` makes the runtime path more consistent across machines.

### Why can import pass but evaluation still fail?

Import success only verifies dependencies, asset paths, and robot registration. Policy success also depends on checkpoint selection, cube range, episode length, and render/runtime settings.

### The viewer prints `corrupted double-linked list` on exit. Did the policy fail?

Not necessarily. This is usually an OpenGL or viewer cleanup issue during process shutdown. Use terminal output such as `success=True` and `success_rate` as the evaluation result.

### Is this a pure-physics grasp solution?

No. The stable demonstration is a visual-assisted centered grasp policy. Pure-physics mode is available for contact, friction, gripper, and scene debugging.

## 👤 Author

- **Yao Wenhao** (姚文昊)
- Company: Chengdu Changshu Robot Co., Ltd.
- Website: https://openarmx.com/

## 🏷️ Version

v1.0.0

## 📜 License

This work is licensed under the Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License (CC BY-NC-SA 4.0).

Copyright (c) 2026 Chengdu Changshu Robot Co., Ltd.

For details, see [LICENSE_CN.md](LICENSE) or visit: http://creativecommons.org/licenses/by-nc-sa/4.0/

---

## 📞 Contact Us

### Chengdu Changshu Robotics Co., Ltd.
**Chengdu Changshu Robotics Co., Ltd.**

| Contact | Info |
|---------|------|
| 📧 Email | openarmrobot@gmail.com |
| 📱 Phone/WeChat | +86-17746530375 |
| 🌐 Website | <https://openarmx.com/> |
| 📍 Address | Huacheng Machinery Factory, No.11 Xinye 8th Street, West Area, Tianjin Economic-Technological Development Area |
| 👤 Contact Person | Mr. Wang |
