"""Walkability audit: follow every street centreline at eye height; report missing ground, steps too high and blocked passages."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,plan,numpy as np
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); s=bpy.context.scene; plan.finish([])
from mathutils.bvhtree import BVHTree
bad=0; part,parts=int(sys.argv[2]),int(sys.argv[3]); OB=[]
for o in [o for c in('Terrain','Streets','Landmarks','Houses') for o in bpy.data.collections[c].objects]:   # people, plants and carts do not count as obstacles
    if o.type=='MESH' and o.name not in('TerrainFar','TerrainMid','River'): b=np.array([o.matrix_world@Vector(c) for c in o.bound_box]); OB.append((o,b.min(0),b.max(0)))
MC={}
def tree(p):
    lo,hi=p.min(0)-3,p.max(0)+3; Vs=[];Fs=[];Nm=[];n=0; pts=p[:,:2]
    for o,a,b in OB:
        if a[0]>hi[0] or b[0]<lo[0] or a[1]>hi[1] or b[1]<lo[1]: continue
        d=np.maximum(np.maximum(a[:2]-pts,pts-b[:2]),0); 
        if np.hypot(d[:,0],d[:,1]).min()>1.2: continue
        me=o.data
        if me.name not in MC:
            me.calc_loop_triangles(); co=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',co); t=np.empty(len(me.loop_triangles)*3,'i'); me.loop_triangles.foreach_get('vertices',t); MC[me.name]=(co.reshape(-1,3),t.reshape(-1,3))
        co,t=MC[me.name]; M=np.array(o.matrix_world); w=co@M[:3,:3].T+M[:3,3]; q=w[t]; mn,mx=q.min(1)[:,:2],q.max(1)[:,:2]; k=(mx[:,0]>lo[0])&(mn[:,0]<hi[0])&(mx[:,1]>lo[1])&(mn[:,1]<hi[1])
        if k.sum()>4000:                                           # keep only triangles close to the path
            ii=np.nonzero(k)[0]; near=np.zeros(len(ii),bool)
            for c in pts[::3]: near|=(mn[ii,0]<c[0]+4)&(mx[ii,0]>c[0]-4)&(mn[ii,1]<c[1]+4)&(mx[ii,1]>c[1]-4)
            k=np.zeros(len(t),bool); k[ii[near]]=True
        q=q[k]
        if len(q): Vs.append(q.reshape(-1,3)); Fs.append(np.arange(len(q)*3).reshape(-1,3)+n); Nm+= [o.name]*len(q); n+=len(q)*3
    return BVHTree.FromPolygons(np.vstack(Vs).tolist(),np.vstack(Fs).tolist(),all_triangles=True),Nm
R={k:v['p'] for k,v in plan.STREET.items() if k!='castle_rd'}
R['castle: gate>ward>stair>court']=np.array([(-70,116,61.6),(-86,116,63.1),(-98,117.5,64.9),(-118,121,67.1),(-130,130,67.1),(-139,136,67.1),(-150,136,71.),(-158.5,136,74.1),(-172,136,74.1),(-180,130,74.1)])
def dens(p): d=np.r_[0,np.cumsum(np.hypot(*np.diff(p[:,:2],axis=0).T))]; t=np.arange(0,d[-1],1.); return np.stack([np.interp(t,d,p[:,k]) for k in range(3)],1)
for k,p in list(R.items())[part::parts]:
    p=dens(p); BT,Nm=tree(p); zs=[]; miss=[]; blk=[]
    for q in p:
        loc,_,ix,_=BT.ray_cast(Vector((q[0],q[1],q[2]+1.5)),Vector((0,0,-1)),4.); ok=loc is not None; zs.append(loc.z if ok else np.nan)
        if not ok or abs(loc.z-q[2])>.6: miss.append((round(q[0]),round(q[1]),round((loc.z-q[2]) if ok else -9,1)))
    zs=np.array(zs); 
    for a,b,za,zb in zip(p[:-1],p[1:],zs[:-1],zs[1:]):
        for h in(.75,1.6):
            A=Vector((a[0],a[1],za+h));B=Vector((b[0],b[1],zb+h)); loc,_,ix,_=BT.ray_cast(A,(B-A).normalized(),(B-A).length); ok=loc is not None
            if ok: blk.append((round(loc.x,1),round(loc.y,1),Nm[ix])); break
    st=np.nanmax(np.abs(np.diff(zs))) if len(zs)>1 else 0; flag='' if not(miss or blk or st>.55) else '  <<<'; bad+=bool(flag); print(f'{k:32s} {len(p):4d} m  max rise/m {st:.2f}  ground gaps {len(miss)} {miss[:3]}  blocked {len(blk)} {blk[:3]}{flag}',flush=True)
print('routes with problems:',bad)
