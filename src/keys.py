"""Key frames for the 4K demonstration.  keys.py blend outdir w h spp shots [mode] [every]   (shots: comma list of first letters)"""
import sys,os,time,json,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,env,film; from mathutils import Matrix
def start(f,w,h,spp,thr=.06):
    bpy.ops.wm.open_mainfile(filepath=f); s=bpy.context.scene; env.settings(w,h,spp,0,look='AgX - Medium High Contrast',thr=thr); s.view_layers[0].use_pass_z=True; I=s.render.image_settings; I.media_type='MULTI_LAYER_IMAGE'; I.file_format='OPEN_EXR_MULTILAYER'; I.color_depth='16'; I.exr_codec='ZIPS' if False else 'ZIP'; s.cycles.denoising_quality='BALANCED'; s.cycles.denoising_prefilter='FAST'; s.view_layers[0].cycles.denoising_store_passes=False; s.render.use_compositing=False; s.timeline_markers.clear()
    c=bpy.data.cameras.new('film'); c.clip_end=30000; o=bpy.data.objects.new('film',c); s.collection.objects.link(o); s.camera=o; return s,o,c
def clear(n,far,ppl):
    """people out of the lens, and whatever moves out of the key frames"""
    tr=np.array([film.camera(n,u)[0][:3,3] for u in np.linspace(0,1,60)])
    for q in bpy.data.objects:
        if q.type=='MESH' and q.data.name.startswith(('Smoke','Bird')): q.hide_render=True
    for q,p in ppl: q.hide_render=(not far and '_walk_' in q.data.name) or bool(np.min(np.linalg.norm(tr[:,:2]-p[:2],axis=1))<(1.25 if n[0] in 'IRe' else 2.4) and np.min(np.abs(tr[:,2]-p[2]))<6)
CLOSE='IRe'
if __name__=='__main__':
    a=sys.argv; w,h,spp=map(int,a[3:6]); s,o,c=start(a[1],w,h,spp); ppl=[(q,np.array(q.matrix_world.translation)) for q in bpy.data.objects if q.type=='MESH' and q.data.name.startswith('Person')]; every=int(a[7]) if len(a)>7 else 1
    for n in a[6].split(','):
        n=next(k for k in film.SHOTS if k.startswith(n)); S=film.SHOTS[n]; demo=len(a)>8 and a[8]=='demo'; K=film.CUT[n][1] if demo else S[1]; s.cycles.samples=spp+(1 if S[4]==0 else 0); D=f'{a[2]}/{n}'; os.makedirs(D,exist_ok=True); clear(n,n[0] in 'AJOPhb',ppl)
        for k in (range(K) if every==1 else sorted({0,K//2,K-1})):
            p=f'{D}/k{k:03d}'
            if os.path.exists(p+'.json'): continue
            t=time.time(); M,l,sy=(film.dcam if demo else film.camera)(n,k/(K-1)); o.matrix_world=Matrix(M.tolist()); c.lens=l; c.shift_y=sy; s.render.filepath=p+'.exr'; bpy.ops.render.render(write_still=True); json.dump(dict(M=M.tolist(),lens=l,sx=0.,sy=sy,ev=S[3],haze=S[4]),open(p+'.json','w')); print(n,k,round(time.time()-t,1),flush=True)
