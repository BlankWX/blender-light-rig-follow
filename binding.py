# SPDX-License-Identifier: GPL-3.0-or-later
"""管理总控上的单个原生约束。视口、动画和渲染均由 Blender 求值。"""

from uuid import uuid4

from mathutils import Vector


WORLD_Z = Vector((0, 0, 1))
AXES = (
    ("TRACK_NEGATIVE_Y", "−Y", "局部负 Y 轴指向摄像机"),
    ("TRACK_Y", "+Y", "局部正 Y 轴指向摄像机"),
    ("TRACK_NEGATIVE_X", "−X", "局部负 X 轴指向摄像机"),
    ("TRACK_X", "+X", "局部正 X 轴指向摄像机"),
)


def owned_constraint(settings):
    owner = settings.bound_rig
    if owner and settings.constraint_name:
        constraint = owner.constraints.get(settings.constraint_name)
        if constraint and constraint.type == "LOCKED_TRACK":
            return constraint
    return None


def release(settings):
    constraint = owned_constraint(settings)
    if constraint:
        settings.bound_rig.constraints.remove(constraint)
    if settings.bound_rig:
        settings.bound_rig = None
    if settings.constraint_name:
        settings.constraint_name = ""


def rig_problem(scene, rig):
    if rig.type != "EMPTY" or scene.objects.get(rig.name) != rig:
        return "请选择本场景的空物体"
    if not rig.is_editable:
        return "总控为只读，请选择可编辑的空物体"
    axis = (rig.matrix_world.to_3x3() @ WORLD_Z).normalized()
    if axis.cross(WORLD_Z).length > 1e-5 or axis.length_squared == 0:
        return "总控局部 Z 轴已倾斜或缩放为零，请使用竖直总控"
    return ""


def camera_problem(rig, camera):
    if camera is None:
        return "请在场景属性中设置活动摄像机"
    parent = camera.parent
    while parent:
        if parent == rig:
            return "摄像机位于总控层级内，请移出后再跟随"
        parent = parent.parent
    return ""


def sync_camera(settings, camera):
    constraint = owned_constraint(settings)
    if constraint is None:
        return
    target = None if camera_problem(settings.bound_rig, camera) else camera
    if constraint.target != target:
        constraint.target = target
    if constraint.mute != (target is None):
        constraint.mute = target is None


def apply_settings(scene):
    settings = scene.light_rig_follow
    rig = settings.rig
    if rig != settings.bound_rig:
        release(settings)
    if not settings.enabled or rig is None or rig_problem(scene, rig):
        release(settings)
        return
    constraint = owned_constraint(settings)
    if constraint is None:
        constraint = rig.constraints.new("LOCKED_TRACK")
        constraint.name = f"镜头水平跟随 · {uuid4().hex[:12]}"
        constraint.lock_axis = "LOCK_Z"
        settings.bound_rig = rig
        settings.constraint_name = constraint.name
    constraint.track_axis = settings.front_axis
    sync_camera(settings, scene.camera)
