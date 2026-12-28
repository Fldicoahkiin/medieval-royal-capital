"""The file to hand over: original textures packed, the finishing as compositor nodes, still cameras, and the film's camera moves on the timeline.
package_blend.py in.blend out.blend [split]     split: textures and heavy meshes stay outside, for git"""
import bpy,sys,os,tempfile,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image; from mathutils import Matrix
import env,views,compose,film; TMP=tempfile.mkdtemp(); LOOK='AgX - Medium High Contrast'
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); s=bpy.context.scene; SPLIT='split' in sys.argv; WHERE={}; mx=10**6
for m in bpy.data.meshes: m.use_fake_user=False if m.users<=1 else m.use_fake_user
bpy.data.orphans_purge(do_recursive=True)
for i in bpy.data.images:
    if i.source!='FILE': continue
    src=bpy.path.abspath(i.filepath)
    if not src.endswith('.hdr'):
        im=Image.open(src)
        if max(im.size)>mx: k=mx/max(im.size); im=im.resize((max(1,round(im.width*k)),max(1,round(im.height*k))),Image.LANCZOS); o=f'{TMP}/{os.path.basename(src)}'; im.save(o,quality=92); i.filepath=o; i.reload()
    if SPLIT:
        import shutil; sub=next((d for d in ('tex','hdri','made') if f'/assets/{d}/' in src),'props'); rel=f'assets/{sub}/{os.path.basename(src)}'; dst=os.path.join(os.path.dirname(os.path.abspath(sys.argv[2])),rel); os.makedirs(os.path.dirname(dst),exist_ok=True); WHERE[i.name]=rel
        if os.path.exists(dst) and os.path.getsize(dst)!=os.path.getsize(src): raise SystemExit('two textures share a name: '+rel)
        shutil.copy2(src,dst)
    else: i.pack()
env.settings(1920,1080,64,0.,look=LOOK); views.sync(); compose.setup(s,LOOK); compose.manage(s,LOOK); s.cycles.preview_samples=16; s.cycles.use_preview_denoising=True
# ---- the film, in a scene of its own that shares every object: timeline markers there would otherwise take over the still cameras here
# one camera per shot, a key on every frame, markers that switch between them
s.name='静帧'; F=s.copy(); F.name='影片'; F.view_settings.driver_remove('exposure') if F.animation_data else None; col=bpy.data.collections.new('Film cameras'); F.collection.children.link(col); F.render.fps=24; f0=1; NAME=dict(A='河湾远景',B='石桥',C='集市街',D='大教堂广场',E='大教堂中殿',G='御道',H='王宫内庭',F='王家礼拜堂',I='王宫大厅',J='俯瞰全城',K='码头',L='石阶巷',M='上城小巷',N='桥下',O='王后堡',P='河堡',Q='玫瑰窗',R='宴会',S='鱼市',T='唱诗席',V='建造全景',W='大教堂剖切',X='黄昏到入夜',a='教堂立面',b='飞扶壁与窗',c='招牌',d='城墙',e='餐桌',g='礼拜堂拱顶',h='屋顶',i='王宫屋顶')
for n,sec,_,_,_ in film.DEMO:
    if n not in film.SHOTS: continue
    q=n[0]; S=film.SHOTS[n]; N=int(round(sec*24)); c=bpy.data.cameras.new('Film_'+q); c.lens=S[2]; c.clip_end=30000; o=bpy.data.objects.new(f'Film_{q}_{NAME[q]}',c); col.objects.link(o); o['ev']=float(S[3]); o['haze']=float(S[4]); e=None
    for i in range(N):
        M,_,sy=film.dcam(n,i/(N-1)); M=Matrix(M.tolist()); e=M.to_euler('XYZ',e) if e else M.to_euler('XYZ'); o.location=M.translation; o.rotation_euler=e; c.shift_y=sy; o.keyframe_insert('location',frame=f0+i); o.keyframe_insert('rotation_euler',frame=f0+i); c.keyframe_insert('shift_y',frame=f0+i)
    if q=='W':
        for i in range(N): t=i/(N-1); u=min(max((t-.10)/.70,0),1); u=.55*u*u*(3-2*u)+.45*u; c.clip_start=58.+34.2*u; c.keyframe_insert('clip_start',frame=f0+i)      # the cut through the cathedral is only the near clipping plane moving in
    k=F.timeline_markers.new(NAME[q],frame=f0); k.camera=o; f0+=N
F.frame_start,F.frame_end=1,f0-1; F.camera=F.timeline_markers[0].camera; compose.setup(F,LOOK); compose.manage(F,LOOK)
# ---- people who would stand in the lens step out of that camera's picture, as they did for the stills and the film
near=[o for o in bpy.data.objects if o.type=='CAMERA' and not o.name.startswith('Film_')]; bpy.context.view_layer.update(); k=0
for o in [o for o in bpy.data.objects if o.type=='MESH' and o.data.name.startswith('Person')]:
    if min((o.matrix_world.translation-c.matrix_world.translation).length for c in near)<4.5:
        d=o.driver_add('hide_render').driver; d.type='SCRIPTED'; p=o.matrix_world.translation
        for a,i in zip('xyz',range(3)): v=d.variables.new(); v.name=a; v.type='SINGLE_PROP'; v.targets[0].id_type='SCENE'; v.targets[0].id=s; v.targets[0].data_path=f'camera.location[{i}]'
        d.expression=f'(x-{p.x:.3f})*(x-{p.x:.3f})+(y-{p.y:.3f})*(y-{p.y:.3f})+(z-{p.z:.3f})*(z-{p.z:.3f})<20.25'.replace('--','+'); k+=1
s.camera=next(o for o in near if o.name.startswith('01')); t=bpy.data.texts.new('使用说明'); t.write(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'src','blend_notes.txt'),encoding='utf8').read())
if SPLIT:                                                                 # a folder for git: textures beside the file, heavy meshes in linked libraries, nothing over GitHub's 100 MB
    out=os.path.dirname(os.path.abspath(sys.argv[2])); os.makedirs(out+'/library',exist_ok=True); us={}
    for o in bpy.data.objects:
        if o.type=='MESH': us.setdefault(o.data,set()).add(o.users_collection[0].name if o.users_collection else '')
    G={'landmarks':{m for m,c in us.items() if c&{'Landmarks'}},'nature':{m for m,c in us.items() if c<={'Nature'}},'people_props':{m for m,c in us.items() if c<={'Props'}},'houses':{m for m,c in us.items() if m.name.startswith('House')}}
    for g,ms in G.items():
        for i in bpy.data.images:
            if i.source=='FILE': i.filepath='//../'+WHERE[i.name]
        names=sorted(m.name for m in ms); p=f'{out}/library/{g}.blend'; bpy.data.libraries.write(p,set(ms),path_remap='NONE',compress=True); print(g,len(names),round(os.path.getsize(p)/1e6,1),'MB',flush=True)
        with bpy.data.libraries.load(p,link=True) as (x,y): y.meshes=list(names)
        for n,l in zip(names,y.meshes): m=next(q for q in ms if q.name==n); m.user_remap(l); 
        bpy.data.batch_remove(list(ms)); lib=next(l for l in bpy.data.libraries if l.filepath.endswith(g+'.blend')); lib.filepath=f'//library/{g}.blend'
    for i in bpy.data.images:
        if i.source=='FILE' and not i.library: i.filepath='//'+WHERE[i.name]
    bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[2]),compress=True,relative_remap=not SPLIT); print('saved',round(os.path.getsize(sys.argv[2])/1e6,1),'MB; objects',len(bpy.data.objects),'meshes',len(bpy.data.meshes),'images',len(bpy.data.images),'film frames',f0-1,'people with a lens driver',k)
