"""render.py blend outdir w h spp cams [ev] : renders scene-linear EXR (colour+depth) and the graded PNG.  spp=0 only re-grades existing EXRs."""
import sys,os,time,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,env,grade
a=sys.argv; f,out,w,h,spp=a[1],a[2],int(a[3]),int(a[4]),int(a[5]); cams=a[6].split(','); ev=float(a[7]) if len(a)>7 else 0.
bpy.ops.wm.open_mainfile(filepath=f); import views; views.sync(); s=bpy.context.scene; env.settings(w,h,max(spp,1),ev,look='AgX - Medium High Contrast'); os.makedirs(out,exist_ok=True)
s.view_layers[0].use_pass_z=True; I=s.render.image_settings
if hasattr(I,'media_type'): I.media_type='MULTI_LAYER_IMAGE'
I.file_format='OPEN_EXR_MULTILAYER'; I.color_depth='32'
for c in cams:
    t=time.time(); o=next(x for x in bpy.data.objects if x.type=='CAMERA' and x.name.startswith(c)); s.camera=o; p=f'{out}/{o.name}'; L=o.matrix_world.translation
    for q in bpy.data.objects:                                   # the figures are made for the middle distance: keep them out of the lens
        if q.type=='MESH' and q.data.name.startswith('Person'): q.hide_render=(q.matrix_world.translation-L).length<4.5
    if spp:
        s.render.filepath=p+'.exr'; bpy.ops.render.render(write_still=True)
    json.dump(dict(M=[list(r) for r in o.matrix_world],lens=o.data.lens,sx=o.data.shift_x,sy=o.data.shift_y,ev=ev+o.get('ev',0.),haze=o.get('haze',1.)),open(p+'.json','w')); grade.grade(p); print(o.name,round(time.time()-t,1),'s',flush=True)
