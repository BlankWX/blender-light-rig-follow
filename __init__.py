# SPDX-License-Identifier: GPL-3.0-or-later
"""注册面板与场景生命周期事件。"""

import bpy
from bpy.app.handlers import persistent

from . import binding, interface


@persistent
def sync_scene_camera(scene, depsgraph=None):
    settings = scene.light_rig_follow
    if not settings.enabled or not settings.rig:
        return
    if settings.bound_rig:
        binding.sync_camera(settings, scene.camera)
    else:
        binding.apply_settings(scene)


@persistent
def sync_camera_cut(scene, depsgraph=None):
    # 帧前回调可能先于 Blender 将时间线标记写入 scene.camera。
    settings = scene.light_rig_follow
    if not settings.enabled or not settings.bound_rig:
        return
    markers = [marker for marker in scene.timeline_markers if marker.camera]
    camera = scene.camera
    if markers:
        preceding = [marker for marker in markers if marker.frame <= scene.frame_current]
        marker = max(preceding, key=lambda m: m.frame) if preceding else min(markers, key=lambda m: m.frame)
        camera = marker.camera
    binding.sync_camera(settings, camera)


_CLASSES = (interface.LightRigFollowSettings, interface.VIEW3D_PT_light_rig_follow)
_HANDLERS = (
    (bpy.app.handlers.depsgraph_update_pre, sync_scene_camera),
    (bpy.app.handlers.frame_change_pre, sync_camera_cut),
)


def register():
    for cls in _CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.Scene.light_rig_follow = bpy.props.PointerProperty(type=interface.LightRigFollowSettings)
    for handlers, callback in _HANDLERS:
        handlers.append(callback)


def unregister():
    for handlers, callback in reversed(_HANDLERS):
        handlers.remove(callback)
    for scene in bpy.data.scenes:
        binding.release(scene.light_rig_follow)
    del bpy.types.Scene.light_rig_follow
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
