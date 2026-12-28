"""Run by 打开王都.command: Blender opens files in solid view, so switch every 3D view to the camera and to rendered shading."""
import bpy
def go():
    prefs=bpy.context.preferences.addons.get('cycles')
    if prefs:                                                                # use the graphics card when there is one
        p=prefs.preferences
        for t in ('METAL','OPTIX','CUDA','HIP','ONEAPI'):
            try: p.compute_device_type=t; p.get_devices()
            except TypeError: continue
            if any(d.type==t for d in p.devices):
                for d in p.devices: d.use=True
                for s in bpy.data.scenes: s.cycles.device='GPU'
                break
    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            if a.type=='VIEW_3D':
                v=a.spaces.active; v.region_3d.view_perspective='CAMERA'; v.shading.type='RENDERED'
                try: v.shading.use_compositor='CAMERA'
                except (AttributeError,TypeError): pass
bpy.app.timers.register(go,first_interval=1.0)
