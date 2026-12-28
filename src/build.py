"""Assemble the whole city and save build/flacier.blend"""
import sys,time,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,math
from collections import defaultdict
import plan,mats,houses,bl,env,dem,landmarks
from geo import *
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T0=time.time()
def log(*a): print(f'[{time.time()-T0:6.1f}s]',*a,flush=True)
PAL=np.array([(.80,.66,.44),(.72,.54,.34),(.86,.82,.72),(.62,.40,.28),(.58,.56,.50),(.82,.74,.56),(.50,.34,.25),(.78,.70,.60),(.66,.60,.44)])
def grid_mesh(name,x,y,h,M,attrs=None,mask=None,mat='terrain'):
    ny,nx=h.shape; X,Y=np.meshgrid(x,y); co=np.stack([X,Y,h],-1).reshape(-1,3); i=np.arange(nx*ny).reshape(ny,nx); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1)
    if mask is not None: q=q[mask]
    q=q.reshape(-1,4); used=np.unique(q); mp=np.full(nx*ny,-1); mp[used]=np.arange(len(used)); co=co[used]; q=mp[q]
    me=bpy.data.meshes.new(name); me.vertices.add(len(co)); me.vertices.foreach_set('co',co.astype('f').ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index',q.astype('i').ravel()); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype='i')); me.polygons.foreach_set('use_smooth',np.ones(len(q),bool)); me.materials.append(M[mat]); me.update(calc_edges=True)
    if attrs is not None: a=me.attributes.new('gm','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',attrs.reshape(-1,3)[used].astype('f').ravel())
    return me
def wide_height(x,y):
    h=plan.height(x,y); r=np.hypot(x,y); w=plan.ss(650,2300,r); d=dem.rel(x,y); sd=np.abs(plan.river_sd(x,y)); val=6+np.maximum(d,-4+0*d)*plan.ss(40,1500,sd)+plan._fbm(x,y,9,4,1/600.)*8*plan.ss(100,700,sd); val=np.where(sd<plan.RHALF,h,np.maximum(val,4.)); return h*(1-w)+val*w
def terrain(M,col):
    x=np.arange(-620,621,2.); X,Y=np.meshgrid(x,x); h=np.vstack([wide_height(X[i:i+60],Y[i:i+60]) for i in range(0,len(x),60)]); from shapely import contains_xy
    urb=contains_xy(plan.CITY.buffer(2),X.ravel(),Y.ravel()).reshape(X.shape).astype(float)*.62; ns=plan.street_near(X,Y).reshape(X.shape); urb=np.maximum(urb,(1-plan.ss(2,9,ns))*.85); 
    sd=plan.river_sd(X,Y); bank=(sd>plan.RHALF-2)&(sd<plan.RHALF+19)&(np.abs(X)<370); urb=np.where(bank,np.maximum(urb,.40),urb); sb=(sd<-plan.RHALF+2)&(sd>-plan.RHALF-9)&(np.abs(X)<330); urb=np.where(sb,np.maximum(urb,.44),urb)
    crag=contains_xy(plan.Polygon(plan.CASTLE_OUT).buffer(34),X.ravel(),Y.ravel()).reshape(X.shape); urb=np.where(crag,np.minimum(urb,.25),urb); a=np.stack([urb,ns,0*ns],-1)
    bl.obj(grid_mesh('Terrain',x,x,h,M,a),'Terrain',col); log('terrain near')
    x=np.arange(-2600,2601,12.); X,Y=np.meshgrid(x,x); h=np.vstack([wide_height(X[i:i+40],Y[i:i+40]) for i in range(0,len(x),40)]); c=(np.abs((X[:-1,:-1]+6))<606)&(np.abs(Y[:-1,:-1]+6)<606); bl.obj(grid_mesh('TerrainMid',x,x,h-.15,M,np.stack([0*h]*3,-1),~c),'TerrainMid',col)
    x=np.arange(-21000,21001,90.); X,Y=np.meshgrid(x,x); h=np.vstack([wide_height(X[i:i+60],Y[i:i+60]) for i in range(0,len(x),60)]); c=(np.abs((X[:-1,:-1]+45))<2520)&(np.abs(Y[:-1,:-1]+45)<2520); bl.obj(grid_mesh('TerrainFar',x,x,h-.6,M,np.stack([0*h]*3,-1),~c,'farland'),'TerrainFar',col); log('terrain far')
    R=plan.RIVER; t=np.gradient(R,axis=0); n=np.stack([-t[:,1],t[:,0]],1); n/=np.linalg.norm(n,axis=1)[:,None]; m=Mesh()
    for i in range(0,len(R)-3,3): a,b=R[i],R[i+3]; na,nb=n[i],n[i+3]; q=[a-na*42,b-nb*42,b+nb*42,a+na*42]; m.poly([V(p[0],p[1],plan.WATER) for p in q],'water',uv=[tuple(p) for p in q])
    bl.obj(bl.to_mesh(m,'River',M),'River',col)
def quay(M,col):
    """dressed-stone river embankment with coping, stairs and mooring posts"""
    R=plan.RIVER; t=np.gradient(R[:,:2],axis=0); n=np.stack([-t[:,1],t[:,0]],1); n/=np.linalg.norm(n,axis=1)[:,None]; k=(R[:,0]>-366)&(R[:,0]<362)&(np.abs(R[:,1])<400); P=R[k][:,:2]; n=n[k]; Q=lambda d:P+n*(plan.RHALF+d); z=plan.QZ; m=Mesh(55); m.zg=0; m.top=z; L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; r=m.r
    a,b,c,e=Q(.6),Q(1.15),Q(6.5),Q(13.2); nx=len(P)
    for i in range(nx-1):
        f=flat(a[i],a[i+1]); u0,u1=L[i],L[i+1]; w=lambda zz:(zz+.25,z-zz,.1); m.poly([V(*a[i],-4),V(*a[i+1],-4),V(*a[i+1],z-.3),V(*a[i],z-.3)],'keep',uv=[(u0,-4),(u1,-4),(u1,z-.3),(u0,z-.3)],wx=[w(-1.),w(-1.),w(z-.3),w(z-.3)])
        o=n[i]*-.10; o2=n[i+1]*-.10; q=[V(*(a[i]+o),z+.04),V(*(a[i+1]+o2),z+.04),V(*b[i+1],z+.04),V(*b[i],z+.04)]; m.poly(q,'ashlar',wx=[(5,0,.1)]*4); m.poly([q[0]-V(0,0,.34),q[1]-V(0,0,.34),q[1],q[0]],'ashlar',wx=[(2,.2,.1)]*4)
        for p0,p1,j in((b,c,0),(c,e,1)):
            q=[V(*p0[i],z),V(*p0[i+1],z),V(*p1[i+1],z+.05*j),V(*p1[i],z+.05*j)]; v0,v1=(1.15,6.5) if j==0 else (6.5,13.2); m.poly(q,'cobble',uv=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)],wx=[(0,9,.3 if j==0 else 0)]*2+[(0,9,0 if j==0 else 1)]*2,smooth=True)
        if i%3==0: g=Q(1.6)[i]; m.obox((g[0],g[1],z-.2),(g[0]+r.normal(0,.04),g[1]+r.normal(0,.04),z+.85),.24,.24,'timber')
    for i in range(6,nx-6,17):                                           # watermen's stairs
        d=norm(P[i+1]-P[i]); o=a[i]-n[i]*.05
        for s in range(13): zt=z-.2*(s+1); c0=o+d*(s*.32); c1=c0+d*.34; q=[V(*c0,zt),V(*(c0-n[i]*1.25),zt),V(*(c1-n[i]*1.25),zt),V(*c1,zt)]; m.poly(q[::-1],'stairstone',wx=[(.4,.1,.5)]*4); m.poly([q[1],q[2],q[2]-V(0,0,3.5),q[1]-V(0,0,3.5)],'keep',wx=[(.5,.5,.1)]*4); m.poly([q[2],q[3],q[3]-V(0,0,.22),q[2]-V(0,0,.22)],'stairstone',wx=[(.4,.1,.5)]*4)
    if M is None: return m
    bl.obj(bl.to_mesh(m,'Quay',M),'Quay',col)
def streets(M,col):
    m=Mesh(77); r=m.r
    for k,(name,s) in enumerate(plan.STREET.items()):
        p=s['p']; w=s['w']/2; t=np.gradient(p[:,:2],axis=0); n=np.stack([-t[:,1],t[:,0]],1); n/=np.linalg.norm(n,axis=1)[:,None]; off=.004*(k%6); L=np.r_[0,np.cumsum(np.hypot(*np.diff(p[:,:2],axis=0).T))]; ext=.55
        if s['stairs']:
            z=p[:,2]; up=1 if z[-1]>z[0] else -1; lv=z[0]; i0=0; u=0
            def step(i,j,z0,z1,m=m):
                a,b=p[i,:2],p[j,:2]; na,nb=n[i]*(w+ext),n[j]*(w+ext); q=[V(*(a-na),z1),V(*(b-nb),z1),V(*(b+nb),z1),V(*(a+na),z1)]; jt=r.normal(0,.008,4); q=[c+V(0,0,d) for c,d in zip(q,jt)]; uvs=[(L[i],-w),(L[j],-w),(L[j],w),(L[i],w)]; m.poly(q,'stairstone',uv=uvs,wx=[(0,9,.8)]*2+[(0,9,.8)]*2)
                e,f_=(q[0],q[3]) if up>0 else (q[2],q[1]); m.poly([f_,e,e-V(0,0,.24),f_-V(0,0,.24)],'stairstone',wx=[(.1,.05,.5)]*4)
            # fine resample
            S=np.arange(0,L[-1],.1); zz=np.interp(S,L,z); idx=[0]
            for q in range(1,len(S)):
                if abs(zz[q]-zz[idx[-1]])>=.165 or S[q]-S[idx[-1]]>2.4: idx.append(q)
            idx.append(len(S)-1); px,py=np.interp(S,L,p[:,0]),np.interp(S,L,p[:,1]); nx,ny=np.interp(S,L,n[:,0]),np.interp(S,L,n[:,1]); p0,n0,L0=p,n,L; p=np.stack([px,py,zz],1); n=np.stack([nx,ny],1); L=S
            yl=plan.yields(name,px,py)
            for a,b in zip(idx[:-1],idx[1:]):
                if not yl[(a+b)//2]: step(a,b,0,max(zz[a],zz[b])+off)
            p,n,L=p0,n0,L0; continue
        mt='flag' if name in('high','choir') else 'dirt' if name in('road_s','suburb','suburb_e') else 'cobble'; X=[-1,-.72,-.38,0,.38,.72,1]; dz=[.10,.05,.0,-.055,.0,.05,.10] if mt!='dirt' else [0,.03,-.05,.03,-.05,.03,0]
        jit=r.normal(0,.012,(len(p),len(X)))
        from shapely import contains_xy as cx_; sk=(p[:,0]<-121)*(name=='castle_rd')|cx_(plan.FISH.buffer(1.),p[:,0],p[:,1])|cx_(plan.SQUARE.buffer(1.),p[:,0],p[:,1])|plan.yields(name,p[:,0],p[:,1])
        for i in range(len(p)-1):
            if sk[i] and sk[i+1]: continue
            for j in range(len(X)-1):
                q=[]; uv=[]; ww=[]
                for a,b in((i,j),(i+1,j),(i+1,j+1),(i,j+1)): c=p[a,:2]+n[a]*X[b]*(w+(ext if abs(X[b])==1 else 0)); q.append(V(c[0],c[1],p[a,2]+dz[b]+off+jit[a,b])); uv.append((L[a],X[b]*w)); ww.append((0,9,abs(X[b])**3))
                m.poly([q[0],q[1],q[2],q[3]],mt,uv=uv,wx=ww,smooth=True)
                if j==0: m.poly([q[0]-V(0,0,.5),q[1]-V(0,0,.5),q[1],q[0]],mt)
                if j==len(X)-2: m.poly([q[2]-V(0,0,.5),q[3]-V(0,0,.5),q[3],q[2]],mt)
    hh=lambda a,b:plan.height(np.array([a]),np.array([b]),street=False)[0]+.02
    rooms=plan.unary_union([p for p,_ in plan.ROOMS.values()]); rooms_=rooms.buffer(-.05)
    def sheet(poly,z,mt,st=2.):
        poly=poly.difference(rooms_)
        from shapely.geometry import box as B; x0,y0,x1,y1=poly.bounds; from shapely import prepare
        for x in np.arange(x0,x1,st):
            for y in np.arange(y0,y1,st):
                c=poly.intersection(B(x,y,x+st,y+st))
                for c in (getattr(c,'geoms',[c]) if not c.is_empty else []):
                  if c.geom_type!='Polygon': continue
                  q=list(c.exterior.coords)[:-1]
                  if not c.exterior.is_ccw: q=q[::-1]
                  m.poly([V(a,b,(z if z is not None else float(hh(a,b)))+.05*math.sin(a*.35)*math.sin(b*.3)) for a,b in q],mt,uv=q,wx=[(0,9,.15)]*len(q),smooth=True)
    sheet(plan.SQUARE.buffer(3),None,'flag'); sheet(plan.FISH.buffer(3),None,'cobble'); sheet(plan.box(58,54,184,119).difference(plan.LineString(plan.STREET['market']['p'][:,:2]).buffer(4.8)).difference(plan.LineString(plan.STREET['choir']['p'][:,:2]).buffer(2.8)),45.9,'flag',4.); sheet(plan.Polygon(plan.CASTLE_OUT).difference(plan.LineString(plan.STREET['castle_rd']['p'][:46,:2]).buffer(3.4,cap_style='flat')),67.03,'cobble',3.); sheet(plan.Polygon(plan.INNER),74.06,'flag',3.); sheet(plan.Polygon(plan.QC_OUT),48.06,'flag',4.); sheet(plan.Polygon(plan.RF_OUT),11.06,'cobble',4.)
    a=plan.STREET['north']['p'][-1]; b=V(259,213); t_=norm(b-a[:2]); n_=V(-t_[1],t_[0])*1.9; m.poly([V(*(a[:2]-t_-n_),48.0),V(*(b-n_),48.1),V(*(b+n_),48.1),V(*(a[:2]-t_+n_),48.0)],'cobble',uv=[(0,0),(22,0),(22,3.8),(0,3.8)],wx=[(0,9,.3)]*4)
    # ramp from the gatehouse up through the outer ward, then the ward stair
    for i in range(42):
        z=67.06+(i+1)*.165; x=-140.5-i*.42; m.box((x-.44,131.4,66),(x,140.6,z),'stairstone',skip='d')
    if M is None: return m
    bl.obj(bl.to_mesh(m,'Streets',M),'Streets',col); log('streets',len(m.n))
def place_houses(M,col,lots):
    cat=houses.catalogue(); by=defaultdict(list); me=[]
    for i,(c,w,m) in enumerate(cat): me.append(bl.to_mesh(m,f'House_{c}_{m.info["kind"]}_{i:03d}',M)); by[c].append(i)
    log('house stock',len(cat)); r=np.random.default_rng(21); last=[]; rec=[]
    for k,L in enumerate(lots):
        c='back' if (L['street']=='back' or L['d']<9.2) else 'out' if L['out'] else 'rich' if r.random()<L['rich'] else 'mid'
        if c in('rich','mid') and L['w']<7 and r.random()<.022: c='tower'
        ids=by[c]; nar=L['street'] in plan.STREET and plan.STREET[L['street']]['w']<5.2
        if nar: ids=[i for i in ids if not cat[i][2].info.get('awn')] or ids
        W=np.array([cat[i][2].info['w'] for i in ids]); cost=np.abs(np.log(L['w']/W))*6+r.random(len(ids))*1.1+np.array([2.*(i in last) for i in ids]); i=ids[int(np.argmin(cost))]; last=(last+[i])[-6:]
        inf=cat[i][2].info; sx=L['w']/inf['w']*1.012; sy=L['d']/inf['d']; sz=r.uniform(.95,1.07); z=L['z']-.04
        mat=T((L['x'],L['y'],z),L['rot'],(sx,sy,sz)); col_=PAL[r.integers(len(PAL))]*r.uniform(.88,1.08); bl.obj(me[i],f'H{k:04d}_{L["street"]}',col,mat,tuple(np.clip(col_,0,1))); rec.append((i,mat,inf))
    log('houses',len(lots)); return rec
def build(fast=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); M=mats.build(); log('materials')
    C={n:bl.coll(n) for n in('Terrain','Streets','Landmarks','Houses','Props','Nature','Cameras')}
    lots=plan.finish(plan.make_lots()[0]); log('plots'); terrain(M,C['Terrain']); streets(M,C['Streets']); quay(M,C['Streets'])
    for m in landmarks.all_landmarks(): bl.obj(bl.to_mesh(m,m.name,M),m.name,C['Landmarks'])
    import ilights; ilights.add(bl.coll('Lights'))
    for o in C['Landmarks'].objects:
        if o.name.startswith('LightShafts'): o.visible_shadow=o.visible_diffuse=o.visible_glossy=False
    log('landmarks'); rec=place_houses(M,C['Houses'],lots)
    try:
        import props; props.populate(M,C,rec,lots); log('props')
    except ModuleNotFoundError: log('no props yet')
    return M,C
if __name__=='__main__':
    build(); import views; views.cameras(bpy.data.collections['Cameras']); views.light(); bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/build/flacier.blend',compress=False); log('saved')
