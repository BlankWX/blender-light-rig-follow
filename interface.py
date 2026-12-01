# SPDX-License-Identifier: GPL-3.0-or-later
"""场景设置和中文侧栏。"""

import bpy
from bpy.props import BoolProperty, EnumProperty, PointerProperty, StringProperty

from . import binding


def update_settings(self, context):
    binding.apply_settings(self.id_data)


def poll_empty(self, obj):
    return obj.type == "EMPTY" and self.id_data.objects.get(obj.name) == obj


class LightRigFollowSettings(bpy.types.PropertyGroup):
    rig: PointerProperty(
        name="灯光总控", type=bpy.types.Object, poll=poll_empty, update=update_settings,
        description="选取整组灯光共用的父级空物体", options=set(),
    )
    enabled: BoolProperty(name="启用跟随", default=True, update=update_settings, options=set())
    front_axis: EnumProperty(
        name="灯组正面", items=binding.AXES, default="TRACK_NEGATIVE_Y",
        update=update_settings, options=set(),
    )
    bound_rig: PointerProperty(type=bpy.types.Object, options={"HIDDEN"})
    constraint_name: StringProperty(options={"HIDDEN"})


class VIEW3D_PT_light_rig_follow(bpy.types.Panel):
    bl_label = "灯光总控跟随镜头"
    bl_idname = "VIEW3D_PT_light_rig_follow"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "灯光跟随"

    def draw(self, context):
        layout = self.layout
        scene = context.scene
        settings = scene.light_rig_follow
        layout.prop(settings, "rig")
        layout.prop(settings, "front_axis")
        layout.prop(settings, "enabled")
        if scene.camera:
            layout.label(text=f"摄像机 · {scene.camera.name}", icon="CAMERA_DATA")
        if not settings.rig or not settings.enabled:
            return
        issue = binding.rig_problem(scene, settings.rig) or binding.camera_problem(settings.rig, scene.camera)
        if not issue and binding.owned_constraint(settings) is None:
            issue = "请重新启用跟随以绑定总控"
        if issue:
            layout.label(text=issue, icon="INFO")
