"""Does the compositor give the picture that grade.py gives?  parity.py blend outdir w h spp cams   (same render, two finishes)"""
import sys,os,json,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bpy,numpy as np,grade
from PIL import Image
def check(s,o,out):
    s.camera=o; bpy.context.view_layer.update(); p=f'{out}/{o.name}'; I=s.render.image_settings; I.media_type='IMAGE'; I.file_format='PNG'; s.render.filepath=p+'_f12.png'; t=time.time(); s.render.use_file_extension=True; bpy.ops.render.render(write_still=True); f12=np.asarray(Image.open(p+'_f12.png').convert('RGB'),np.float32)
    I.media_type='MULTI_LAYER_IMAGE'; I.color_depth='32'; r=bpy.data.images['Render Result']; r.save_render(p+'.exr'); c=o.data; json.dump(dict(M=[list(q) for q in o.matrix_world],lens=c.lens,sx=c.shift_x,sy=c.shift_y,ev=o['ev'],haze=o['haze']),open(p+'.json','w')); grade.grade(p); g=np.asarray(Image.open(p+'.png').convert('RGB'),np.float32); d=np.abs(f12-g); print(f'{o.name}: mean diff {d.mean():.2f}/255  p99 {np.percentile(d,99):.0f}  max {d.max():.0f}  bias {(f12-g).mean((0,1)).round(2)}  {time.time()-t:.0f}s',flush=True)
if __name__=='__main__':
    f,out,w,h,spp=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]); bpy.ops.wm.open_mainfile(filepath=f); s=bpy.context.scene; os.makedirs(out,exist_ok=True); s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.cycles.samples=w,h,100,spp
    for n in sys.argv[6].split(','): check(s,next(o for o in bpy.data.objects if o.type=='CAMERA' and o.name.startswith(n)),out)
