# openarmx_robosuite_RL 使用说明

[English](README.md) | [中文](README_CN.md)

## 1. 包定位

`openarmx_robosuite_RL` 是 OpenArmX 基于 robosuite 的小方块抓取强化学习实验包。

本包提供一份可直接运行的实验快照，包含 OpenArmX robosuite 机器人资源、训练与评估脚本、已训练 checkpoint 和演示素材。当前任务使用 OpenArmX 双手机械臂模型，其中右臂和右夹爪执行抓取，左臂保持停放。

当前稳定演示方案：**视觉辅助居中抓取 + 强化学习策略**。

该方案应与纯 MuJoCo 接触物理抓取区分开。包内提供纯物理模式用于调试，但它不是当前稳定交付路径。

<div align="center">
  <img src="assets/openarmx_visual_grasp_demo.gif" alt="OpenArmX 视觉辅助抓取演示">
</div>

## 2. 包结构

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

主要目录说明：

| 路径 | 说明 |
|------|------|
| `project/` | 训练、评估、渲染、数据采集脚本 |
| `project/openarmx_rl/` | 环境封装、DDPG+BC 实现、OpenArmX robosuite 注册逻辑 |
| `project/checkpoints/` | 脚本默认直接使用的模型 checkpoint |
| `models/` | 用于交付或归档的 checkpoint 副本 |
| `third_party/robosuite_assets/` | 随包提供的 OpenArmX 机器人 XML、夹爪 XML 和 mesh 资源 |
| `assets/` | 演示 GIF 和封面图 |
| `scripts/` | 环境安装与验证脚本 |

## 3. 系统链路

实验流程如下：

1. 在 robosuite 中注册随包提供的 OpenArmX 机器人和夹爪模型。
2. 构建桌面小方块抓取仿真场景。
3. 使用脚本化视觉抓取逻辑生成专家示范数据。
4. 将示范轨迹保存为 `.npz` 数据集。
5. 使用 DDPG + 行为克隆训练策略。
6. 评估已训练 actor，或录制策略 rollout 视频。

## 4. 主要功能

1. 从包内相对路径注册 `OpenArmX` 和 `OpenArmXGripper`。
2. 支持固定位置与随机位置小方块抓取实验。
3. 提供数据采集、训练、评估、视频录制和独立 viewer 脚本。
4. 内置已训练 checkpoint，可直接进行 smoke test。
5. 提供安装脚本，可仅依赖当前文件夹重建可用 conda 环境。

## 5. 环境安装

### 推荐安装方式

新机器需要准备：

1. 当前完整文件夹。
2. Conda 或 Miniconda。
3. 可访问 pip 与 PyTorch 下载源的网络。

执行：

```bash
cd /path/to/openarmx_robosuite_RL
./scripts/setup_env.sh --env-name openarmx_rl --verify
```

脚本会创建 conda 环境，安装 `robosuite==1.5.2` 与所需 Python 包，并使用包内 OpenArmX 资源和 checkpoint 运行一次 smoke test。

### 手动安装

```bash
conda create -n openarmx_rl python=3.11 -y
conda activate openarmx_rl

python -m pip install -U pip setuptools wheel
python -m pip install numpy mujoco
python -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
python -m pip install robosuite==1.5.2
```

如需使用环境文件，也可以通过 `environment.yml` 重建环境。

## 6. 快速启动

### 进入项目目录

```bash
conda activate openarmx_rl
cd /path/to/openarmx_robosuite_RL/project
```

### 验证机器人注册

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 NUMBA_DISABLE_JIT=1 \
python -c "from openarmx_rl import configure_robosuite_assets; configure_robosuite_assets(); from robosuite.models.robots import create_robot; print(create_robot('OpenArmX').__class__.__name__)"
```

期望输出：

```text
OpenArmX
```

### 运行已验证评估命令

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 NUMBA_DISABLE_JIT=1 \
python evaluate_openarmx_policy.py \
  --checkpoint checkpoints/openarmx_visual_actor_random.pth \
  --episodes 1 \
  --max-steps 240 \
  --random-cube-pos
```

期望 summary 中包含：

```text
success_rate=1.000
```

做 smoke test 时，建议将 episode 步数保持在 `220` 到 `240` 左右。步数过短时，即使环境和 checkpoint 正常，也可能评估失败。

## 7. 常用命令

### 随机位置策略评估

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

### 固定位置策略评估

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 NUMBA_DISABLE_JIT=1 \
python evaluate_openarmx_policy.py \
  --checkpoint checkpoints/openarmx_visual_actor.pth \
  --episodes 5 \
  --max-steps 220
```

### 采集示范数据

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 NUMBA_DISABLE_JIT=1 \
python collect_openarmx_data.py \
  --output-dir openarmx_visual_grasp_dataset_random_tight \
  --episodes 50 \
  --max-steps 220 \
  --random-cube-pos
```

### 训练随机位置策略

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 NUMBA_DISABLE_JIT=1 \
python train_openarmx_ddpg_bc.py \
  --dataset-dir openarmx_visual_grasp_dataset_random_tight \
  --checkpoint checkpoints/openarmx_visual_actor_random.pth \
  --pretrain-steps 300 \
  --total-steps 1500 \
  --random-cube-pos
```

### 录制策略视频

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 NUMBA_DISABLE_JIT=1 \
python record_openarmx_policy_video.py \
  --checkpoint checkpoints/openarmx_visual_actor_random.pth \
  --output openarmx_policy_rollout_random.mp4 \
  --frames-dir openarmx_policy_frames_random \
  --episodes 10 \
  --max-steps 220
```

### 打开纯物理调试 viewer

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 NUMBA_DISABLE_JIT=1 \
python run_openarmx_standalone_viewer.py --pure-physics --debug-state
```

## 8. 实验配置

默认随机方块范围：

```text
x: -0.305 到 -0.270
y: -0.160 到 -0.120
z: 固定为 0.815
```

这是为当前专家策略和已训练模型选择的受限随机区域，不是完整桌面范围随机化。

OpenArmX 专用资源加载自：

```text
third_party/robosuite_assets/
```

robosuite 通用资源，例如 `bases/null_mount.xml`，仍从已安装的 `robosuite` 包中加载。正常使用本包时，不需要额外依赖 `/home/y/robosuite` 源码目录。

## 9. 已验证环境

本包已在以下版本中验证：

```text
Python: 3.11.15
PyTorch: 2.11.0+cpu
robosuite: 1.5.2
MuJoCo: 3.8.0
NumPy: 2.4.4
```

同时也已在全新 conda 环境中验证过：仅依赖当前文件夹和 pip 版 `robosuite==1.5.2` 即可运行。

可使用随包验证脚本：

```bash
cd /path/to/openarmx_robosuite_RL
./scripts/verify_env.sh --env-name openarmx_rl
```

验证成功时，输出中会包含已注册机器人类、包内 OpenArmX XML 路径、robosuite 基础 XML 路径和评估 `success_rate`。

## 10. 常见问题

### 为什么要设置 `NUMBA_DISABLE_JIT=1`？

不同 robosuite / numba 组合在导入阶段可能表现不同。设置 `NUMBA_DISABLE_JIT=1` 可以让运行路径在不同机器上更稳定。

### 为什么导入成功，但评估仍可能失败？

导入成功只能验证依赖、资源路径和机器人注册。策略是否成功还取决于 checkpoint、方块范围、episode 步数和运行设置。

### viewer 退出时出现 `corrupted double-linked list`，是否代表策略失败？

不一定。这通常是 OpenGL 或 viewer 在进程退出清理阶段的问题。评估结果应以终端中的 `success=True` 和 `success_rate` 为准。

### 这是纯物理抓取方案吗？

不是。当前稳定演示是视觉辅助居中抓取策略。纯物理模式主要用于接触、摩擦、夹爪和场景参数调试。

## 👤 作者

- **姚文昊** (Yao Wenhao)
- 公司：成都长数机器人有限公司
- 网站：https://openarmx.com/

## 🏷️ 版本

v1.0.0

## 📜 许可证

本作品采用知识共享 署名-非商业性使用-相同方式共享 4.0 国际许可协议 (CC BY-NC-SA 4.0) 进行许可。

版权所有 (c) 2026 成都长数机器人有限公司 (Chengdu Changshu Robot Co., Ltd.)

详情请参阅 [LICENSE_CN.md](LICENSE) 文件或访问：http://creativecommons.org/licenses/by-nc-sa/4.0/

---

## 📞 联系我们

### 成都长数机器人有限公司
**Chengdu Changshu Robotics Co., Ltd.**

| 联系方式 | 信息 |
|---------|------|
| 📧 邮箱 | openarmrobot@gmail.com |
| 📱 电话/微信 | +86-17746530375 |
| 🌐 官网 | <https://openarmx.com/> |
| 📍 地址 | 天津经济技术开发区西区新业八街11号华诚机械厂 |
| 👤 联系人 | 王先生 |
