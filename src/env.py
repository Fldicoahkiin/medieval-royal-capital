import bpy, math, os
from mathutils import Vector
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/assets'
def world(hdr='table_mountain_2_puresky',rot=0.,strength=1.,sun_dir=None,sun_e=4.,sun_col=(1,.80,.58),sun_size=.7):
    sc=bpy.context.scene; w=bpy.data.worlds.new('Sky'); sc.world=w
    try: w.use_nodes=True
    except Exception: pass
    t=w.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputWorld'); b=t.nodes.new('ShaderNodeBackground'); e=t.nodes.new('ShaderNodeTexEnvironment'); m=t.nodes.new('ShaderNodeMapping'); c=t.nodes.new('ShaderNodeTexCoord')
    e.image=bpy.data.images.load(f'{R}/hdri/{hdr}.hdr',check_existing=True); m.inputs['Rotation'].default_value=(0,0,rot); t.links.new(c.outputs['Generated'],m.inputs[0]); t.links.new(m.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],b.inputs[0]); b.inputs[1].default_value=strength; t.links.new(b.outputs[0],o.inputs[0])
    if sun_dir is not None:
        l=bpy.data.lights.new('Sun','SUN'); l.energy=sun_e; l.color=sun_col; l.angle=math.radians(sun_size); s=bpy.data.objects.new('Sun',l); sc.collection.objects.link(s); s.rotation_euler=Vector(sun_dir).to_track_quat('Z','Y').to_euler(); return s
def cam(name,loc,tgt,lens=28,fstop=None,focus=None,col=None,level=0.):
    c=bpy.data.cameras.new(name); c.lens=lens; c.clip_end=20000; c.clip_start=.05; o=bpy.data.objects.new(name,c); (col or bpy.context.scene.collection).objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if level:                                             # architectural shift: take `level` of the pitch as lens shift so walls stay upright
        d=Vector(tgt)-Vector(loc); h=math.hypot(d.x,d.y); p=math.atan2(d.z,h); q=p*(1-level); o.rotation_euler=Vector((d.x/h*math.cos(q),d.y/h*math.cos(q),math.sin(q))).to_track_quat('-Z','Y').to_euler(); c.shift_y=math.tan(p-q)*lens/36.
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus or (Vector(tgt)-Vector(loc)).length
    return o
def settings(w,h,spp,exposure=0.,look='AgX - Base Contrast',thr=.03):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=thr; c.use_denoising=True; c.max_bounces=8; c.diffuse_bounces=4; c.glossy_bounces=3; c.transmission_bounces=4; c.transparent_max_bounces=24; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=6; c.blur_glossy=1.
    s.render.resolution_x,s.render.resolution_y=w,h; s.render.use_persistent_data=True; s.view_settings.view_transform='AgX';
    try: s.view_settings.look=look
    except TypeError: s.view_settings.look='None'
    s.view_settings.exposure=exposure
