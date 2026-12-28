"""The moving people of the film: real walk cycles on collision-free paths, rendered as an alpha layer that the city occludes.
walkers.py blend outdir w h spp shots [frames]"""
import sys,os,json,math,time,base64,gzip; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,film
FPS=24; NPH=24; SPEED=1.08; CYCLE=1.04; EXTRA=dict(B=5,C=12,D=12,E=5,G=10,H=6,K=5,L=6,M=6,S=12,N=5); DEMO='demo' in sys.argv; CAM=film.dcam if DEMO else film.camera; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Map:
    def __init__(s):
        j=json.load(open(ROOT+'/assets/walk/city.json'))['walk']; s.x0,s.y0,s.cs,nx,ny=j['x0'],j['y0'],j['cs'],j['nx'],j['ny']; N=nx*ny; w=np.frombuffer(gzip.decompress(base64.b64decode(''.join(json.load(open(ROOT+'/assets/walk/walk.json'))))),np.uint8); un=lambda o:(np.cumsum((w[o:o+N].astype(np.int64)+(w[o+N:o+2*N].astype(np.int64)<<8)).reshape(ny,nx),1)&65535)/20.-10; s.h=[un(0),un(2*N)]; b=(N+7)//8; s.b=[np.unpackbits(w[4*N+i*b:4*N+(i+1)*b])[:N].reshape(ny,nx).astype(bool) for i in(0,1)]; s.nx,s.ny=nx,ny
    def foot(s,x,y,z,step=.45):
        i,j=int((x-s.x0)/s.cs),int((y-s.y0)/s.cs)
        if not(0<i<s.nx-1 and 0<j<s.ny-1): return None
        for l in(1,0):
            if not s.b[l][j,i] and abs(s.h[l][j,i]-z)<=step: return float(s.h[l][j,i])
    def clear(s,x,y,r=1):                                                       # a person stood here in the still: that spot is free again
        i,j=int((x-s.x0)/s.cs),int((y-s.y0)/s.cs)
        for l in(0,1):
            w=s.b[l][j-r:j+r+1,i-r:i+r+1]
            if w.size and (~s.b[l][j-3:j+4,i-3:i+4]).mean()>.45: s.h[l][j-r:j+r+1,i-r:i+r+1]=np.where(w,np.median(s.h[l][j-3:j+4,i-3:i+4][~s.b[l][j-3:j+4,i-3:i+4]]),s.h[l][j-r:j+r+1,i-r:i+r+1]); w[:]=False
def walkpath(mp,p,z,h,L,f):
    """points every .2 m along heading h, None if anything is in the way"""
    d=np.array([math.cos(h),math.sin(h)]); n=np.array([-d[1],d[0]]); a=np.array(p[:2])-d*L*f; out=[]; z0=None
    for dz in(0,.4,-.4,.9,-.9,1.4,-1.4,2.,-2.):
        z0=mp.foot(a[0],a[1],z+dz,.3)
        if z0 is not None: break
    if z0 is None: return None
    for s in np.arange(0,L+.1,.2):
        q=a+d*s; z1=mp.foot(q[0],q[1],z0,.36)
        if z1 is None or any(mp.foot(*(q+n*o),z1,.6) is None for o in(-.42,.42)): return None
        z0=z1; out.append((q[0],q[1],z1))
    o=np.array(out); k=np.ones(5)/5; o[:,2]=np.convolve(np.pad(o[:,2],2,mode='edge'),k,'valid'); return o
def plan_shot(n,mp,people,seed,ray):
    r=np.random.default_rng(seed); S=film.SHOTS[n]; sec=film.CUT[n][0] if DEMO else S[0]; N=int(round(sec*FPS)); L=SPEED*sec; cams=[CAM(n,u) for u in np.linspace(0,1,24)]; cp=np.array([c[0][:3,3] for c in cams]); f=S[2]/36
    def seen(q,m=.12):
        k=0
        for c in cams[::4]:
            v=(np.array(q)+(0,0,1)-c[0][:3,3])@c[0][:3,:3]
            if v[2]<-3 and abs(v[0]/-v[2]*f)<.5+m and abs(v[1]/-v[2]*f-c[2])<.28+m: k+=1
        return k
    cand=[(tuple(p),k) for p,k in people if np.min(np.linalg.norm(cp-p,axis=1))<75 and seen(p)]; r.shuffle(cand); kinds=['man','man','man','woman','woman','cloak','monk'] if n[0]!='E' else ['woman','man','monk','cloak']
    tries=0; ex=[]
    while len(ex)<EXTRA.get(n[0],0) and tries<2500:                              # a few more passers-by where the shot looks
        tries+=1; c=cams[int(r.integers(24))]; dist=r.uniform(7,48); v=np.array([r.uniform(-.42,.42)/f,0,-1.]); q=c[0][:3,3]+(c[0][:3,:3]@v)*dist; z=None
        for zz in np.arange(q[2]+3,q[2]-9,-.4):
            z=mp.foot(q[0],q[1],zz,.25)
            if z is not None: break
        if z is not None and seen((q[0],q[1],z),0.) and ray(c[0][:3,3],(q[0],q[1],z+1.2)): ex.append(((q[0],q[1],z),kinds[int(r.integers(len(kinds)))]))
    W=[]; view=math.atan2(*(cams[12][0][:3,2]*-1)[[1,0]])
    for (p,k) in list(cand)+ex:
        best=None
        for h in r.permutation(np.arange(24))*2*math.pi/24:
            for fr in(.5,.15,.85):
                o=walkpath(mp,p,p[2],h,L,fr)
                if o is None: continue
                T=np.linspace(0,1,24); q=np.stack([np.interp(T,np.linspace(0,1,len(o)),o[:,i]) for i in range(3)],1)
                if np.min(np.linalg.norm(q[:,:2]-cp[:,:2],axis=1))<2.6 or any(np.min(np.linalg.norm(q-w['q'],axis=1))<1.0 for w in W): continue
                sc=.75*abs(math.cos(h-view))+.25*r.random()+.04*sum(seen(x) for x in q[::8])
                if best is None or sc>best[0]: best=(sc,h,o,q)
        if best and best[0]>.55: W.append(dict(kind=k,h=float(best[1]),o=best[2],q=best[3],ph=float(r.random()),sd=int(r.integers(4))))
        if len(W)>=26: break
    return W,N
if __name__=='__main__':
    import bpy,env,bl,people,mats; from mathutils import Matrix,Vector
    blend,out,w,h,spp=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]); bpy.ops.wm.open_mainfile(filepath=blend); s=bpy.context.scene; env.settings(w,h,spp,0,thr=.06); s.render.film_transparent=True; I=s.render.image_settings; I.file_format='OPEN_EXR'; I.color_mode='RGBA'; I.color_depth='16'; I.exr_codec='ZIP'; s.cycles.max_bounces=5; s.cycles.diffuse_bounces=2
    mp=Map(); PP=[]; dg=bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o.type=='MESH' and '_walk_' in o.data.name and o.data.name.startswith('Person'): PP.append((np.array(o.location),o.data.name.split('_')[1])); o.hide_render=True; o.hide_viewport=True; mp.clear(o.location.x,o.location.y)
        elif o.type=='MESH' and o.data.name.startswith(('Smoke','Bird')): o.hide_render=True; o.hide_viewport=True
    print('walkers in the city',len(PP),flush=True); M={m.name:m for m in bpy.data.materials}; ME={}
    def body(k,sd,ph):
        sd%={'man':4,'woman':3,'cloak':2,'monk':1}[k]; key=(k,sd,ph)
        if key not in ME: ME[key]=bl.to_mesh(people.person(5000+{'man':0,'woman':10,'cloak':20,'monk':30}[k]+sd,k,'walk',phase=ph/NPH),f'W_{k}_{sd}_{ph}',M)
        return ME[key]
    LIB=ROOT+'/build/walkbodies.blend'; ALL=[(k,i,p) for k,n_ in(('man',4),('woman',3),('cloak',2),('monk',1)) for i in range(n_) for p in range(NPH)]
    if not os.path.exists(LIB): bpy.data.libraries.write(LIB,{body(*q) for q in ALL},fake_user=True)
    else:
        with bpy.data.libraries.load(LIB) as (a,b): b.meshes=[m for m in a.meshes if m.startswith('W_')]
        for m in b.meshes:
            _,k,i,p_=m.name.split('.')[0].split('_'); ME[(k,int(i),int(p_))]=m
            for q in range(len(m.materials)): m.materials[q]=M.get(m.materials[q].name.split('.')[0],m.materials[q])
    c=bpy.data.cameras.new('film'); c.clip_end=30000; co=bpy.data.objects.new('film',c); s.collection.objects.link(co); s.camera=co; sun=Vector((-.80,-.42,.40)).normalized(); cat=bpy.data.collections.new('walkers'); s.collection.children.link(cat); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o.type=='MESH': o.is_holdout=True
    for sh in sys.argv[6].split(','):
        def ray(a,b): a,b=Vector(a),Vector(b); d=b-a; return not s.ray_cast(dg,a,d.normalized(),distance=d.length-.5)[0]
        n=next(k for k in film.SHOTS if k.startswith(sh)); W,N=plan_shot(n,mp,PP,ord(sh),ray); D=f'{out}/{n}'; os.makedirs(D,exist_ok=True); t=time.time()
        for a in W:                                                          # sunlit along the path? (sampled every metre and a half)
            q=a['o'][::7]; a['sun']=[0. if n[0]=='E' or s.ray_cast(dg,Vector((*p[:2],p[2]+.25)),sun,distance=400.)[0] else 1. for p in q]
        log=[]
        def at(a,i):
            u=i/(N-1); o=a['o']; g=u*(len(o)-1); k=min(int(g),len(o)-2); p=o[k]+(o[k+1]-o[k])*(g-k); return p,float(np.interp(u,np.linspace(0,1,len(a['sun'])),a['sun']))
        for i in range(N): log.append([[*(round(float(v),3) for v in at(a,i)[0]),round(a['h'],3),round(at(a,i)[1],2)] for a in W])
        json.dump(log,open(D+'/walkers.json','w')); print(n,'walkers',len(W),'frames',N,'plan',round(time.time()-t,1),flush=True)
        keep=np.array([a['q'][::6,:2] for a in W]).reshape(-1,2); gone=[]       # only what stands near the walkers matters for hiding and lighting them
        for o in bpy.data.objects:
            if o.type!='MESH' or o.name.startswith('walker'): continue
            bb=np.array([o.matrix_world@Vector(v) for v in o.bound_box]); ce,rad=(bb.min(0)+bb.max(0))/2,np.linalg.norm((bb.max(0)-bb.min(0))[:2])/2; far=np.min(np.linalg.norm(keep-ce[:2],axis=1))-rad      # landmarks are modelled in place, so their origin says nothing
            if o.hide_render or (far>45 and rad<40): gone.append(o)
        bpy.data.batch_remove(gone); bpy.data.orphans_purge(do_recursive=True) if False else None; print('kept',len(bpy.data.objects),'removed',len(gone),flush=True); ls=[o for o in bpy.data.objects if o.type=='LIGHT']; print('lights',len(ls))
        obs=[]
        for j,a in enumerate(W): o=bpy.data.objects.new(f'walker{j}',body(a['kind'],a['sd'],0)); cat.objects.link(o); obs.append(o)
        fr=range(N) if len(sys.argv)<8 or DEMO else [int(x) for x in sys.argv[7].split(',')]
        for i in fr:
            p=f'{D}/{i:04d}.exr'
            if os.path.exists(p) and (len(sys.argv)<8 or DEMO): continue
            t=time.time(); Mx,l,sy=CAM(n,i/(N-1)); co.matrix_world=Matrix(Mx.tolist()); c.lens=l; c.shift_y=sy; bb=[1,1,0,0]
            for o,a in zip(obs,W):
                q=at(a,i)[0]; ph=int(((i/FPS/CYCLE+a['ph'])%1)*NPH)%NPH; o.data=body(a['kind'],a['sd'],ph); o.location=q; o.rotation_euler=(0,0,a['h']+math.pi/2)
                for dz in(-.1,2.):
                    for dx in(-.7,.7):
                        v=(np.array([q[0]+dx*Mx[0,0],q[1]+dx*Mx[1,0],q[2]+dz])-Mx[:3,3])@Mx[:3,:3]
                        if v[2]<-.3: X,Y=v[0]/-v[2]*l/36+.5,(v[1]/-v[2]*l/36-sy)*w/h+.5; bb=[min(bb[0],X),min(bb[1],Y),max(bb[2],X),max(bb[3],Y)]
            b=[float(np.clip(v,0,1)) for v in bb]
            if b[2]-b[0]<.002 or b[3]-b[1]<.002: b=[0,0,.01,.01]
            s.render.use_border=True; s.render.use_crop_to_border=False; s.render.border_min_x,s.render.border_min_y,s.render.border_max_x,s.render.border_max_y=b; s.render.filepath=p; bpy.ops.render.render(write_still=True); print(n,i,round(time.time()-t,1),flush=True)
        for o in obs: bpy.data.objects.remove(o)
