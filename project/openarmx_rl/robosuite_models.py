from __future__ import annotations

import numpy as np

from robosuite.models.grippers.gripper_model import GripperModel
from robosuite.models.robots.manipulators.manipulator_model import ManipulatorModel
from robosuite.utils import mjcf_utils


class OpenArmX(ManipulatorModel):
    """Fixed-base OpenArmX dual-arm robot for this delivery package."""

    arms = ["right", "left"]

    _ARM_JOINTS = {
        "right": [f"openarmx_right_joint{i}" for i in range(1, 8)],
        "left": [f"openarmx_left_joint{i}" for i in range(1, 8)],
    }
    _ARM_ACTUATORS = {
        "right": [f"openarmx_right_joint{i}_motor" for i in range(1, 8)],
        "left": [f"openarmx_left_joint{i}_motor" for i in range(1, 8)],
    }

    def __init__(self, idn=0):
        super().__init__(mjcf_utils.xml_path_completion("robots/openarmx/robot.xml"), idn=idn)

    def update_joints(self):
        self._base_joints = []
        self._torso_joints = []
        self._head_joints = []
        self._legs_joints = []
        self._arms_joints = self.correct_naming(
            [joint for arm in self.arms for joint in self._ARM_JOINTS[arm]]
        )

    def update_actuators(self):
        self._base_actuators = []
        self._torso_actuators = []
        self._head_actuators = []
        self._legs_actuators = []
        self._arms_actuators = self.correct_naming(
            [actuator for arm in self.arms for actuator in self._ARM_ACTUATORS[arm]]
        )

    @property
    def default_base(self):
        return "NullMount"

    @property
    def default_gripper(self):
        return {"right": "OpenArmXGripper", "left": "OpenArmXGripper"}

    @property
    def default_controller_config(self):
        return {"right": "default_openarmx", "left": "default_openarmx"}

    @property
    def init_qpos(self):
        return np.array(
            [
                0.0,
                0.8,
                0.0,
                0.9,
                0.0,
                0.0,
                0.0,
                0.02,
                0.02,
                0.0,
                -0.8,
                0.0,
                0.9,
                0.0,
                0.0,
                0.0,
                0.02,
                0.02,
            ]
        )

    @property
    def base_xpos_offset(self):
        return {
            "bins": (-0.5, 0, 0),
            "empty": (0, 0, 0),
            "table": lambda table_length: (-0.16 - table_length / 2, 0, 0.4),
        }

    @property
    def top_offset(self):
        return np.array((0, 0, 1.0))

    @property
    def _horizontal_radius(self):
        return 0.8

    @property
    def arm_type(self):
        return "bimanual"

    @property
    def _eef_name(self):
        return {"right": "openarmx_right_hand_tcp", "left": "openarmx_left_hand_tcp"}


class OpenArmXGripper(GripperModel):
    """Controller wrapper for OpenArmX finger joints already present in robot XML."""

    open_width = 0.044

    def __init__(self, idn=0):
        idn_text = str(idn)
        parts = idn_text.split("_", 1)
        self._robot_id = parts[0]
        self._arm = parts[1] if len(parts) > 1 else "right"
        self._finger_joints = [
            f"robot{self._robot_id}_openarmx_{self._arm}_finger_joint1",
            f"robot{self._robot_id}_openarmx_{self._arm}_finger_joint2",
        ]

        super().__init__(mjcf_utils.xml_path_completion("grippers/openarmx_gripper.xml"), idn=idn)

        for actuator, joint in zip(self._elements["actuators"], self._finger_joints):
            actuator.set("joint", joint)

        self.current_action = np.array([-1.0])

    def format_action(self, action):
        assert len(action) == self.dof
        self.current_action = np.clip(self.current_action + self.speed * np.sign(action), -1.0, 1.0)
        return np.repeat(-self.current_action, 2)

    @property
    def speed(self):
        return 0.2

    @property
    def dof(self):
        return 1

    @property
    def joints(self):
        return self._finger_joints

    @property
    def init_qpos(self):
        return np.array([self.open_width, self.open_width])

    @property
    def _important_geoms(self):
        return {
            "left_finger": [],
            "right_finger": [],
            "left_fingerpad": [],
            "right_fingerpad": [],
        }


def register_openarmx_models() -> None:
    from robosuite.models.grippers import GRIPPER_MAPPING
    from robosuite.models.robots.robot_model import REGISTERED_ROBOTS

    REGISTERED_ROBOTS["OpenArmX"] = OpenArmX
    GRIPPER_MAPPING["OpenArmXGripper"] = OpenArmXGripper
