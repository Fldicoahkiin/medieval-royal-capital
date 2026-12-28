"""Mesh accumulator + medieval building primitives (metres). Every face carries UVs in metres and a weathering tag
wx=(height above ground, distance below the nearest ledge/top, soot 0..1)."""
import numpy as np, math
from contextlib import contextmanager
NAN=float('nan')
LOD=[0]            # 0 film quality, 1 web near, 2 web far
def V(*a): return np.array(a,float)
def norm(v): v=np.asarray(v,float); return v/ (np.linalg.norm(v)+1e-12)
def T(loc=(0,0,0),rz=0,s=(1,1,1),rx=0):
    c,k=math.cos(rz),math.sin(rz); R=np.array([[c,-k,0],[k,c,0],[0,0,1]])
    if rx: cx,sx=math.cos(rx),math.sin(rx); R=R@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
    M=np.eye(4); M[:3,:3]=R*np.asarray(s,float); M[:3,3]=loc; return M

class Mesh:
    def __init__(s,seed=0):
        s.P=[];s.n=[];s.U=[];s.W=[];s.M=[];s.G=[];s.mats=[];s.mi={};s.r=np.random.default_rng(seed);s.S=[]
        s.zg=0.; s.top=None; s.soot=0.
    def mat(s,m):
        i=s.mi.get(m)
        if i is None: i=s.mi[m]=len(s.mats); s.mats.append(m)
        return i
    def poly(s,pts,mat,uv=None,wx=None,grain=None,smooth=False):
        k=len(pts); s.P.extend(pts); s.n.append(k); s.M.append(s.mat(mat)); s.S.append(smooth)
        s.U.extend(uv if uv is not None else [(NAN,NAN)]*k)
        if wx is None:
            t=s.top; zg=s.zg; so=s.soot
            s.W.extend([(p[2]-zg,(t-p[2]) if t is not None else 9.,so) for p in pts])
        else: s.W.extend(wx)
        s.G.append(grain if grain is not None else (NAN,NAN,NAN))
    @contextmanager
    def at(s,M):
        a,f=len(s.P),len(s.n); yield s
        if len(s.P)>a:
            q=np.asarray(s.P[a:],float)@M[:3,:3].T+M[:3,3]; s.P[a:]=list(q)
            g=np.asarray(s.G[f:],float)@M[:3,:3].T; s.G[f:]=list(g)
            if np.linalg.det(M[:3,:3])<0: raise ValueError('mirror')
    def add(s,o,M,soot=None):
        """append another mesh with a transform"""
        q=np.asarray(o.P,float)@M[:3,:3].T+M[:3,3]; s.P.extend(list(q)); s.n.extend(o.n); s.U.extend(o.U); s.W.extend(o.W); s.S.extend(o.S)
        s.G.extend(list(np.asarray(o.G,float)@M[:3,:3].T)); mp=[s.mat(m) for m in o.mats]; s.M.extend([mp[i] for i in o.M])
    # ---- simple solids
    def box(s,lo,hi,mat,grain=None,skip='',uv=None,j=0.):
        x0,y0,z0=lo;x1,y1,z1=hi
        c=[V(x0,y0,z0),V(x1,y0,z0),V(x1,y1,z0),V(x0,y1,z0),V(x0,y0,z1),V(x1,y0,z1),V(x1,y1,z1),V(x0,y1,z1)]
        if j: c=[p+s.r.uniform(-j,j,3) for p in c]
        for k,f in (('f',(0,1,5,4)),('r',(1,2,6,5)),('b',(2,3,7,6)),('l',(3,0,4,7)),('t',(4,5,6,7)),('d',(3,2,1,0))):
            if k not in skip: s.poly([c[i] for i in f],mat,grain=grain)
    def obox(s,a,b,w,h,mat,up=(0,0,1),grain=True,taper=1.):
        """beam from a to b, width w (sideways) and height h (along up)"""
        a=np.asarray(a,float);b=np.asarray(b,float); d=norm(b-a); up=np.asarray(up,float)
        x=np.cross(d,up); x=norm(x) if np.linalg.norm(x)>1e-6 else V(1,0,0); u=np.cross(x,d); X=x*w/2;U=u*h/2
        c=[a-X-U,a+X-U,a+X+U,a-X+U]+[b+(-X-U)*taper,b+(X-U)*taper,b+(X+U)*taper,b+(-X+U)*taper]; g=d if grain else None
        if LOD[0]==2 and max(w,h)<.14: return
        for f in ((0,1,2,3),(7,6,5,4),(1,0,4,5),(2,1,5,6),(3,2,6,7),(0,3,7,4))[2 if LOD[0] else 0:]: s.poly([c[i] for i in f],mat,grain=g)
    def lathe(s,prof,seg,mat,a0=0,a1=2*math.pi,smooth=True,uvr=None,wxt=None):
        """revolve (r,z) profile; outward normals for profiles listed bottom->top"""
        n=seg if not LOD[0] else max(5,int(seg*(.55 if LOD[0]==1 else .4))); th=np.linspace(a0,a1,n+1); C,S=np.cos(th),np.sin(th); L=0
        for (r0,z0),(r1,z1) in zip(prof[:-1],prof[1:]):
            dl=math.hypot(r1-r0,z1-z0); R=uvr or max(r0,r1,.05)
            for i in range(n):
                p=[V(r0*C[i],r0*S[i],z0),V(r0*C[i+1],r0*S[i+1],z0),V(r1*C[i+1],r1*S[i+1],z1),V(r1*C[i],r1*S[i],z1)]
                uv=[(R*th[i],L),(R*th[i+1],L),(R*th[i+1],L+dl),(R*th[i],L+dl)]
                if r1<1e-4: p=p[:3];uv=[uv[0],uv[1],((uv[0][0]+uv[1][0])/2,L+dl)]
                elif r0<1e-4: p=[p[0],p[2],p[3]];uv=[uv[0],uv[2],uv[3]]
                s.poly(p,mat,uv=uv,smooth=smooth)
            L+=dl
    def disc(s,r,z,seg,mat,up=True,c=(0,0)):
        th=np.linspace(0,2*math.pi,seg,endpoint=False); p=[V(c[0]+r*math.cos(a),c[1]+r*math.sin(a),z) for a in th]
        s.poly(p if up else p[::-1],mat)
    def tris(s): return sum(k-2 for k in s.n)
    # ---- finish
    def arrays(s):
        P=np.asarray(s.P,float).reshape(-1,3); n=np.asarray(s.n); U=np.asarray(s.U,float).reshape(-1,2); G=np.asarray(s.G,float).reshape(-1,3); st=np.r_[0,np.cumsum(n)[:-1]]
        fi=np.repeat(np.arange(len(n)),n); a=P[st];b=P[st+1];c=P[st+2]
        N=np.cross(b-a,c-a); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
        t=np.stack([-N[:,1],N[:,0],np.zeros(len(N))],1); l=np.linalg.norm(t,axis=1); fl=l<.05; t[fl]=(1,0,0); t/=np.linalg.norm(t,axis=1)[:,None]
        bt=np.cross(N,t); g=~np.isnan(G[:,0])
        if g.any(): bt[g]=G[g]/(np.linalg.norm(G[g],axis=1)[:,None]+1e-9); t[g]=np.cross(bt[g],N[g]); 
        nu=np.isnan(U[:,0]); u=(P*t[fi]).sum(1); v=(P*bt[fi]).sum(1); 
        if g.any():  # shift boards so neighbouring timbers do not share grain
            h=((st*7919)%1013)/101.3; u=u+np.where(g[fi],h[fi],0); v=v+np.where(g[fi],h[fi]*1.7,0)
        U=U.copy(); U[nu,0]=u[nu]; U[nu,1]=v[nu]
        return P,n,st,U,np.asarray(s.W,float).reshape(-1,3),np.asarray(s.M),np.asarray(s.S,bool)

# ============================================================ mapped walls
def flat(p0,p1,out=None):
    """wall coordinate map: u along p0->p1 (xy), z up, d = depth INTO the wall. Outward normal is to the right of p0->p1."""
    p0=np.asarray(p0,float)[:2];p1=np.asarray(p1,float)[:2]; t=norm(p1-p0); o=V(t[1],-t[0])
    def f(u,z,d=0.): q=p0+t*u-o*d; return V(q[0],q[1],z)
    f.L=float(np.linalg.norm(p1-p0)); f.round=False; return f
def cyl(c,r,a0=0.):
    """round tower wall; u = arc length counter-clockwise from angle a0"""
    def f(u,z,d=0.): a=a0+u/r; return V(c[0]+(r-d)*math.cos(a),c[1]+(r-d)*math.sin(a),z)
    f.L=2*math.pi*r; f.round=True; f.r=r; return f

def arch(kind,w,n=7):
    """arch outline as (x,y) from left spring to right spring, y above the springing line"""
    h=w/2
    if kind=='rect': return [(-h,0),(h,0)]
    if kind=='round': return [(-h*math.cos(a),h*math.sin(a)) for a in np.linspace(0,math.pi,2*n+1)]
    if kind=='seg': R=w*.72; e=math.sqrt(R*R-h*h); return [(x,math.sqrt(max(R*R-x*x,0))-e) for x in np.linspace(-h,h,n+1)]
    R=w*(1.0 if kind=='point' else 1.35 if kind=='lancet' else .75); cx=R-h      # two-centred arch
    L=[(cx-R*math.cos(a),R*math.sin(a)) for a in np.linspace(0,math.acos(cx/R),n+1)]; return L+[(-x,y) for x,y in L[-2::-1]]
def arch_rise(kind,w): return max(y for _,y in arch(kind,w))

def op(u,z,w,h,kind='rect',fill='glass',frame=.16,r=.28,**k): return dict(u=u,z=z,w=w,h=h,kind=kind,fill=fill,frame=frame,r=r,**k)

def wall(m,f,u0,u1,z0,z1,mat,ops=(),du=None,dz=3.0,fmat='ashlar',smooth=None,top=None,zg=None,back=0,seg=6):
    """wall sheet with real openings (reveals, surrounds, infill)."""
    ops=[o for o in ops if o['u']-o['w']/2>u0+.04 and o['u']+o['w']/2<u1-.04 and o['z']+o['h']<z1-.02 and o['z']>=z0-.001]
    L_=LOD[0]; du=(du or (.9 if f.round else 3.0)) if not L_ else ((1.9 if L_==1 else 2.8) if f.round else 1e3); dz=dz if not L_ else 1e3; allops=ops; ops=ops if L_<2 else (); seg=seg if not L_ else 3
    back=back if not L_ else 0; top=z1 if top is None else top; zg=m.zg if zg is None else zg; so=m.soot; smooth=f.round if smooth is None else smooth
    def cuts(a,b,st,ed): 
        k=max(1,int(math.ceil((b-a)/st))); c=sorted(set([round(x,4) for x in np.linspace(a,b,k+1)]+[round(e,4) for e in ed if a<e<b])); o=[c[0]]
        for x in c[1:]:
            if x-o[-1]>.012: o.append(x)
        return o
    E=[e for o in ops for e in (o['u']-o['w']/2,o['u']+o['w']/2)]; F=[e for o in ops for e in (o['z'],o['z']+o['h'])]
    us=cuts(u0,u1,du,E); zs=cuts(z0,z1,dz,F); wx=lambda z:(z-zg,top-z,so)
    if ops: B=np.array([(o['u']-o['w']/2,o['u']+o['w']/2,o['z'],o['z']+o['h']) for o in ops])
    for i in range(len(us)-1):
        a,b=us[i],us[i+1]; mu=(a+b)/2
        for j in range(len(zs)-1):
            c,d=zs[j],zs[j+1]; mz=(c+d)/2
            if ops and ((B[:,0]<mu)&(mu<B[:,1])&(B[:,2]<mz)&(mz<B[:,3])).any(): continue
            m.poly([f(a,c),f(b,c),f(b,d),f(a,d)],mat,uv=[(a,c),(b,c),(b,d),(a,d)],wx=[wx(c),wx(c),wx(d),wx(d)],smooth=smooth)
            if back: m.poly([f(b,c,back),f(a,c,back),f(a,d,back),f(b,d,back)],mat,uv=[(b,c),(a,c),(a,d),(b,d)],wx=[wx(c),wx(c),wx(d),wx(d)],smooth=smooth)
    for o in allops: opening(m,f,o,mat,fmat,wx,seg)

def opening(m,f,o,mat,fmat,wx,seg=6):
    u,z,w,h,k,r=o['u'],o['z'],o['w'],o['h'],o['kind'],o['r']; A=arch(k,w,seg); rise=max(y for _,y in A); zs=z+h-rise; zt=z+h
    path=[(u-w/2,z)]+[(u+x,zs+y) for x,y in A]+[(u+w/2,z)]          # clockwise from lower-left over the arch
    if k!='rect':
        for (xa,ya),(xb,yb) in zip(A[:-1],A[1:]):
            q=[(u+xa,zs+ya),(u+xb,zs+yb),(u+xb,zt),(u+xa,zt)]
            q=[p for i,p in enumerate(q) if i==0 or abs(p[0]-q[i-1][0])+abs(p[1]-q[i-1][1])>1e-5]
            if len(q)>2: m.poly([f(*p) for p in q],mat,uv=q,wx=[wx(p[1]) for p in q])
    if LOD[0]==2:                                                          # far model: painted-on window with a flat surround
        fk=o['fill']; m.poly([f(p[0],p[1],-.03) for p in path[::-1]],{'door':'door','shut':'door','lit':'glasslit','stained':'glass'}.get(fk,'dark' if fk in('dark','open','grille') else 'glass'),uv=[(p[0]-u,p[1]-z) for p in path[::-1]],wx=[(3,.5,0)]*len(path))
        if o['frame'] and fmat and w>.5: q=o['frame']; e=[(u-w/2-q,z),(u+w/2+q,z),(u+w/2+q,zt+q),(u-w/2-q,zt+q)]; m.poly([f(*p,-.015) for p in e],o.get('fmat',fmat),uv=e,wx=[(3,1,0)]*4)
        return
    if k!='rect' and False: pass
    L=0
    for (a,b),(c,d) in zip(path[:-1],path[1:]):                          # reveal
        l=math.hypot(c-a,d-b)
        if l<1e-4: continue
        m.poly([f(a,b,0),f(a,b,r),f(c,d,r),f(c,d,0)],fmat,uv=[(0,L),(r,L),(r,L+l),(0,L+l)],wx=[(3,.2,.3)]*4); L+=l
    m.poly([f(u-w/2,z,0),f(u+w/2,z,0),f(u+w/2,z,r),f(u-w/2,z,r)],fmat,wx=[(3,.2,.2)]*4)
    fr=o['frame']
    if fr and fmat:                                                       # dressed-stone (or timber) surround
        pr=o.get('proud',.035); fm=o.get('fmat',fmat); L=0; e=path if o['fill']!='win_low' else path
        def off(i):
            x,y=path[i]
            if i==0 or i==len(path)-1: return (x+(-fr if i==0 else fr),y)
            if y<=zs+1e-6: return (x+(-fr if x<u else fr),y)
            if k=='rect': return (x+(-fr if x<u else fr),y+fr)
            c=norm(V(x-u,y-zs+w*.25)); return (x+c[0]*fr,y+c[1]*fr)
        O=[off(i) for i in range(len(path))]
        if k=='rect': O[1]=(path[1][0]-fr,path[1][1]+fr);O[2]=(path[2][0]+fr,path[2][1]+fr)
        segs=[]
        for i in range(len(path)-1):
            a,b=path[i],path[i+1]; c,d=O[i+1],O[i]; l=math.hypot(b[0]-a[0],b[1]-a[1])
            if l<1e-4: continue
            k=max(1,int(round(l/.36))) if (fm not in WOOD and l>.55 and not LOD[0]) else 1
            for q in range(k):
                t0,t1=q/k,(q+1)/k; L2=lambda p,r_,t:(p[0]+(r_[0]-p[0])*t,p[1]+(r_[1]-p[1])*t); A_,B_,C_,D_=L2(a,b,t0),L2(a,b,t1),L2(d,c,t1),L2(d,c,t0)
                if k>1:
                    ex=(.10 if (q+(i>0))%2 else -.02); nx_=norm(V(D_[0]-A_[0],D_[1]-A_[1]))*ex if abs(b[0]-a[0])<1e-6 else V(0,0); gp=norm(V(b[0]-a[0],b[1]-a[1]))*.007
                    A_=(A_[0]+gp[0],A_[1]+gp[1]);D_=(D_[0]+gp[0]+nx_[0],D_[1]+gp[1]+nx_[1]);B_=(B_[0]-gp[0],B_[1]-gp[1]);C_=(C_[0]-gp[0]+nx_[0],C_[1]-gp[1]+nx_[1])
                segs.append((A_,B_,C_,D_,l/k))
        pr0=pr
        for a,b,c,d,l in segs:
            pr=pr0*m.r.uniform(.8,1.2) if len(segs)>4 else pr0
            U=[(0,L),(0,L+l),(fr,L+l),(fr,L)]; ww=[(max(p[1]-m.zg,1.),.6,.1) for p in (a,b,c,d)]
            m.poly([f(*a,-pr),f(*b,-pr),f(*c,-pr),f(*d,-pr)][::-1],fm,uv=U[::-1],wx=ww[::-1])
            if LOD[0]: L+=l; continue
            m.poly([f(*d,-pr),f(*c,-pr),f(*c,0),f(*d,0)][::-1],fm,uv=[(0,L),(0,L+l),(pr,L+l),(pr,L)][::-1],wx=ww[::-1])
            m.poly([f(*a,0),f(*b,0),f(*b,-pr),f(*a,-pr)][::-1],fm,uv=[(0,L),(0,L+l),(pr,L+l),(pr,L)][::-1],wx=ww[::-1]); L+=l+(.31 if len(segs)>4 else 0)
            if fm not in WOOD: m.poly([f(*a,0),f(*a,-pr),f(*d,-pr),f(*d,0)],fm,wx=ww); m.poly([f(*b,-pr),f(*b,0),f(*c,0),f(*c,-pr)],fm,wx=ww)
    if o.get('sill',o['fill'] in('glass','lattice','shut')) and z>.7+m.zg:
        a,b=u-w/2-fr-.04,u+w/2+fr+.04; sb(m,f,a,b,z-.13,z,.10,o.get('fmat',fmat))
    F=o['fill']; D=r-.02
    face=[f(p[0],p[1],D) for p in path[::-1]]; fuv=[(p[0]-u,p[1]-z) for p in path[::-1]]
    if F in('dark','door_open'): m.poly(face,'dark',uv=fuv)
    elif F in('glass','lit','tracery','stained'):
        m.poly(face,o.get('gmat') or {'lit':'glasslit','stained':'stained'}.get(F,'glass'),uv=fuv,wx=[(3,.5,0)]*len(face))
        nm=o.get('mull',max(0,int(round(w/.62))-1)) ; mm=o.get('mmat','timber')
        if F=='tracery':
            tracery(m,f,u,z,w,h,zs,k,r,o.get('lights',2),fmat)
            if o.get('gmat'): f_=(lambda f,s_:lambda u,z,d=0.:f(u,z,d+s_))(f,r*.55); tracery(m,f_,u,z,w,h,zs,k,r,o.get('lights',2),'intstone')      # the same stone lattice seen from inside
        else:
            t=.05
            for i in range(nm): x=u-w/2+w*(i+1)/(nm+1); ztop=zs+np.interp(x-u,[p[0] for p in A],[p[1] for p in A]); sb(m,f,x-t/2,x+t/2,z,ztop,-(D-.07),mm,deep=.07)
            if h>1.1: sb(m,f,u-w/2,u+w/2,z+h*.58,z+h*.58+t,-(D-.06),mm,deep=.06)
    elif F=='shut': m.poly(face,'door',uv=fuv)
    elif F=='door':
        m.poly(face,'door',uv=fuv,wx=[(p[1],1.,.1) for p in fuv])
        for zz in ((.28,) if h<1.5 else (.3,h*.62)): sb(m,f,u-w/2+.03,u+w/2-.12,z+zz,z+zz+.06,-(D-.015),'iron',deep=.02)
        x=u+w*.32; sb(m,f,x-.03,x+.03,z+1.0,z+1.14,-(D-.05),'iron',deep=.05)
    elif F=='grille':
        if z-1.25>m.zg-.4: m.poly([f(u-w/2-.05,z-1.2,-.012),f(u+w/2+.05,z-1.2,-.012),f(u+w/2+.05,z-.12,-.012),f(u-w/2-.05,z-.12,-.012)],'ruststain',uv=[(0,0),(1,0),(1,1),(0,1)])
        m.poly(face,'dark',uv=fuv); n=max(2,int(w/.16))
        for i in range(1,n): x=u-w/2+w*i/n; sb(m,f,x-.012,x+.012,z,zs+np.interp(x-u,[p[0] for p in A],[p[1] for p in A]),-(D*.4),'iron',deep=.024)
        for i in range(1,max(2,int(h/.4))): zz=z+h*i/max(2,int(h/.4)); sb(m,f,u-w/2,u+w/2,zz,zz+.024,-(D*.4-.01),'iron',deep=.02)
    sh=o.get('shutters')
    if sh and k!='point':                                                  # open leaves folded back on the wall
        lw=w/2
        for sgn in (-1,1):
            if m.r.random()<.12: continue
            a=u+sgn*(w/2+fr*.3); th=m.r.uniform(.04,.5); e=a+sgn*lw*math.cos(th); q=lw*math.sin(th)+.05
            p=[f(a,z,-.05),f(e,z,-q),f(e,z+h-rise*.0,-q),f(a,z+h,-.05)]; p2=[x+(f(0,0,0)-f(0,0,.035)) for x in p]
            if sgn<0: p,p2=p[::-1],p2[::-1]
            m.poly(p2,sh,uv=[(0,0),(lw,0),(lw,h),(0,h)]); m.poly(p[::-1],sh,uv=[(0,0),(lw,0),(lw,h),(0,h)])
            for i in range(4): j=(i+1)%4; m.poly([p[i],p[j],p2[j],p2[i]],sh)

def sb(m,f,u0,u1,z0,z1,pr,mat,deep=0.,grain=None,ang=None):
    """strip block on a mapped wall: from depth 0 (or -pr..) standing proud by pr; negative pr = recessed bar of thickness deep"""
    n=1 if not f.round else max(1,int(math.ceil((u1-u0)/.8)))
    d0,d1=(0.,-pr) if pr>=0 else (-pr+deep,-pr)
    X=np.linspace(u0,u1,n+1); g=grain
    if g is None and mat in WOOD: g=(f(u1,z0)-f(u0,z0)) if (u1-u0)>(z1-z0) else V(0,0,1)
    for i in range(n):
        a,b=X[i],X[i+1]; q=[f(a,z0,d1),f(b,z0,d1),f(b,z1,d1),f(a,z1,d1)]; b_=[f(a,z0,d0),f(b,z0,d0),f(b,z1,d0),f(a,z1,d0)]
        uv=None if g is not None else [(a,z0),(b,z0),(b,z1),(a,z1)]
        w=[(max(z0-m.zg,.8),.3,m.soot)]*4
        m.poly(q,mat,uv=uv,grain=g,wx=w)
        if LOD[0]==2 or (LOD[0]==1 and abs(d1-d0)<.03): continue
        m.poly([q[3],q[2],b_[2],b_[3]],mat,grain=g,wx=w); m.poly([b_[0],b_[1],q[1],q[0]],mat,grain=g,wx=[(5,.05,.5)]*4)
        if i==0: m.poly([b_[0],q[0],q[3],b_[3]],mat,grain=g,wx=w)
        if i==n-1: m.poly([q[1],b_[1],b_[2],q[2]],mat,grain=g,wx=w)
WOOD={'timber','plank','door','shutterwood','roughwood','timber_lt'}

def bar(m,f,a,b,w,d0,d1,mat):
    """stone/timber bar on a mapped wall between (u,z) points a,b, from depth d0 (front) to d1 (back)"""
    a=np.asarray(a,float);b=np.asarray(b,float); t=b-a; l=np.linalg.norm(t)
    if l<1e-5: return
    t/=l; n=V(-t[1],t[0])*w/2; c=[a-n,b-n,b+n,a+n]; q=[f(*p,d0) for p in c]; k=[f(*p,d1) for p in c]; g=(q[1]-q[0]) if mat in WOOD else None
    uv=None if g is not None else [tuple(p) for p in c]; ww=[(max(a[1]-m.zg,1),.5,.1)]*4
    m.poly(q,mat,uv=uv,grain=g,wx=ww)
    if LOD[0]==2 or (LOD[0]==1 and (w<.12 or abs(d1-d0)<.07)): return
    m.poly([k[0],k[1],q[1],q[0]],mat,grain=g,wx=ww); m.poly([q[3],q[2],k[2],k[3]],mat,grain=g,wx=ww)
    m.poly([k[0],q[0],q[3],k[3]],mat,grain=g,wx=ww); m.poly([q[1],k[1],k[2],q[2]],mat,grain=g,wx=ww)

def tracery(m,f,u,z,w,h,zs,kind,r,n,mat,t=.10):
    if LOD[0] and n==4: n=2
    """gothic window: n lancet lights + oculus/foils"""
    d0,d1=r*.45,r*.45+.14; lw=w/n; sub=arch('point',lw,5 if not LOD[0] else 2); srise=max(y for _,y in sub); z1=zs-srise*.25 if n>1 else zs; t=max(t,w*.035)
    for i in range(1,n): x=u-w/2+lw*i; bar(m,f,(x,z),(x,z1),t*(1.35 if n==4 and i==2 else 1),d0,d1,mat)
    for i in range(n):
        c=u-w/2+lw*(i+.5); pts=[(c+x,z1+y) for x,y in sub]
        for a,b in zip(pts[:-1],pts[1:]): bar(m,f,a,b,t*.8,d0,d1,mat)
    rise=z+h-zs
    def ring(cx,cz,R,foil):
        k=18 if not LOD[0] else 8; foil=foil if not LOD[0] else 0; q=[(cx+R*math.cos(a),cz+R*math.sin(a)) for a in np.linspace(0,2*math.pi,k+1)]
        for a,b in zip(q[:-1],q[1:]): bar(m,f,a,b,t*.8,d0,d1,mat)
        for i in range(foil):
            a=2*math.pi*i/foil+math.pi/2; bar(m,f,(cx+R*.98*math.cos(a+math.pi/foil),cz+R*.98*math.sin(a+math.pi/foil)),(cx+R*.42*math.cos(a+math.pi/foil),cz+R*.42*math.sin(a+math.pi/foil)),t*.7,d0,d1,mat)
    if n==2: R=w*.2; ring(u,zs+rise*.48,R,4)
    elif n>=3:
        if n==4:
            for sg in(-1,1):
                big=arch('point',w/2,6); c=u+sg*w/4; q=[(c+x,z1+y) for x,y in big]
                for a,b in zip(q[:-1],q[1:]): bar(m,f,a,b,t,d0,d1,mat)
                ring(c,z1+lw*.98,lw*.36,4)
        ring(u,zs+rise*.55,w*.19,6)
    if h>4 and not LOD[0]:
        for zz in np.arange(z+1.2,z1-.3,1.25): bar(m,f,(u-w/2,zz),(u+w/2,zz),.035,d0+.05,d1,'iron')

def beam(m,f,a,b,w,pr,mat='timber'): bar(m,f,a,b,w,-pr,.02,mat)

def cornice(m,f,u0,u1,z,h,pr,mat): sb(m,f,u0,u1,z,z+h,pr,mat)

def crenel(m,f,u0,u1,z,mat,merlon=1.15,gap=.75,h0=.75,h1=1.15,th=.45,over=0.,cap=True,slit=True,capmat='ashlar'):
    if LOD[0]: slit=cap=False
    """crenellated parapet standing over the wall face (offset outwards by `over`)"""
    L=u1-u0; n=max(1,int(round((L-merlon)/(merlon+gap)))); s=L/(n+merlon/(merlon+gap)) if n else L; mw=s*merlon/(merlon+gap)
    g=lambda u,zz,d=0.:f(u,zz,d-over)
    g.round=f.round; g.L=f.L
    def blk(a,b,za,zb):
        k=max(1,int(math.ceil((b-a)/1.0))) if f.round else 1; X=np.linspace(a,b,k+1)
        for i in range(k):
            p,q=X[i],X[i+1]; w1=[(6,zb-za,0),(6,zb-za,0),(6,0,0),(6,0,0)]
            m.poly([g(p,za),g(q,za),g(q,zb),g(p,zb)],mat,uv=[(p,za),(q,za),(q,zb),(p,zb)],wx=w1); m.poly([g(q,za,th),g(p,za,th),g(p,zb,th),g(q,zb,th)],mat,uv=[(q,za),(p,za),(p,zb),(q,zb)],wx=w1)
            m.poly([g(p,zb),g(q,zb),g(q,zb,th),g(p,zb,th)],mat,wx=[(6,0,0)]*4)
            if i==0: m.poly([g(p,za,th),g(p,za),g(p,zb),g(p,zb,th)],mat,wx=w1)
            if i==k-1: m.poly([g(q,za),g(q,za,th),g(q,zb,th),g(q,zb)],mat,wx=w1)
    blk(u0,u1,z,z+h0)
    for i in range(n+1):
        a=u0+i*s; b=min(a+mw,u1); hh=h1+m.r.uniform(-.05,.05)
        if m.r.random()<.03: hh*=m.r.uniform(.4,.8)
        if slit and b-a>.8 and i%2==0:
            c=(a+b)/2; blk(a,c-.05,z+h0,z+h0+hh); blk(c+.05,b,z+h0,z+h0+hh); blk(c-.05,c+.05,z+h0+hh-.2,z+h0+hh)
        else: blk(a,b,z+h0,z+h0+hh)
        if cap:                                                    # coping stone, chamfered
            za=z+h0+hh; o=.07; p=[g(a-o,za,-o),g(b+o,za,-o),g(b+o,za,th+o),g(a-o,za,th+o)]; q=[g(a+.1,za+.2,.12),g(b-.1,za+.2,.12),g(b-.1,za+.2,th-.12),g(a+.1,za+.2,th-.12)]
            p0=[x-V(0,0,-.0) for x in p]; pl=[x+V(0,0,.07) for x in p]
            for i2 in range(4): j=(i2+1)%4; m.poly([p0[i2],p0[j],pl[j],pl[i2]],capmat,wx=[(6,0,0)]*4); m.poly([pl[i2],pl[j],q[j],q[i2]],capmat,wx=[(6,0,0)]*4)
            m.poly(q,capmat,wx=[(6,0,0)]*4); m.poly(p0[::-1],capmat,wx=[(6,0,.5)]*4)

def machicolation(m,f,u0,u1,z,h,over,mat,step=1.05,arches=True,cmat='ashlar'):
    """corbelled gallery: projecting band carried on stepped corbels, small arches between"""
    if LOD[0]==2: sb(m,f,u0,u1,z+h*.6,z+h+.4,over,mat); return z+h+.4
    n=max(1,int(round((u1-u0)/step))); s=(u1-u0)/n; cw=.30
    for i in range(n+1):
        c=u0+i*s
        if f.round and i==n and abs(f.L-(u1-u0))<.01: break
        if LOD[0]: sb(m,f,c-cw/2,c+cw/2,z+h*.3,z+h*.75,over*.8,cmat)
        for k in range(3 if not LOD[0] else 0): sb(m,f,c-cw/2,c+cw/2,z+h*(.0+.25*k),z+h*(.25*(k+1))+.001,over*(k+1)/3.,cmat)
    zc=z+h*.75; A=arch('seg' if arches=='seg' else 'point' if arches=='point' else 'round',s-cw,4 if not LOD[0] else 2); ri=max(y for _,y in A); sc=min(1,(h*.8)/ri); g=lambda u,zz,d=0.:f(u,zz,d-over); zt=zc+ri*sc+.14
    for i in range(n):
        c=u0+(i+.5)*s; P=[(c-s/2,zc)]+[(c+x,zc+y*sc) for x,y in A]+[(c+s/2,zc)]
        for a,b in zip(P[:-1],P[1:]):
            q=[a,b,(b[0],zt),(a[0],zt)]; q=[p for k,p in enumerate(q) if k==0 or abs(p[0]-q[k-1][0])+abs(p[1]-q[k-1][1])>1e-5]
            if len(q)>2 and abs(b[0]-a[0])>1e-6: m.poly([g(*p) for p in q],mat,uv=q,wx=[(6,2,.2)]*len(q))
            m.poly([g(a[0],a[1],0),g(a[0],a[1],over),g(b[0],b[1],over),g(b[0],b[1],0)][::1],mat,wx=[(6,.05,.6)]*4)
    return zt

# ============================================================ roofs
RC={'tile':.25,'slate':.32,'moss':.36,'shingle':.36,'thatch':.7,'pan':.4,'lead':9}
def _sheet(m,A,B,C,D,mat,course,nx,lift=.03,sag=0.,wob=.012,seed=0):
    """sloping roof sheet A(eave-left) B(eave-right) C(ridge-right) D(ridge-left), laid in overlapping courses"""
    A,B,C,D=[np.asarray(p,float) for p in (A,B,C,D)]; L=(np.linalg.norm(D-A)+np.linalg.norm(C-B))/2; n=max(1,int(round(L/course))); r=m.r
    if LOD[0]: n0=n; n=2 if (sag>.03 and LOD[0]==1) else 1; course=course*n0/n; nx=min(nx,3) if (sag>.03 and LOD[0]==1) else 1; lift=0.
    N=norm(np.cross(B-A,D-A)) if np.linalg.norm(D-A)>1e-6 else norm(np.cross(B-A,C-A)); W0=np.linalg.norm(B-A)
    J=r.normal(0,wob,(n+1,nx+1)); lo=r.normal(0,1,4)
    def P(i,j,up):
        t=i/n; s=j/nx; p=(A*(1-t)+D*t)*(1-s)+(B*(1-t)+C*t)*s
        z=-sag*(4*s*(1-s))*(.35+.65*t) + .035*math.sin(3.1*s*lo[0]+2.2*t*lo[1]+lo[2])
        return p+V(0,0,z)+N*(up+J[i,j])
    ut=norm(B-A); 
    for i in range(n):
        for j in range(nx):
            a,b=P(i,j,lift),P(i,j+1,lift); c,d=P(i+1,j+1,.0),P(i+1,j,.0); e,g=P(i,j+1,-.004),P(i,j,-.004)
            v0,v1=i*course,(i+1)*course; ua=[float(np.dot(p-A,ut)) for p in (a,b,c,d)]; W=[(9,(n-i)*course,0),(9,(n-i)*course,0),(9,(n-i-1)*course,0),(9,(n-i-1)*course,0)]
            if np.linalg.norm(c-d)<.02: m.poly([a,b,c],mat,uv=[(ua[0],v0),(ua[1],v0),(ua[2],v1)],wx=W[:3])
            elif np.linalg.norm(a-b)<.02: m.poly([a,c,d],mat,uv=[(ua[0],v0),(ua[2],v1),(ua[3],v1)],wx=W[1:])
            else: m.poly([a,b,c,d],mat,uv=[(ua[0],v0),(ua[1],v0),(ua[2],v1),(ua[3],v1)],wx=W)
            if lift>.004: m.poly([g,e,b,a],mat,uv=[(ua[0],v0-.03),(ua[1],v0-.03),(ua[1],v0),(ua[0],v0)],wx=W)
RT={'tile':'roof_tile','slate':'roof_slate','moss':'roof_moss','shingle':'roof_shingle','thatch':'roof_thatch','pan':'roof_pan','lead':'lead'}
def ridge(m,a,b,kind,r=.13):
    a=np.asarray(a,float);b=np.asarray(b,float); L=np.linalg.norm(b-a)
    if L<.2: return
    if LOD[0]==2: return
    n=max(1,int(L/.42)) if not LOD[0] else 1; d=(b-a)/n; x=norm(np.cross(b-a,V(0,0,1))); mt='lead' if kind in('slate','lead') else RT[kind]; q=[(math.cos(t),math.sin(t)) for t in np.linspace(math.pi,0,5 if not LOD[0] else 3)]
    for i in range(n):
        p0=a+d*i;p1=a+d*(i+1.08); j=m.r.normal(0,.008,3); ra,rb=r*1.08,r*.94
        for (c0,s0),(c1,s1) in zip(q[:-1],q[1:]): m.poly([p0+x*c0*ra+V(0,0,s0*ra)+j,p1+x*c0*rb+V(0,0,s0*rb)+j,p1+x*c1*rb+V(0,0,s1*rb)+j,p0+x*c1*ra+V(0,0,s1*ra)+j][::-1],mt,smooth=True,wx=[(9,0,0)]*4)

def gable_roof(m,x0,x1,y0,y1,z,pitch,kind='tile',axis='y',oe=.45,og=.3,sag=.08,th=.12,barge=True,nx=None,hip=(0,0),rafters=True):
    """axis = ridge direction. returns ridge height. hip=(front,back) half-hip fractions"""
    if axis=='x':
        with m.at(T(((x0+x1)/2,(y0+y1)/2,0),math.pi/2)): return gable_roof(m,-(y1-y0)/2,(y1-y0)/2,-(x1-x0)/2,(x1-x0)/2,z,pitch,kind,'y',oe,og,sag,th,barge,nx,hip,rafters)
    t=math.tan(pitch); h=(x1-x0)/2*t; xm=(x0+x1)/2; zr=z+h; e=oe; ze=z-e*t; a,b=y0-og,y1+og; mt=RT[kind]; nx=nx or max(2,int((b-a)/1.3)); cs=RC[kind]; lf=.03 if kind in('tile','moss','shingle') else .012 if kind!='thatch' else .05
    hf,hb=hip[0]*h,hip[1]*h; ra,rb=a+hf/t*.9,b-hb/t*.9
    if not any(hip):
        _sheet(m,(x0-e,b,ze+th),(x0-e,a,ze+th),(xm,a,zr+th),(xm,b,zr+th),mt,cs,nx,lf,sag); _sheet(m,(x1+e,a,ze+th),(x1+e,b,ze+th),(xm,b,zr+th),(xm,a,zr+th),mt,cs,nx,lf,sag)
    else:
        for (sx,xe) in ((-1,x0-e),(1,x1+e)):
            def cut(y,frac): return None
            A=(xe,a,ze+th);B=(xe,b,ze+th); q=lambda zz:xm+sx*((zr-zz)/t)
            # split in lower band (full length) and upper band (narrowing) at the half-hip start
            zc=min(zr-(hf if hf else 0),zr-(hb if hb else 0)); C=(q(zc),b,zc+th);D=(q(zc),a,zc+th); R0=(xm,ra,zr+th);R1=(xm,rb,zr+th)
            S=[(A,B,C,D),(D,C,R1,R0)]
            for p in S:
                if np.linalg.norm(np.subtract(p[0],p[3]))<.05: continue
                _sheet(m,*(p if sx>0 else (p[1],p[0],p[3],p[2])),mt,cs,nx,lf,sag)
        for (y,yr,sg,hh) in ((a,ra,-1,hf),(b,rb,1,hb)):
            zc=min(zr-(hf if hf else 0),zr-(hb if hb else 0)); dx=(zr-zc)/t
            if hh:
                p=((xm-dx,y,zc+th),(xm+dx,y,zc+th),(xm,yr,zr+th),(xm,yr,zr+th)); _sheet(m,*(p if sg<0 else (p[1],p[0],p[2],p[3])),mt,cs,max(2,nx//2),lf,0)
    ridge(m,(xm,ra,zr+th-.02-sag*.0),(xm,rb,zr+th-.02),kind)
    # underside and edges
    for sx,xe in ((-1,x0-e),(1,x1+e)):
        q=[V(xe,a,ze),V(xe,b,ze),V(xm,b,zr),V(xm,a,zr)]; m.poly(q[::-1] if sx>0 else q,'plank',grain=(0,1,0),wx=[(9,.05,.5)]*4)
        q=[V(xe,a,ze),V(xe,b,ze),V(xe,b,ze+th+.02),V(xe,a,ze+th+.02)]; m.poly(q if sx>0 else q[::-1],mt)
        if LOD[0]: rafters=False
        if barge and LOD[0]<2:
            for y,sg in ((a,-1),(b,1)):
                if (hip[0] if sg<0 else hip[1]): continue
                w=.2; q=[V(xe,y+sg*.03,ze-.06),V(xm,y+sg*.03,zr-.06),V(xm,y+sg*.03,zr+th+.01),V(xe,y+sg*.03,ze+th+.01)]; fl=(sx>0)==(sg<0); g=q[1]-q[0]
                m.poly(q[::-1] if fl else q,'timber',grain=g)
                if LOD[0]: continue
                k=[p-V(0,sg*.06,0) for p in q]; m.poly([q[0],q[1],k[1],k[0]] if fl else [k[0],k[1],q[1],q[0]],'timber',grain=g); m.poly(k if fl else k[::-1],'timber',grain=g)
        if rafters:
            for y in np.arange(y0+.2,y1,.62): m.obox((xe+sx*-.02,y,ze-.03),(xe-sx*(e+.1),y,ze-.03+(e+.1)*t),.09,.12,'timber')
    return zr
def gable_wall(m,f,u0,u1,z,h,mat,ops=(),uvz=0,top=None):
    """triangular gable infill on mapped wall f, with openings cut by splitting into columns"""
    um=(u0+u1)/2; ops=[o for o in ops]; cu=sorted(set([u0,um,u1]+[e for o in ops for e in (o['u']-o['w']/2,o['u']+o['w']/2)])); zt=lambda u:z+h*(1-abs(u-um)/(um-u0)); wx=lambda zz:(zz-m.zg,.8,.05)
    def tr(a,b,za,zb):   # column between u=a,b with floor za,zb to the slope
        q=[(a,za),(b,zb),(b,zt(b)),(a,zt(a))]; q=[p for i,p in enumerate(q) if i==0 or abs(p[0]-q[i-1][0])+abs(p[1]-q[i-1][1])>1e-4]
        if len(q)>1 and abs(q[0][0]-q[-1][0])+abs(q[0][1]-q[-1][1])<1e-4: q.pop()
        if len(q)>2: m.poly([f(*p) for p in q],mat,uv=q,wx=[wx(p[1]) for p in q])
    for a,b in zip(cu[:-1],cu[1:]):
        o=[o for o in ops if o['u']-o['w']/2<=a+1e-6 and o['u']+o['w']/2>=b-1e-6]
        if not o: tr(a,b,z,z)
        else:
            o=o[0]; q=[(a,z),(b,z),(b,o['z']),(a,o['z'])]
            if o['z']>z+.01: m.poly([f(*p) for p in q],mat,uv=q,wx=[wx(p[1]) for p in q])
            tr(a,b,o['z']+o['h'],o['z']+o['h'])
    for o in ops: opening(m,f,o,mat,o.get('fmat','ashlar'),wx,5)
def cone_roof(m,c,r,z,h,kind='slate',seg=28,over=.45,flare=.35,finial=True,th=.1):
    """conical tower roof with bell-cast eaves"""
    R=r+over; prof=[(R,z-over*.35),(R-.02,z-over*.35+th)]; n=max(6,int(math.hypot(R,h)/.9)) if not LOD[0] else 3
    for i in range(1,n+1): t=i/n; prof.append((R*(1-t)**1.0*(1-.16*math.sin(math.pi*min(t*1.6,1))*flare),z+h*t))
    prof[-1]=(.03,z+h)
    with m.at(T((c[0],c[1],0))):
        m.lathe(prof,seg,RT[kind],uvr=R*.62); m.lathe([(.0,z-over*.35),(R,z-over*.35)][::1],seg,'plank',smooth=False)
        if finial and LOD[0]<2: m.lathe([(.12,z+h-.35),(.15,z+h),(.05,z+h+.18),(.04,z+h+.5),(.13,z+h+.62),(.04,z+h+.78),(.02,z+h+1.9),(.0,z+h+1.95)],8,'iron')
def pyramid_roof(m,x0,x1,y0,y1,z,h,kind='slate',over=.4,ridge_len=0.,sag=0.,th=.1,finial=True):
    """hipped/pyramidal roof (ridge along the longer side when ridge_len>0)"""
    xa,xb,ya,yb=x0-over,x1+over,y0-over,y1+over; xm,ym=(x0+x1)/2,(y0+y1)/2; ze=z-over*.5; zr=z+h; along=(x1-x0)>=(y1-y0); l=ridge_len/2
    R0,R1=((xm-l,ym,zr),(xm+l,ym,zr)) if along else ((xm,ym-l,zr),(xm,ym+l,zr)); mt=RT[kind]; cs=RC[kind]; nx=lambda L:max(2,int(L/1.4)); lf=.012 if kind in('slate','lead') else .03
    if along:
        S=[((xa,ya),(xb,ya),R1,R0),((xb,ya),(xb,yb),R1,R1),((xb,yb),(xa,yb),R0,R1),((xa,yb),(xa,ya),R0,R0)]
    else: S=[((xa,ya),(xb,ya),R0,R0),((xb,ya),(xb,yb),R1,R0),((xb,yb),(xa,yb),R1,R1),((xa,yb),(xa,ya),R0,R1)]
    for a,b,c,d in S:
        a=(*a,ze+th);b=(*b,ze+th); _sheet(m,a,b,c,d,mt,cs,nx(math.dist(a,b)),lf,sag); e=[V(*a)-V(0,0,th),V(*b)-V(0,0,th),V(*b),V(*a)]; m.poly(e,'lead' if kind=='slate' else mt); ridge(m,b,c,kind,.1)
    m.poly([V(xa,yb,ze),V(xb,yb,ze),V(xb,ya,ze),V(xa,ya,ze)],'plank',wx=[(9,.05,.5)]*4)
    if ridge_len>0: ridge(m,R0,R1,kind)
    if finial:
        for p in ({R0,R1}): 
            with m.at(T(p)): m.lathe([(.12,-.2),(.14,.1),(.05,.25),(.04,.6),(.14,.75),(.04,.9),(.02,1.9),(0,1.95)],8,'iron')
def chimney(m,x,y,z0,z1,w=.7,d=.55,mat='stoneB',pots=1):
    so=m.soot; zm=max(z0+.1,z1-1.5); m.soot=.12; m.box((x-w/2,y-d/2,z0),(x+w/2,y+d/2,zm),mat,skip='td'); m.soot=.62; m.box((x-w/2,y-d/2,zm),(x+w/2,y+d/2,z1-.35),mat,skip='td'); m.box((x-w/2-.07,y-d/2-.07,z1-.35),(x+w/2+.07,y+d/2+.07,z1-.2),'ashlar'); m.box((x-w/2,y-d/2,z1-.2),(x+w/2,y+d/2,z1),mat,skip='d'); m.poly([V(x-w*.3,y-d*.3,z1+.004),V(x+w*.3,y-d*.3,z1+.004),V(x+w*.3,y+d*.3,z1+.004),V(x-w*.3,y+d*.3,z1+.004)],'dark')
    m.soot=so
    for i in range(pots):
        px=x+(i-(pots-1)/2)*.32
        with m.at(T((px,y,z1))): m.lathe([(.13,0),(.12,.35),(.15,.4),(.15,.45),(.1,.45),(.1,.2)],8,'roof_tile')
