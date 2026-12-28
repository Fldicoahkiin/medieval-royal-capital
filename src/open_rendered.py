"""Run by 打开王都.command: look through the camera, use the graphics card, and keep the viewport light. Final renders (F12) are untouched."""
import bpy,os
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
    heavy=(os.sysconf('SC_PHYS_PAGES')*os.sysconf('SC_PAGE_SIZE')>30e9) if hasattr(os,'sysconf') else True      # rendered view straight away only where memory allows
    for s in bpy.data.scenes: s.render.use_simplify=True; s.cycles.texture_limit='512'; s.cycles.texture_limit_render='OFF'
    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            if a.type=='VIEW_3D':
                v=a.spaces.active; v.region_3d.view_perspective='CAMERA'; v.shading.type='RENDERED' if heavy else 'SOLID'
                try: v.shading.use_compositor='CAMERA'
                except (AttributeError,TypeError): pass
bpy.app.timers.register(go,first_interval=1.0)
