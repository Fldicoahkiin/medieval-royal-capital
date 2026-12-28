"""Castles, cathedral, bridge, walls and gates of Flacier. World coordinates."""
import numpy as np, math
from geo import *
import plan
def gz(x,y): return float(plan.height(np.array([x]),np.array([y]),street=False)[0])
def ground(m,p): return gz(p[0],p[1])
# ------------------------------------------------------------------ military kit
def rtower(m,c,r,z0,z1,zg,mat='castle',top='cone',ch=None,kind='slate',loops=True,windows=0,over=.55,seg=None,face=0.,batter=True,hoard=False,flag=False,strings=True):
    """round tower: battered foot, arrow loops, string courses, machicolated crown, conical roof"""
    m.zg=zg; f=cyl(c,r,face); L=f.L; ops=[]; H=z1-zg; rr=m.r
    if loops:
        for lv in np.arange(zg+3.2,z1-3.,4.6):
            for k in range(3 if r<5 else 4): 
                u=(L*(k+.5+.5*(int((lv-zg)/4.6)%2))/(3 if r<5 else 4))%L
                if .4<u<L-.4: ops.append(op(u,lv,.16,1.5,'rect','dark',.13,.5,sill=False))
    if windows:
        for lv in np.arange(zg+H*.45,z1-4,5.2):
            for k in range(windows): 
                u=(L*(k+.5)/windows)%L; ops=[o for o in ops if not(abs(o['u']-u)<1.4 and abs(o['z']-lv)<3)]; ops.append(op(u,lv,1.0,2.1,'point','tracery' if r>5 else 'glass',.17,.4,lights=2,sill=False))
    wall(m,f,0,L,z0,z1,mat,ops,top=z1,du=L/(seg or max(24,int(L/.9))))
    if batter: 
        n=28; b=min(5.,H*.25); m.zg=zg
        with m.at(T((c[0],c[1],0))): m.lathe([(r+b*.28+(zg-z0)*.1,z0),(r+b*.28,zg),(r+.03,zg+b)],n,mat,uvr=r)
    if strings:
        for z in (zg+H*.42,z1-2.6): sb(m,f,0,L-.001,z,z+.22,.10,'ashlar')
    if hoard:                                                           # timber fighting gallery
        with m.at(T((c[0],c[1],0))):
            for i in range(14): a=2*math.pi*i/14; m.obox((r*math.cos(a),r*math.sin(a),z1-1.6),((r+1.2)*math.cos(a),(r+1.2)*math.sin(a),z1-.1),.16,.18,'timber')
            m.lathe([(r,z1),(r+1.25,z1),(r+1.25,z1+2.5),(r+1.2,z1+2.6)],28,'roughwood',smooth=False)
            for i in range(28): a=2*math.pi*i/28; m.obox(((r+1.28)*math.cos(a),(r+1.28)*math.sin(a),z1-.05),((r+1.28)*math.cos(a),(r+1.28)*math.sin(a),z1+2.6),.13,.1,'timber',up=(math.cos(a),math.sin(a),0))
        zt=z1+2.6; ro=r+1.1
    else:
        zt=machicolation(m,f,0,L,z1-1.4,1.4,over,mat); g=cyl(c,r+over,face); m.zg=zg
        with m.at(T((c[0],c[1],0))): m.lathe([(r+over,zt),(0.,zt)],28,'flag',smooth=False)
        crenel(m,g,0,g.L-.62*g.L/max(1,round(g.L/1.9)),zt,mat,merlon=1.15,gap=.72); ro=r+over
    ch=ch or r*2.6
    if top=='cone':
        if hoard: cone_roof(m,c,ro,zt+.15,ch,kind,over=.5)
        else:
            ri=r-.55; wall(m,cyl(c,ri),0,2*math.pi*ri,zt,zt+2.4,mat,[op(2*math.pi*ri*(k+.5)/5,zt+.7,.7,1.1,'rect','dark',0,.3,sill=False) for k in range(5)],top=zt+2.4); cone_roof(m,c,ri,zt+2.5,ch,kind,over=.42)
        tip=zt+2.5+ch
    else: tip=zt+2
    if flag: banner_pole(m,c[0],c[1],tip-.3,5.5,m.r.uniform(0,.6))
    return tip
def banner_pole(m,x,y,z,h,a=0,cl='cloth_royal',w=2.6):
    with m.at(T((x,y,z),a)):
        m.lathe([(.06,0),(.035,h)],6,'timber'); m.lathe([(.0,h-.02),(.09,h+.05),(0,h+.2)],6,'gold'); n=8
        for i in range(n):
            q=lambda t,v:V(.04+w*t,.16*math.sin(t*7+v*1.2)*t,h-.15-v*1.25*(1-t*.35)-t*t*.35); a0,a1=i/n,(i+1)/n
            for v0,v1,c in ((0,.42,cl),(.42,.58,'gold'),(.58,1,cl)): m.poly([q(a0,v1),q(a1,v1),q(a1,v0),q(a0,v0)],c,smooth=True)
def banner(m,f,u,z,w,h,cl='cloth_royal'):
    """long wall banner with a gold bend and mountain device"""
    sb(m,f,u-w/2-.15,u+w/2+.15,z,z+.07,.28,'timber'); g=lambda x,t:f(u+x,z-h*t,-.20-.05*math.sin(t*5+x*2.))
    n=6
    for i in range(n):
        a,b=i/n,(i+1)/n
        for x0,x1,c in ((-w/2,-w/2+.12*w,'gold'),(-w/2+.12*w,w/2-.12*w,cl),(w/2-.12*w,w/2,'gold')): m.poly([g(x0,b),g(x1,b),g(x1,a),g(x0,a)],c,smooth=True)
    m.poly([g(-w/2,1),g(0,1.12),g(w/2,1)][::1],cl)
    e=lambda x,t:f(u+x*w,z-h*t,-.29); 
    m.poly([e(-.28,.52),e(.02,.52),e(-.12,.33)],'cloth_linen'); m.poly([e(-.1,.52),e(.30,.52),e(.10,.24)],'cloth_linen'); m.poly([e(-.22,.60),e(.22,.60),e(.22,.565),e(-.22,.565)],'gold')
def curtain(m,p0,p1,zt,mat='castle',th=2.2,g0=None,g1=None,walk=True,loops=True,mach=False,butt=0,dep=3.,both=False,slit=True):
    """crenellated curtain wall, outer face to the right of p0->p1"""
    f=flat(p0,p1); L=f.L; g0=ground(m,p0) if g0 is None else g0; g1=ground(m,p1) if g1 is None else g1; zg=min(g0,g1); m.zg=zg; m.top=zt; rr=m.r; ops=[]
    if loops:
        for u in np.arange(2.5,L-1.5,5.5): 
            zz=max(g0+(g1-g0)*u/L+2.4,zg+.2)
            if zz<zt-3: ops.append(op(u,zz,.15,1.35,'rect','dark',.12,.6,sill=False))
    wall(m,f,0,L,zg-dep,zt,mat,ops,top=zt,dz=4)
    q=lambda u,z,d=0.:f(u,z,th)       # inner face
    n=flat(p1,p0); inn=lambda u,z,d=0.:n(u,z,d-th); inn.round=False; inn.L=L
    z=zt; fo=f; ov=0
    if mach: z=machicolation(m,f,0,L,zt-1.2,1.2,.5,mat); ov=.5
    wall(m,inn,0,L,zg-dep,z,mat,top=z,dz=5); sb(m,inn,0,L,z-.28,z-.02,.14,'ashlar')
    m.poly([f(0,z,-ov),f(L,z,-ov),f(L,z,th),f(0,z,th)],'flag',wx=[(9,9,.6)]*4); crenel(m,f,0,L,z,mat,over=ov,slit=slit)
    if both: crenel(m,inn,0,L,z,mat,h1=.0,h0=.9,merlon=3,gap=.01,cap=False,slit=False)
    for k in range(butt): u=L*(k+.5)/butt; sb(m,f,u-.7,u+.7,zg-dep,zt-2.5,.9,mat); m.poly([f(u-.7,zt-2.5,-.9),f(u+.7,zt-2.5,-.9),f(u+.7,zt-1.2,0),f(u-.7,zt-1.2,0)],'ashlar')
    return z
def block(m,x0,x1,y0,y1,z0,z1,mat,ops={},zg=None,fmat='ashlar',top=None):
    """rectangular building shell; ops keyed f/r/b/l"""
    m.zg=z0 if zg is None else zg; m.top=z1; F=[flat((x0,y0),(x1,y0)),flat((x1,y0),(x1,y1)),flat((x1,y1),(x0,y1)),flat((x0,y1),(x0,y0))]
    for k,f in zip('frbl',F): wall(m,f,0,f.L,z0,z1,mat,ops.get(k,()),fmat=fmat,top=top or z1)
    return F
def gatehouse(m,c,a,zg,W=22,H=17,aw=4.2,ah=5.6,mat='castle',r=4.6,depth=11,cones=True,kind='slate',ch=None,banners=True,th=None,dep=6.):
    """twin-towered gatehouse. c=centre of the passage front, a=heading INTO the castle (radians); passage at grade zg"""
    with m.at(T((c[0],c[1],zg),a-math.pi/2)):              # local: front faces -Y, passage runs +Y
        s=W/2-r; tz=H
        F=flat((-s,0),(s,0)); B_=flat((s,depth),(-s,depth)); m.zg=0; m.top=H
        O=[op(s,-.0,aw,ah,'point','open',.45,depth,sill=False,proud=.12)]
        for k in(-1,1): O.append(op(s+k*aw*.36,ah+3.4,.95,2.3,'point','glass',.17,.4))
        wall(m,F,0,2*s,0,H-1.4,mat,O,fmat='ashlar'); wall(m,F,0,2*s,-dep,0,mat); wall(m,B_,0,2*s,0,H-1.4,mat,[op(s,0,aw,ah,'point','open',.4,.02,sill=False,proud=.1),op(s-2,ah+3,1.,2.2,'point','glass',.17,.35),op(s+2,ah+3,1.,2.2,'point','glass',.17,.35)]); wall(m,B_,0,2*s,-dep,0,mat)
        for x in(-s,s): 
            g=flat((s,0),(s,depth)) if x>0 else flat((-s,depth),(-s,0)); wall(m,g,0,depth,-dep,H-1.4,mat)
        zt=machicolation(m,F,0,2*s,H-1.4,1.4,.6,mat); crenel(m,F,0,2*s,zt,mat,over=.6); crenel(m,B_,0,2*s,zt,mat); m.poly([V(-s,-.6,zt),V(s,-.6,zt),V(s,depth,zt),V(-s,depth,zt)],'flag')
        for q in(1.6,):                                             # portcullis, half raised
            for x in np.arange(-aw/2+.18,aw/2,.34): m.obox((x,q,ah*.52),(x,q,ah-.05),.09,.09,'iron',up=(0,1,0),grain=False)
            for z in np.arange(ah*.6,ah,.5): m.obox((-aw/2,q,z),(aw/2,q,z),.08,.08,'iron',grain=False)
        for sg in(-1,1):                                             # open gate leaves
            m.box((sg*(aw/2-.02)-(.10 if sg>0 else 0),4.0,.05),(sg*(aw/2-.02)+(0 if sg>0 else .10),4.0+aw*.48,ah*.62),'door',grain=(0,0,1))
        sb(m,F,s-1.1,s+1.1,ah+.65,ah+2.9,.10,'ashlar'); f2=F; zz=ah+.8     # carved arms over the arch
        e=lambda x,z:F(s+x,zz+z,-.16); m.poly([e(-.7,1.9),e(-.7,.75),e(0,0),e(.7,.75),e(.7,1.9)],'cloth_royal'); m.poly([e(-.45,.8),e(.12,.8),e(-.15,1.35)],'cloth_linen'); m.poly([e(-.05,.8),e(.5,.8),e(.22,1.6)],'cloth_linen')
        for sg in(-1,1):
            rtower(m,(sg*s+sg*r*.25,r*.35),r,-dep,H+2.5,0,mat,'cone' if cones else 'flat',ch or r*2.5,kind,face=math.pi*.6 if sg>0 else math.pi*.0)
        if cones: pyramid_roof(m,-s+r*.55,s-r*.55,2.2,depth-.8,zt+1.2,7.5,kind,.3,ridge_len=max(0.5,2*s-r*1.1-6)); block(m,-s+r*.55,s-r*.55,2.2,depth-.8,zt,zt+1.2,mat)
        if banners:
            for sg in(-1,1): banner(m,F,s+sg*(aw/2+1.0),H-2.2,1.15,5.4)
# ------------------------------------------------------------------ town wall
def townwall(m_list,seed=3):
    """ring of curtains and towers round CITY; returns a list of meshes (one per ~6 spans) and tower records"""
    from shapely.geometry import LineString
    ring=np.array(plan.CITY.exterior.coords)
    if plan.CITY.exterior.is_ccw is False: ring=ring[::-1]
    ls=LineString(ring); L=ls.length; gs=[ls.project(__import__('shapely').geometry.Point(*g)) for g in (plan.SGATE,plan.NGATE)]; r=np.random.default_rng(seed)
    st=[]; gw=11.5
    cuts=sorted(gs); segs=[(cuts[0]+gw,cuts[1]-gw),(cuts[1]+gw,cuts[0]+L-gw)]
    from shapely.geometry import Polygon,Point
    rf=Polygon(plan.RF_OUT).buffer(1.5); 
    for a,b in segs:
        n=int(round((b-a)/40)); T_=np.linspace(a,b,n+1); pts=[np.array(ls.interpolate(t%L).coords[0]) for t in T_]
        for i in range(n):
            p,q=pts[i],pts[i+1]
            if rf.contains(Point(*p)) and rf.contains(Point(*q)): continue
            m=Mesh(seed*100+len(m_list)); m.name=f'TownWall_{len(m_list):02d}'
            k=max(1,int(math.ceil(abs(ground(m,p)-ground(m,q))/3.2))); 
            for j in range(k):
                a0=p+(q-p)*j/k;a1=p+(q-p)*(j+1)/k; g0,g1=ground(m,a0),ground(m,a1); nv=norm(V(-(q-p)[1],(q-p)[0]))*9; gi=max(ground(m,a0+nv),ground(m,a1+nv)); curtain(m,a0,a1,max(max(g0,g1)+8.6,gi+4.4),'wallstone',2.0,g0,g1,dep=5.)
            if i>0 or True:
                g=ground(m,p); rr=r.uniform(3.6,4.8); t=r.random(); nv=norm(V(-(q-p)[1],(q-p)[0]))*9; zt=max(max(g,ground(m,q))+r.uniform(13.5,17.5),ground(m,p+nv)+r.uniform(9.,13.))
                if i==0: pass
                elif t<.62: rtower(m,p,rr,g-6,zt,g,'wallstone','cone' if t<.45 else 'flat',rr*r.uniform(2.2,3.),'slate' if r.random()<.55 else 'tile',hoard=t<.16,face=r.uniform(0,6))
                else:
                    d=q-p; aa=math.atan2(d[1],d[0]); h=rr*.95
                    with m.at(T((p[0],p[1],0),aa)): sqtower(m,-h,h,-h*1.15,h*.85,g-6,zt,g,'wallstone',r.random()<.6,'tile' if r.random()<.6 else 'slate')
            m_list.append(m)
    return m_list
def sqtower(m,x0,x1,y0,y1,z0,z1,zg,mat,roof=True,kind='tile',ch=None,mach=True,wins=None,turrets=0,butt=0,over=.5):
    ops={}
    for k,L in(('f',x1-x0),('r',y1-y0),('b',x1-x0),('l',y1-y0)):
        ops[k]=[op(L/2+(-1)**i*L*.12,z,.16,1.4,'rect','dark',.13,.5,sill=False) for i,z in enumerate(np.arange(zg+3,z1-3,4.2))] if wins is None else wins(k,L)
    F=block(m,x0,x1,y0,y1,z0,z1,mat,ops,zg=zg); zt=z1
    for f in F:
        quoins(m,f,0,f.L,zg,z1-1.6)
        if butt:
            for u in np.linspace(1.1,f.L-1.1,butt): sb(m,f,u-.9,u+.9,z0,z1-2.2,.55,mat); m.poly([f(u-.9,z1-2.2,-.55),f(u+.9,z1-2.2,-.55),f(u+.9,z1-1.5,0),f(u-.9,z1-1.5,0)],'ashlar')
    if mach:
        for f in F: zt=machicolation(m,f,-.0,f.L,z1-1.4,1.4,over,mat)
        for f in F: 
            for u in(-over,f.L): sb(m,f,u,u+over,zt-.5,zt,over,mat)
    o=over if mach else 0; m.poly([V(x0-o,y0-o,zt),V(x1+o,y0-o,zt),V(x1+o,y1+o,zt),V(x0-o,y1+o,zt)],'flag')
    for f in F: crenel(m,f,-o,f.L+o,zt,mat,over=o)
    if roof:
        i=.9; block(m,x0+i,x1-i,y0+i,y1-i,zt,zt+1.8,mat); w=min(x1-x0,y1-y0); pyramid_roof(m,x0+i,x1-i,y0+i,y1-i,zt+1.8,ch or w*.85,kind,.4,ridge_len=abs((x1-x0)-(y1-y0))*.9)
    return zt
from houses import quoins
# ------------------------------------------------------------------ bridge
def bridge(m):
    A,B_=np.array([62.,-322.]),np.array([39.,-222.]); W=9.6; L=np.linalg.norm(B_-A); t=(B_-A)/L; n=np.array([-t[1],t[0]]); p=plan.STREET['bridge']['p']; ps=((p[:,:2]-A)@t); deck=lambda s:float(np.interp(s,ps,p[:,2]))+.05
    N=5; pit=L/N; zc=9.0; m.zg=.4; m.top=10
    for sg in(1,-1):
        a,b=(A-n*W/2,B_-n*W/2) if sg>0 else (B_+n*W/2,A+n*W/2); f=flat(a,b); S=(lambda u:u) if sg>0 else (lambda u:L-u)
        ops=[op(pit*(i+.5),-6,pit-4.8,6+[6.7,8.0,8.6,8.0,6.7][i],'seg' if 0 else 'round','open',.55,W,sill=False,proud=.10) for i in range(N)]; wall(m,f,0,L,-6.5,zc,'keep',ops,top=11,du=4,seg=9)
        U=np.linspace(0,L,52)
        for u0,u1 in zip(U[:-1],U[1:]):
            z0,z1=deck(S(u0)),deck(S(u1)); 
            for d,rv in((0,0),(.42,1)):
                q=[f(u0,zc if not rv else z0-.3,d),f(u1,zc if not rv else z1-.3,d),f(u1,z1+1.0,d),f(u0,z0+1.0,d)]; m.poly(q[::-1] if rv else q,'keep',wx=[(8,2,0)]*2+[(8,0,0)]*2 if not rv else [(1,1,0)]*4)
            q=[f(u0,z0+1.0,-.08),f(u1,z1+1.0,-.08),f(u1,z1+1.0,.5),f(u0,z0+1.0,.5)]; m.poly([x+V(0,0,.16) for x in q],'ashlar',wx=[(8,0,0)]*4); m.poly([q[0],q[1],q[1]+V(0,0,.16),q[0]+V(0,0,.16)],'ashlar'); m.poly([q[2],q[3],q[3]+V(0,0,.16),q[2]+V(0,0,.16)],'ashlar')
            sb(m,f,u0,u1,(z0+z1)/2-.42,(z0+z1)/2-.2,.12,'ashlar')
        for i in range(1,N):                                          # cutwaters carrying refuges
            u=pit*i; w=2.5; e=3.2; zt=deck(S(u))-3.4; a,b,c=f(u-w,0,0),f(u,0,-e),f(u+w,0,0); f1,f2=flat(a[:2],b[:2]),flat(b[:2],c[:2]); 
            for g in(f1,f2): wall(m,g,0,g.L,-6.5,zt,'keep',top=zt+2); sb(m,g,0,g.L,zt-.2,zt+.05,.08,'ashlar')
            k=f(u,zt+2.2,0); m.poly([V(a[0],a[1],zt+.05),V(b[0],b[1],zt+.05),k],'ashlar',wx=[(5,0,0)]*3); m.poly([V(b[0],b[1],zt+.05),V(c[0],c[1],zt+.05),k],'ashlar',wx=[(5,0,0)]*3)
    ang=math.atan2(t[1],t[0]); 
    def btower(s,H,ww,dd,mat,kind,ch,tur=True):                                 # gate tower standing across the bridge
        c=A+t*s; z=deck(s)-.05
        with m.at(T((c[0],c[1],z),ang-math.pi/2)):
            hw=ww/2; F=[flat((-hw,0),(hw,0)),flat((hw,0),(hw,dd)),flat((hw,dd),(-hw,dd)),flat((-hw,dd),(-hw,0))]; m.zg=0; m.top=H; dep=z+6.5
            for k,f in enumerate(F):
                gate=k in(0,2); O=[]
                if gate: O=[op(hw,0,4.4,6.0,'point','open',.42,dd if k==0 else .02,sill=False,proud=.12)]+[op(hw+q*1.9,8.2,1.2,3.1,'point','tracery',.18,.45,lights=2) for q in(-1,1)]+[op(hw+q*1.9,H-7.2,.9,2.4,'point','glass',.17,.4) for q in(-1,1)]
                else: O=[op(dd/2,8.4,1.,2.6,'point','glass',.17,.4),op(dd/2,H-7.,.9,2.2,'point','glass',.17,.4)]
                wall(m,f,0,f.L,0,H,mat,O); wall(m,f,0,f.L,-dep,0,mat); quoins(m,f,0,f.L,0,H-1.5)
                for zz in(7.2,H-8.2): sb(m,f,0,f.L,zz,zz+.25,.14,'ashlar')
            for k in(0,2):
                for q in(-3.2,0,3.2): niche(m,F[k],hw+q*.92,12.2 if q else 13.4)
            for f in F: zt=machicolation(m,f,0,f.L,H-1.4,1.4,.5,mat,arches='point')
            for f in F: crenel(m,f,-.5,f.L+.5,zt,mat,over=.5,merlon=.9,gap=.6,slit=False)
            m.poly([V(-hw-.5,-.5,zt),V(hw+.5,-.5,zt),V(hw+.5,dd+.5,zt),V(-hw-.5,dd+.5,zt)],'flag'); block(m,-hw+.8,hw-.8,.8,dd-.8,zt,zt+1.6,mat); pyramid_roof(m,-hw+.8,hw-.8,.8,dd-.8,zt+1.6,ch,kind,.35,ridge_len=max(.5,ww-dd)+2)
            if tur:
                for x in(-hw-.15,hw+.15):
                    for y in(-.15,dd+.15): bartizan(m,(x,y),1.15,zt-3.2,zt+3.4,mat,4.6,kind)
            banner(m,F[0],hw-3.2,11.4,1.2,4.6); banner(m,F[0],hw+3.2,11.4,1.2,4.6)
    btower(7.5,25,11.2,9.6,'keep','slate',12)
    m.top=None
    for i,s in enumerate((pit*2,pit*3)):                                    # shrine + crucifix on the central piers
        for sg in((1,) if i==0 else (-1,)):
            c=A+t*s+n*sg*(W/2+.55); z=deck(s)
            with m.at(T((c[0],c[1],z-1.2),ang+(-math.pi/2 if sg>0 else math.pi/2)*-1)): 
                m.zg=-30; C_='cath'; m.box((-1,-1,-2.2),(1,1,2.2),'keep'); m.box((-1.12,-1.12,2.2),(1.12,1.12,2.42),C_); statue(m,0,0,2.42,2.1,C_)
                for x in(-.88,.88):
                    for y in(-.88,.88): m.lathe([(0,0)],4,C_) if 0 else m.box((x-.10,y-.10,2.42),(x+.10,y+.10,5.0),C_); pinnacle(m,x,y,5.0,.30,1.5,C_,gab=False,shaft=.55)
                for k in range(4):                                           # four pointed arches with gablets, then an open lantern spire
                    with m.at(T((0,0,0),k*math.pi/2)):
                        F_=flat((-.98,-.98),(.98,-.98)); wall(m,F_,.12,1.84,3.7,5.15,C_,[op(.98,3.7,1.44,1.18,'point','open',0,.16,sill=False)],zg=-30,top=5.2); gablet(m,F_,.98,5.1,1.9,1.35,C_,pr=.0,crock=False)
                m.box((-.98,-.98,5.1),(.98,.98,5.25),C_)
                with m.at(T((0,0,0),math.pi/8)): m.lathe([(.78,5.2),(.72,6.1),(.82,6.2),(.60,6.35),(.045,9.6)],8,C_,smooth=False); [m.box(V(r_*math.cos(a),r_*math.sin(a),z_)-.045,V(r_*math.cos(a),r_*math.sin(a),z_)+.06,C_) for a in np.arange(8)*math.pi/4 for r_,z_ in((.60-(t*.555),6.35+3.25*t) for t in(.1,.25,.4,.55,.7,.85))]; m.lathe([(.05,9.5),(.13,9.65),(.05,9.8),(.02,10.3),(0,10.3)],8,'gold')
def bartizan(m,c,r,z0,z1,mat,ch,kind='slate'):
    with m.at(T((c[0],c[1],0))): m.lathe([(.1,z0-1.4),(r*.45,z0-.9),(r*.75,z0-.4),(r+.08,z0),(r+.08,z0+.18),(r,z0+.2)],14,'ashlar',smooth=False)
    f=cyl(c,r); wall(m,f,0,f.L,z0+.2,z1,mat,[op(f.L*(k+.5)/4,z1-1.7,.2,1.1,'rect','dark',0,.2,sill=False) for k in range(4)],du=.6); sb(m,f,0,f.L-.001,z1-.15,z1+.05,.08,'ashlar'); cone_roof(m,c,r,z1,ch,kind,seg=14,over=.18)
# ------------------------------------------------------------------ gothic kit
def statue(m,x,y,z,h,mat='ashlar'):
    if LOD[0]:
        s=h/2.
        with m.at(T((x,y,z),0,(s,s,s))): m.lathe([(.27,0),(.20,.9),(.24,1.42),(.07,1.62),(.10,1.78),(0,1.96)],9,mat)
        return
    """draped standing figure"""
    s=h/2.; r=m.r
    with m.at(T((x,y,z),r.uniform(-.3,.3),(s,s,s))):
        n=12; P=[(.27,0),(.25,.25),(.21,.75),(.19,1.05),(.23,1.35),(.24,1.5),(.13,1.62),(.07,1.67)]; ph=r.uniform(0,6)
        for (r0,z0),(r1,z1) in zip(P[:-1],P[1:]):
            for i in range(n):
                a,b=2*math.pi*i/n,2*math.pi*(i+1)/n; w=lambda aa,zz:1+.13*math.sin(aa*5+zz*2+ph)*(zz<1.3); q=lambda aa,rr,zz:V(rr*w(aa,zz)*math.cos(aa)*1.05,rr*w(aa,zz)*math.sin(aa)*.8,zz)
                m.poly([q(a,r0,z0),q(b,r0,z0),q(b,r1,z1),q(a,r1,z1)],mat,smooth=True)
        m.lathe([(.0,1.62),(.085,1.68),(.105,1.78),(.09,1.88),(.04,1.95),(0,1.96)],10,mat)
        for sg in(-1,1): m.obox((sg*.22,0,1.45),(sg*.27,-.08,1.12),.10,.10,mat,grain=False); m.obox((sg*.27,-.08,1.14),(sg*.08,-.24,1.2),.08,.08,mat,grain=False)
def niche(m,f,u,z,h=1.9):
    sb(m,f,u-.42,u+.42,z-.25,z,.42,'ashlar'); p=f(u,z,-.24); statue(m,p[0],p[1],z,h); sb(m,f,u-.42,u+.42,z+h+.12,z+h+.3,.45,'ashlar'); q=[f(u-.42,z+h+.3,-.45),f(u+.42,z+h+.3,-.45),f(u,z+h+1.25,-.1)]; m.poly(q,'ashlar'); m.poly([q[1],f(u+.42,z+h+.3,0),q[2]],'ashlar'); m.poly([f(u-.42,z+h+.3,0),q[0],q[2]],'ashlar')
def pinnacle(m,x,y,z,s,h,mat='ashlar',gab=True,a=0.,shaft=0.):
    """square pinnacle: optional shaft, gablets, crocketed spirelet and finial"""
    with m.at(T((x,y,z),a)):
        z0=0
        if shaft: m.box((-s/2,-s/2,0),(s/2,s/2,shaft),mat,skip='d'); z0=shaft
        if gab:
            g=s*.95
            for k in range(4):
                with m.at(T((0,0,z0),k*math.pi/2)): m.poly([V(-s*.56,-s*.56,0),V(s*.56,-s*.56,0),V(0,-s*.56,g)],mat); m.poly([V(-s*.56,-s*.56,0),V(0,-s*.56,g),V(0,0,g)],mat); m.poly([V(0,-s*.56,g),V(s*.56,-s*.56,0),V(0,0,g)],mat)
            z0+=g*.25
        b=s*.40; T_=V(0,0,z0+h)
        for k in range(4):
            c0,c1=[V(b*math.cos(math.pi/4+j*math.pi/2)*1.414,b*math.sin(math.pi/4+j*math.pi/2)*1.414,z0) for j in(k,k+1)]; m.poly([c0,c1,T_],mat)
            for t in (np.arange(.14,.95,max(.07,.42*s/h)) if not LOD[0] else ()): p=c0*(1-t)+T_*t; q=min(.075*s,.10)*(1.15-t*.6)+.012; m.box(p-q,p+q*1.2,mat,skip='d')
        if not LOD[0]: m.lathe([(.05*s,z0+h-.12*s),(.17*s,z0+h),(.05*s,z0+h+.12*s),(.13*s,z0+h+.28*s),(0,z0+h+.5*s)],6,mat)
def buttress(m,f,u,z0,H,w,steps,mat,cap=True):
    """stepped buttress on mapped wall f; steps=[(ztop,projection),...]"""
    zb=z0
    for i,(zt,pr) in enumerate(steps):
        sb(m,f,u-w/2,u+w/2,zb,zt,pr,mat); nx=steps[i+1][1] if i+1<len(steps) else (0. if cap else pr); h=(pr-nx)*1.15
        if h>.02: a,b,c,d=f(u-w/2-.05,zt,-pr-.05),f(u+w/2+.05,zt,-pr-.05),f(u+w/2+.05,zt+h,-nx),f(u-w/2-.05,zt+h,-nx); m.poly([a,b,c,d],'ashlar',wx=[(9,0,0)]*4); m.poly([b,f(u+w/2+.05,zt,-nx),c],'ashlar'); m.poly([f(u-w/2-.05,zt,-nx),a,d],'ashlar')
        zb=zt
def balustrade(m,f,u0,u1,z,h=1.15,mat='ashlar',over=.12):
    n=max(1,int(round((u1-u0)/(.62 if not LOD[0] else 1.0)))); s=(u1-u0)/n; d0,d1=-over-.02,-over+.16
    bar(m,f,(u0,z+.08),(u1,z+.08),.16,d0,d1,mat); bar(m,f,(u0,z+h),(u1,z+h),.17,d0-.04,d1+.04,mat)
    for i in range(n+1): bar(m,f,(u0+i*s,z+.1),(u0+i*s,z+h),.10,d0,d1,mat)
    for i in range(n if not LOD[0] else 0):
        A=arch('point',s-.1,3); c=u0+(i+.5)*s; zz=z+h*.52
        for a,b in zip(A[:-1],A[1:]): bar(m,f,(c+a[0],zz+a[1]*.9),(c+b[0],zz+b[1]*.9),.07,d0+.02,d1-.02,mat)
def gablet(m,f,u,z,w,h,mat='ashlar',pr=.35,crock=True):
    a,b,c=f(u-w/2,z,-pr),f(u+w/2,z,-pr),f(u,z+h,-pr); m.poly([a,b,c],mat,wx=[(9,1,0)]*3)
    bar(m,f,(u-w/2-.1,z-.05),(u,z+h+.1),.3,-pr-.14,0,mat); bar(m,f,(u,z+h+.1),(u+w/2+.1,z-.05),.3,-pr-.14,0,mat)
    if crock and not LOD[0]:
        for s in(-1,1):
            for t in np.arange(.1,.95,.13): p=f(u+s*w/2*(1-t),z+h*t+.28,-pr+.05); m.box(p-.13,p+.13,mat)
    p=f(u,z+h,-pr); pinnacle(m,p[0],p[1],p[2]+.1,.5,1.1,mat,gab=False)
def portal(m,f,u,w,h,z,depth=2.2,orders=5,mat='ashlar',gab=7.,opened=False):
    """deeply splayed portal: nested archivolts, jamb statues, tympanum, trumeau. The wall must have an 'open' op of size w x h at (u,z)"""
    st=min(w*.085,w*.3/orders); A0=arch('point',w,9); rise=max(y for _,y in A0)
    for k in range(orders):
        ww=w-2*st*k; A=arch('point',ww-st,9 if not LOD[0] else 4); zs=z+h-rise; d0=depth*k/orders; d1=depth*(k+1)/orders+.05; P=[(u-ww/2+st/2,z+1.1)]+[(u+x,zs+y) for x,y in A]+[(u+ww/2-st/2,z+1.1)]
        for a,b in zip(P[:-1],P[1:]): bar(m,f,a,b,st*1.04,d0,d1,mat)
        if k%2==0 and not LOD[0]:
            for a in A[1:-1:1]: p=f(u+a[0],zs+a[1],d0-.02); m.box(p-V(.13,.13,.2),p+V(.13,.13,.2),mat)
        for s in(-1,1):
            x=u+s*(ww/2-st*.5); sb(m,f,x-st*.55,x+st*.55,z,z+1.1,-(d0-.05) if d0>.05 else .06,mat,deep=.6)
            if k<orders-1: p=f(x,z,d0+.02); statue(m,p[0],p[1],z+1.12,min(2.3,(h-rise-1.6)))
    iw=w-2*st*orders; zs=z+h-rise; Ai=arch('point',iw,9); dz=4.3 if h>8 else h*.5; tz=min(zs+.2,z+dz); face=[f(u-iw/2,tz,depth),f(u+iw/2,tz,depth)]+[f(u+x,zs+y,depth) for x,y in Ai[::-1]]; m.poly(face,mat,wx=[(9,1,.1)]*len(face))
    bar(m,f,(u-iw/2,tz),(u+iw/2,tz),.35,depth-.18,depth,mat)
    for j,(zz,nn) in enumerate(((tz+.25,int(iw/.42)),(tz+1.45,int(iw/.6)),(tz+2.7,max(1,int(iw/1.3))))):
        half=np.interp(zz+.9-zs,[a[1] for a in Ai[:len(Ai)//2+1]],[-a[0] for a in Ai[:len(Ai)//2+1]]) if zz+.9>zs else iw/2
        for i in range(nn): 
            x=u+(i-(nn-1)/2)*(2*half*.82/max(nn,1)); p=f(x,zz,depth-.12); statue(m,p[0],p[1],zz,1.02 if j<2 else 1.5,mat)
    d=[f(u-iw/2,z,depth),f(u+iw/2,z,depth),f(u+iw/2,tz,depth),f(u-iw/2,tz,depth)]; m.poly(d,'door',uv=[(0,0),(iw,0),(iw,tz-z),(0,tz-z)],wx=[(3,2,.1)]*4) if not opened else None
    if not opened: sb(m,f,u-.16,u+.16,z,tz,-(depth-.4),mat,deep=.4); p=f(u,z,depth-.5); statue(m,p[0],p[1],z+1.2,1.9)
    else:
        for s in(-1,1):                                                         # leaves folded back into the building
            e=u+s*(iw/2-.02); q=[f(e,z,depth+.02),f(e,z,depth+iw*.49),f(e,tz,depth+iw*.49),f(e,tz,depth+.02)]; e2=e-s*.11; k=[f(e2,z,depth+.02),f(e2,z,depth+iw*.49),f(e2,tz,depth+iw*.49),f(e2,tz,depth+.02)]; m.poly(q,'door',uv=[(0,0),(iw*.47,0),(iw*.47,tz-z),(0,tz-z)]); m.poly(k[::-1],'door',uv=[(0,0),(iw*.47,0),(iw*.47,tz-z),(0,tz-z)]); [m.poly([q[a],q[b],k[b],k[a]],'timber') for a,b in((1,2),(2,3))]
    for s in(-1,1):
        for zz in((z+.5,z+1.9,z+3.2) if not opened else ()): sb(m,f,*sorted((u+s*.2,u+s*(iw/2-.05))),zz,zz+.09,-(depth-.03),'iron',deep=.03)
    if gab: gablet(m,f,u,z+h+.35,w*1.12,gab,mat)
def flyer(m,p_in,zi,p_out,zo,mat='cath',w=.75,n=8):
    if LOD[0]: n=4
    """flying buttress: quarter arch rising from outer pier (p_out,zo) to the clerestory (p_in,zi)"""
    a,b=np.asarray(p_out,float),np.asarray(p_in,float); d=b-a; L=np.linalg.norm(d); d/=L; s=V(-d[1],d[0],0)*w/2; low=[];up=[]
    for i in range(n+1):
        t=i/n; x=a+d*L*t; zl=zo+(zi-zo)*math.sin(t*math.pi/2)**1.0-.6*(1-t)-.9*0; zu=zo+1.5+(zi+1.1-zo-1.5)*t; low.append(V(x[0],x[1],min(zl,zu-.55))); up.append(V(x[0],x[1],zu))
    for i in range(n):
        for sg in(1,-1): q=[low[i]+s*sg,low[i+1]+s*sg,up[i+1]+s*sg,up[i]+s*sg]; m.poly(q[::-1] if sg>0 else q,mat,wx=[(12,.6,0)]*4)
        m.poly([low[i]+s,low[i+1]+s,low[i+1]-s,low[i]-s],mat,wx=[(12,.1,.4)]*4); e=1.25; m.poly([up[i]-s*e,up[i+1]-s*e,up[i+1]+s*e,up[i]+s*e],'ashlar',wx=[(12,0,0)]*4)
        for sg in(1,-1): m.poly([up[i]+s*sg*e,up[i+1]+s*sg*e,up[i+1]+s*sg*e-V(0,0,.18),up[i]+s*sg*e-V(0,0,.18)],'ashlar',wx=[(12,0,0)]*4)
def rose(m,f,u,z,R,d,mat='ashlar'):
    t=.17
    def ring(rr,w,k=36,d0=0.): 
        k=k if not LOD[0] else 14
        q=[(u+rr*math.cos(a),z+rr*math.sin(a)) for a in np.linspace(0,2*math.pi,k+1)]; [bar(m,f,a,b,w,d+d0,d+.3,mat) for a,b in zip(q[:-1],q[1:])]
    ring(R,.34,48,-.12); ring(R*.70,.13); ring(R*.22,.16,16)
    for i in range(12):
        a=2*math.pi*i/12; bar(m,f,(u+R*.22*math.cos(a),z+R*.22*math.sin(a)),(u+R*.68*math.cos(a),z+R*.68*math.sin(a)),t,d,d+.28,mat); c=a+math.pi/12; rc=R*.12; cx,cz=u+R*.575*math.cos(c),z+R*.575*math.sin(c)
        q=[(cx+rc*math.cos(b),cz+rc*math.sin(b)) for b in np.linspace(c-math.pi/2,c+math.pi/2,6 if not LOD[0] else 3)]; [bar(m,f,p,o,.10,d,d+.24,mat) for p,o in zip(q[:-1],q[1:])]
    for i in range(24 if not LOD[0] else 0):
        a=2*math.pi*(i+.5)/24; cx,cz=u+R*.85*math.cos(a),z+R*.85*math.sin(a); rc=R*.105; q=[(cx+rc*math.cos(b),cz+rc*math.sin(b)) for b in np.linspace(0,2*math.pi,9)]; [bar(m,f,p,o,.09,d,d+.22,mat) for p,o in zip(q[:-1],q[1:])]
# ------------------------------------------------------------------ cathedral of the Glacier Crown
def cathedral(m,inn):
    C=plan.CATH; Z=C['z']; from interiors import lining,cathedral_interior,dado,shafts; I='intstone'; SH=Mesh(956); SH.name='LightShafts'; inn.shafts=SH; SUN=np.array([-.80,-.42,.40]); SUN=SUN/np.linalg.norm(SUN)
    with m.at(T((C['x0'],C['y'],Z))),inn.at(T((C['x0'],C['y'],Z))):
        m.zg=0; bay=6.8; nw=6.6; aw=13.2; ha=12.2; hc=31.; hp=17.5; rt=46.; S='cath'       # half widths / heights
        tw=12.; xn=13.; nb=6; xt0=xn+nb*bay; tl=14.5; xt1=xt0+tl; cb=3; xa=xt1+cb*bay                    # west block, nave, transept, choir
        def longwall(x0,k,flip):
            """k bays from x0 eastwards; flip=+1 south side (y<0), -1 north"""
            yA,yC=-flip*aw,-flip*nw; L=k*bay; 
            fa=flat((x0,yA),(x0+L,yA)) if flip>0 else flat((x0+L,yA),(x0,yA)); fc=flat((x0,yC),(x0+L,yC)) if flip>0 else flat((x0+L,yC),(x0,yC))
            m.zg=0;m.top=ha
            oa=[op(bay*(i+.5),3.2,3.6,7.8,'point','tracery',.24,.55,lights=2,gmat='glass2') for i in range(k)]; wall(m,fa,0,L,-3,ha,S,oa); lining(inn,fa,L,0,ha,I,oa,.62); dado(inn,fa,L,.62); sb(m,fa,0,L,1.2,1.5,.16,'ashlar'); sb(m,fa,0,L,ha-.35,ha,.28,'ashlar'); balustrade(m,fa,0,L,ha,1.1)
            y0,y1=(yA+flip*.0,yC) ; q=[V(x0,yA,ha+.1),V(x0+L,yA,ha+.1),V(x0+L,yC,hp),V(x0,yC,hp)]; _s=q if flip>0 else [q[1],q[0],q[3],q[2]]
            from geo import _sheet; _sheet(m,*_s,'lead',.9,k*2,.02)
            m.zg=0; m.top=hc; shafts(SH,fc,[op(bay*(i+.5),hp+1.1,4.4,hc-hp-2.4,'point','open') for i in range(k)],SUN) if flip>0 else None; wall(m,fc,0,L,ha-1,hc,S,[op(bay*(i+.5),hp+1.1,4.4,hc-hp-2.4,'point','tracery',.24,.5,lights=4,gmat='glass4') for i in range(k)]); sb(m,fc,0,L,hp,hp+.3,.18,'ashlar'); sb(m,fc,0,L,hc-.4,hc,.35,'ashlar'); balustrade(m,fc,0,L,hc,1.25,over=.25)
            for i in range(k+1):
                x=x0+i*bay; u=(x-x0) if flip>0 else (x0+L-x); 
                if (i==0 and x0<20) : pass
                buttress(m,fa,u,-3,0,1.25,[(5.2,3.3),(ha+5.2,2.6)],S,cap=False); yo=yA-flip*1.35; m.box((x-.72,yo-1.4,ha+5.2),(x+.72,yo+1.4,ha+5.6),'ashlar'); pinnacle(m,x,yo,ha+5.6,1.5,5.4,shaft=2.6)
                sb(m,fc,u-.45,u+.45,hp-1,hc-.3,.5,S); 
                flyer(m,(x,yC-flip*.4),hc-6.8,(x,yo+flip*1.2),ha+2.9); flyer(m,(x,yC-flip*.4),hc-1.9,(x,yo+flip*1.2),ha+5.2,w=.6)
                pinnacle(m,x,yC-flip*.35,hc-.1,.55,2.4,shaft=1.3)
                if i<k: p=fa(u,ha-.2,-2.9); m.obox((p[0],p[1],ha+.2),(p[0],p[1]-flip*1.4,ha+.65),.28,.34,'ashlar',grain=False)
        for fl in(1,-1): longwall(xn,nb,fl); longwall(xt1,cb,fl)
        # roofs of the high vessel
        a=math.atan((rt-hc)/(nw)); z=hc+.25; rx=math.atan((rt-z)/nw)
        gable_roof(m,3,xa+.2,-nw,nw,z,rx,'slate','x',.1,0,.06,barge=False,rafters=False); gable_roof(m,xt0+tl/2-nw,xt0+tl/2+nw,-23.5,23.5,z,rx,'slate','y',.1,0,.06,barge=False,rafters=False)
        # transepts
        for fl in(1,-1):
            ye=-fl*24.; xm=xt0+tl/2; f=flat((xt0,ye),(xt1,ye)) if fl>0 else flat((xt1,ye),(xt0,ye)); m.zg=0;m.top=hc
            rw=op(tl/2,14.2,10.4,14.6,'point','stained',.35,1.0,mull=0,sill=False,gmat='rose2',rr=.78); wall(m,f,0,tl,-3,hc,S,[op(tl/2,-.0,5.2,8.2,'point','open',.0,1.7,sill=False),rw],seg=9); lining(inn,f,tl,0,hc,I,[op(tl/2,0,2.08,3.9,'rect','open',.2,.1,rr=.06),rw],1.76,seg=9); portal(m,f,tl/2,5.2,8.2,0,1.7,4,gab=5.4); rose(m,f,tl/2,14.2+8.2,4.55,.45); rose(inn,f,tl/2,14.2+8.2,4.55,1.0,'intstone'); 
            for i in range(6): bar(m,f,(tl/2-4.6+i*1.84,14.2),(tl/2-4.6+i*1.84,18.),.16,.45,.75,'ashlar')
            bar(m,f,(tl/2-5.2,18.1),(tl/2+5.2,18.1),.3,.4,.8,'ashlar'); sb(m,f,0,tl,12.9,13.2,.2,'ashlar'); sb(m,f,0,tl,hc-.4,hc,.35,'ashlar')
            hg=(rt-z)+1.2; m.zg=0; gable_wall(m,f,0,tl,hc,hg,S,[op(tl/2,hc+3.,2.4,4.4,'point','tracery',.2,.45,lights=2,sill=False)]); bar(m,f,(-.1,hc),(tl/2,hc+hg+.15),.5,-.25,.5,'ashlar'); bar(m,f,(tl/2,hc+hg+.15),(tl+.1,hc),.5,-.25,.5,'ashlar')
            for s in(-1,1):
                for t in np.arange(.08,.98,.09): p=f(tl/2+s*tl/2*(1-t),hc+hg*t+.4,-.1); m.box(p-.16,p+.16,'ashlar')
            p=f(tl/2,hc+hg,0); pinnacle(m,p[0],p[1],p[2]+.2,.8,2.2,gab=False); balustrade(m,f,0,tl,hc,1.2,over=.4)
            for x in(xt0,xt1):                                      # stair turrets with spirelets
                with m.at(T((x,ye,0),math.pi/8)):
                    m.zg=0;m.top=hc+7; m.lathe([(2.35,-3),(2.35,1.4),(2.1,1.6),(2.1,hc+6)],8,S,smooth=False); m.lathe([(2.1,hc+6),(2.4,hc+6.2),(2.4,hc+6.6),(2.0,hc+6.7),(.05,hc+15.5)],8,'ashlar',smooth=False)
                    for k in range(8): b=2*math.pi*(k+.5)/8-math.pi/8+math.pi/8; pinnacle(m,2.25*math.cos(2*math.pi*k/8),2.25*math.sin(2*math.pi*k/8),hc+6.5,.42,1.7,gab=False)
            for xs,(p,q) in ((xt0,((xt0,ye),(xt0,-fl*nw))),(xt1,((xt1,-fl*nw),(xt1,ye)))):      # transept side walls
                g=flat(q,p) if fl>0 and xs==xt0 else flat(p,q) if fl<0 and xs==xt0 else flat(q,p) if fl>0 else flat(p,q)
                if g(1,0,-1)[0]>xs and xs==xt0 or g(1,0,-1)[0]<xs and xs==xt1: g=flat(p,q) if g(0,0)[1]!=p[1] or g(0,0)[0]!=p[0] else flat(q,p)
                m.zg=0;m.top=hc; oa=[op(g.L*.62 if abs(g(0,0)[1])<10 else g.L*.38,hp+1.1,4.2,hc-hp-2.4,'point','tracery',.24,.5,lights=4,gmat='glass4'),op(g.L*.80 if abs(g(0,0)[1])<10 else g.L*.2,3.2,2.6,7.8,'point','tracery',.24,.5,lights=2,gmat='glass2'),op(3.35 if abs(g(0,0)[1])<10 else g.L-3.35,0,4.5,10.4,'point','open',0,.6,sill=False)]; wall(m,g,0,g.L,-3,hc,S,oa); lining(inn,g,g.L,0,hc,I,oa,.72); dado(inn,g,g.L,.72,skip=[(o['u'],o['w']) for o in oa if o['z']<1]); [sb(inn,(lambda g:lambda u,z,d=0.:g(g.L-u,z,.62-d))(g) if 0 else _in(g,.72),0,g.L,zz,zz+.26,.16,I) for zz in(12.25,17.25)]; sb(m,g,0,g.L,hc-.4,hc,.35,'ashlar'); balustrade(m,g,0,g.L,hc,1.2,over=.25)
        # apse: ambulatory + radiating chapels + flyers
        m.zg=0;m.top=hc; n=7; A=[-math.pi/2+math.pi*i/n for i in range(n+1)]; pt=lambda r,t:(xa+r*math.cos(t),r*math.sin(t))
        for i in range(n):
            f=flat(pt(nw,A[i]),pt(nw,A[i+1])); wall(m,f,0,f.L,ha-1,hc,S,[op(f.L/2,hp+1.1,f.L-1.1,hc-hp-2.4,'point','tracery',.2,.5,lights=2,gmat='glassA')]); sb(m,f,0,f.L,hc-.4,hc,.35,'ashlar'); balustrade(m,f,0,f.L,hc,1.2,over=.25)
            m.poly([V(*pt(nw+.1,A[i]),z),V(*pt(nw+.1,A[i+1]),z),V(xa,0,rt)],'roof_slate')
            f=flat(pt(aw,A[i]),pt(aw,A[i+1])); m.top=ha; mid=(A[i]+A[i+1])/2; oa=[op(f.L/2,3.2,2.8,7.6,'point','tracery',.22,.55,lights=2,gmat='glassB')] if i%2==0 else [op(f.L/2,0,4.3,8.3,'point','open',.0,.62,sill=False)]; wall(m,f,0,f.L,-3,ha,S,oa); lining(inn,f,f.L,0,ha,I,oa,.62); sb(m,f,0,f.L,ha-.35,ha,.28,'ashlar'); balustrade(m,f,0,f.L,ha,1.1)
            m.poly([V(*pt(aw,A[i]),ha+.1),V(*pt(aw,A[i+1]),ha+.1),V(*pt(nw,A[i+1]),hp),V(*pt(nw,A[i]),hp)],'lead')
            if i%2==1:                                                # radiating chapel
                c=pt(aw+1.6,mid); B2=[mid-math.pi*.62+math.pi*1.24*k/5 for k in range(6)]; rr=3.7; m.top=9
                for k in range(5): 
                    g=flat((c[0]+rr*math.cos(B2[k]),c[1]+rr*math.sin(B2[k])),(c[0]+rr*math.cos(B2[k+1]),c[1]+rr*math.sin(B2[k+1]))); oa=[op(g.L/2,2.6,1.6,5.2,'point','tracery',.18,.4,lights=2,gmat='glassA')] if k in(1,2,3) else (); wall(m,g,0,g.L,-3,9,S,oa); lining(inn,g,g.L,0,8.9,I,oa,.46); inn.poly([V(c[0],c[1],10.2),V(*g(g.L,0,.4)[:2],8.4),V(*g(0,0,.4)[:2],8.4)],'vaultstone'); sb(m,g,0,g.L,8.7,9,.2,'ashlar'); m.poly([V(*[c[0]+(rr+.25)*math.cos(B2[k]),c[1]+(rr+.25)*math.sin(B2[k])],9),V(c[0]+(rr+.25)*math.cos(B2[k+1]),c[1]+(rr+.25)*math.sin(B2[k+1]),9),V(c[0],c[1],13.5)],'roof_slate'); buttress(m,g,0,-3,0,.8,[(3.5,1.1),(7.6,.7)],S)
        for i in range(1,n):
            t=A[i]; po=pt(aw+3.2,t); with_=T((po[0],po[1],0),t); 
            with m.at(with_): m.box((-1.9,-.6,-3),(1.5,.6,5.2),S); m.box((-1.3,-.6,5.2),(1.3,.6,ha+5.2),S); m.box((-1.4,-.7,ha+5.2),(1.4,.7,ha+5.6),'ashlar')
            pinnacle(m,po[0],po[1],ha+5.6,1.5,5.4,shaft=2.6,a=t); flyer(m,pt(nw+.4,t),hc-6.8,pt(aw+2.,t),ha+2.9); flyer(m,pt(nw+.4,t),hc-1.9,pt(aw+2.,t),ha+5.2,w=.6)
        # west front ------------------------------------------------
        m.zg=0; yb=14.6; f=flat((0,yb),(0,-yb)); c=yb; m.top=22.
        W_=[op(c,0,8.4,12.4,'point','open',.0,2.8,sill=False),op(c-9.4,0,5.6,8.8,'point','open',0,2.2,sill=False),op(c+9.4,0,5.6,8.8,'point','open',0,2.2,sill=False)]
        wall(m,f,0,2*yb,-3,20.5,S,W_,seg=9); lining(inn,f,2*yb,0,12.,I,[op(c,0,3.36,4.3,'rect','open',.25,.1,rr=.06),op(c-9.4,0,2.24,4.1,'rect','open',.2,.1,rr=.06),op(c+9.4,0,2.24,4.1,'rect','open',.2,.1,rr=.06)],2.86); portal(m,f,c,8.4,12.4,0,2.8,6,gab=7.6,opened=True); [portal(m,f,c+s*9.4,5.6,8.8,0,2.2,5,gab=5.6) for s in(-1,1)]
        for s in(-1,1): wall(m,flat((0,-yb),(xn,-yb)) if s>0 else flat((xn,yb),(0,yb)),0,xn,-3,20.5,S,[op(xn/2,3.2,3.4,7.4,'point','tracery',.24,.5,lights=2,gmat='glass2')]); lining(inn,flat((0,-yb),(xn,-yb)) if s>0 else flat((xn,yb),(0,yb)),xn,0,12.,I,[op(xn/2,3.2,3.4,7.4,'point','tracery',.24,.5)],.62)
        g=flat((xn,-yb),(xn,yb)); wall(m,g,0,2*yb,ha,46,S,[op(yb,ha+.02,11.9,18.3,'point','open',0,.3,sill=False)],seg=9)
        sb(m,f,0,2*yb,20.2,20.7,.4,'ashlar'); balustrade(m,f,0,2*yb,20.7,1.2,over=.3)
        f2=flat((1.0,6.2),(1.0,-6.2)); m.top=36; wall(m,f2,0,12.4,20.5,36.5,S,[op(6.2,21.6,10.2,13.4,'point','stained',.35,.9,mull=0,sill=False,gmat='rose1')],seg=9); lining(inn,f2,12.4,11.9,40.,I,[op(6.2,21.6,10.2,13.4,'point','open',.3,.1,rr=.1)],.98,seg=9); rose(m,f2,6.2,21.6+7.0,4.6,.4); rose(inn,f2,6.2,21.6+7.0,4.6,.90,'intstone'); sb(m,f2,0,12.4,36.2,36.6,.35,'ashlar')
        for i in range(9): u=.9+i*1.32; niche(m,f2,u,37.4,2.2)                         # gallery of kings
        wall(m,f2,0,12.4,36.5,41.4,S); sb(m,f2,0,12.4,41.1,41.5,.45,'ashlar'); balustrade(m,f2,0,12.4,41.5,1.3,over=.4); wall(m,flat((xn-1,-6.2),(xn-1,6.2)),0,12.4,36,41.4,S); m.poly([V(1,-6.2,41.4),V(xn,-6.2,41.4),V(xn,6.2,41.4),V(1,6.2,41.4)],'lead')
        gablet(m,f2,6.2,41.6,8.,6.8)
        def wtower(s,H,done):
            y0,y1=(-yb,-6.2) if s<0 else (6.2,yb); x0,x1=0.,xn-1.2; F=[flat((x0,y0),(x1,y0)),flat((x1,y0),(x1,y1)),flat((x1,y1),(x0,y1)),flat((x0,y1),(x0,y0))]; m.zg=0; m.top=H
            for k,g in enumerate(F):
                L=g.L; O=[op(L/2,23,3.2,10.5,'point','tracery',.24,.6,lights=2)] if k in(0,2,3) else []; O+=[op(L/2+q*1.75,43.,2.1,13.2,'point','louver',.26,.9,sill=False) for q in(-1,1)] if H>58 else ([op(L/2+q*1.75,43.,2.1,min(13.2,H-44.5),'rect','open',.2,.9,sill=False) for q in(-1,1)])
                wall(m,g,0,L,20.5,H,S,O)
                for o in O:
                    if o['fill']=='louver':
                        for zz in np.arange(43.6,53.5,.62): q=[g(o['u']-1.05,zz,.25),g(o['u']+1.05,zz,.25),g(o['u']+1.05,zz+.42,.75),g(o['u']-1.05,zz+.42,.75)]; m.poly(q,'plank')
                        bar(m,g,(o['u'],43.),(o['u'],55.6),.14,.12,.3,'ashlar')
                for zz in(35.6,41.2): sb(m,g,0,L,zz,zz+.35,.3,'ashlar')
                for u in(.95,L-.95): buttress(m,g,u,20.5 if k else 20.5,0,1.7,[(34,1.5),(41,1.15),(min(H-2,54),.8)],S)
                if done and k!=1: gablet(m,g,L/2,57.2,5.8,4.4)
            for x in(x0,x1): 
                for y in(y0,y1): pass
            if done:
                for g in F: sb(m,g,0,g.L,H-.4,H,.45,'ashlar'); balustrade(m,g,-.4,g.L+.4,H,1.4,over=.4)
                xc,yc=(x0+x1)/2,(y0+y1)/2; m.poly([V(x0,y0,H),V(x1,y0,H),V(x1,y1,H),V(x0,y1,H)],'lead')
                for x in(x0+.6,x1-.6):
                    for y in(y0+.6,y1-.6): pinnacle(m,x,y,H,1.7,7.,shaft=3.4)
                with m.at(T((xc,yc,0),math.pi/8)): 
                    m.top=H+7; m.lathe([(3.7,H),(3.7,H+6),(4.0,H+6.2),(4.0,H+6.7)],8,S,smooth=False); m.top=H+30
                    R0,Hs=3.7,27.; m.lathe([(R0,H+6.7),(.12,H+6.7+Hs)],8,S,smooth=False)
                    for k in range(8):
                        b=2*math.pi*k/8; 
                        for t in np.arange(.04,.97,.045): rr=R0*(1-t)+.12*t; p=V(rr*math.cos(b),rr*math.sin(b),H+6.7+Hs*t); q=.17*(1-t*.5); m.box(p-q,p+q,'ashlar')
                        d=b+math.pi/8; pinnacle(m,3.95*math.cos(b),3.95*math.sin(b),H+6.6,.55,2.6,gab=False,a=b)
                        with m.at(T((0,0,0),d)):
                            q=[V(3.55,-.62,H+.9),V(3.55,.62,H+.9),V(3.55,.62,H+4.3),V(3.55,0,H+5.4),V(3.55,-.62,H+4.3)]; m.poly(q,'dark')
                    m.lathe([(.1,H+33.6),(.32,H+34),(.1,H+34.4),(.05,H+36.6),(0,H+36.7)],8,'gold')
            else: scaffold(m,x0,x1,y0,y1,H-15,H+4.2); treadcrane(m,(x0+x1)/2,(y0+y1)/2,H)
        wtower(-1,60,True); wtower(1,51.5,False)
        for y in(-yb,-6.2,6.2,yb):                                     # great west buttresses
            u=yb-y; buttress(m,f,u,-3,0,2.,[(9.5,2.6),(20.5,2.)],S,cap=False); p=f(u,20.5,-1.0); pinnacle(m,p[0],p[1],20.5,1.6,5.,shaft=3.)
        for i in range(7): m.box((-1.1-.42*(7-i),-yb-1.8-.42*(7-i),-3),(3,yb+1.8+.42*(7-i),-1.1+.157*(i+1)*1.0),'stairstone',skip='d')
        SH.P=[p+V(C['x0'],C['y'],Z) for p in SH.P]
        cathedral_interior(inn,dict(bay=bay,nw=nw,aw=aw,ha=ha,hc=hc,hp=hp,xn=xn,nb=nb,xt0=xt0,xt1=xt1,tl=tl,cb=cb,xa=xa,yb=yb))
        # crossing fleche
        xm=xt0+tl/2; 
        with m.at(T((xm,0,0),math.pi/8)):
            m.lathe([(3.3,rt-5),(3.0,rt+1.5),(3.25,rt+1.8),(2.5,rt+2.),(2.35,rt+8.4),(2.7,rt+8.7),(2.0,rt+9.),(.09,rt+31)],8,'lead',smooth=False); m.lathe([(.08,rt+30.8),(.3,rt+31.2),(.07,rt+31.7),(.04,rt+34),(0,rt+34)],8,'gold')
            for k in range(8):
                b=2*math.pi*k/8; pinnacle(m,2.6*math.cos(b),2.6*math.sin(b),rt+8.6,.4,2.6,'lead',gab=False); d=b+math.pi/8
                with m.at(T((0,0,0),d)): m.poly([V(2.24,-.5,rt+2.6),V(2.24,.5,rt+2.6),V(2.2,.5,rt+6.4),V(2.18,0,rt+7.6),V(2.2,-.5,rt+6.4)],'dark'); [m.obox((2.0-t*1.87+.02,0,rt+9+22*t),(2.0-t*1.87+.17,0,rt+9+22*t+.2),.12,.12,'lead',grain=False) for t in np.arange(.05,.95,.07)]
def _in(g,D):
    h=lambda u,z,d=0.:g(g.L-u,z,D-d); h.round=g.round; h.L=g.L; return h
def scaffold(m,x0,x1,y0,y1,z0,z1):
    """medieval pole scaffold with wattle platforms"""
    r=m.r; o=1.35
    P=[]; 
    for (xa,ya),(xb,yb) in (((x0-o,y0-o),(x1+o,y0-o)),((x1+o,y0-o),(x1+o,y1+o)),((x1+o,y1+o),(x0-o,y1+o)),((x0-o,y1+o),(x0-o,y0-o))):
        n=5; 
        for i in range(n): t=i/n; x,y=xa+(xb-xa)*t,ya+(yb-ya)*t; m.obox((x,y,z0-1),(x+r.uniform(-.1,.1),y+r.uniform(-.1,.1),z1+r.uniform(0,1.4)),.14,.14,'timber_lt')
        d=norm(V(xb-xa,yb-ya,0)); inn=V(-d[1],d[0],0)
        for z in np.arange(z0,z1,2.1):
            m.obox((xa,ya,z),(xb,yb,z+r.uniform(-.08,.08)),.11,.11,'timber_lt'); m.obox((xa,ya,z+1.),(xb,yb,z+1.),.08,.08,'timber_lt')
            a,b=V(xa,ya,z+.08),V(xb,yb,z+.08); m.poly([a,b,b+inn*1.1,a+inn*1.1],'roughwood',grain=d)
            for i in range(n): p=a+(b-a)*(i+.5)/n; m.obox(p-V(0,0,.05),p+inn*1.4-V(0,0,.05),.09,.09,'timber_lt')
        m.obox((xa,ya,z0),(xa+(xb-xa)*.5,ya+(yb-ya)*.5,z1),.1,.1,'timber_lt')
def treadcrane(m,x,y,z):
    with m.at(T((x,y,z),.5)):
        for sx in(-1,1):
            for sy in(-1,1): m.obox((sx*2,sy*1.6,-.5),(sx*.5,sy*.6,5.4),.28,.28,'timber')
        m.obox((-3.4,0,4.6),(5.6,0,8.6),.34,.4,'timber'); m.obox((0,0,5.),(3.2,0,7.2),.2,.2,'timber'); m.obox((5.5,0,8.5),(5.5,0,-1.5),.04,.04,'cloth_linen',up=(0,1,0)); m.box((5.1,-.45,-2.3),(5.9,.45,-1.5),'ashlar')
        with m.at(T((-.2,0,2.1),0,(1,1,1),math.pi/2)): 
            for zz in(-.7,.7): 
                q=[(1.9*math.cos(a),1.9*math.sin(a)) for a in np.linspace(0,2*math.pi,17)]
                for a,b in zip(q[:-1],q[1:]): m.obox((a[0],a[1],zz),(b[0],b[1],zz),.18,.12,'timber')
                for k in range(4): a=math.pi*k/4; m.obox((-1.9*math.cos(a),-1.9*math.sin(a),zz),(1.9*math.cos(a),1.9*math.sin(a),zz),.12,.1,'timber')
            m.lathe([(1.85,-.7),(1.85,.7)],16,'roughwood',smooth=False)
        m.poly([V(-2.6,-2.2,0.05),V(2.6,-2.2,.05),V(2.6,2.2,.05),V(-2.6,2.2,.05)],'roughwood',grain=(1,0,0))
        gable_roof(m,-2.6,2.6,-1.9,1.9,4.6,math.radians(42),'shingle','x',.3,.3,.03)
# ------------------------------------------------------------------ Upper Castle
def range_(m,p0,p1,dep,z0,z1,zg,mat='castle',kind='slate',win='hall',pitch=58,dorm=0,butt=False,inn=None,ext=(7.2,40.8)):
    """palace range standing on p0->p1 (outer face right of the direction)"""
    a=math.atan2(p1[1]-p0[1],p1[0]-p0[0]); L=math.dist(p0,p1)
    with m.at(T((p0[0],p0[1],0),a)):
        F=[flat((0,0),(L,0)),flat((L,0),(L,dep)),flat((L,dep),(0,dep)),flat((0,dep),(0,0))]; m.zg=zg; m.top=z1; H=z1-zg
        for k,f in enumerate(F):
            l=f.L; O=[]
            if k in(0,2):
                if win=='hall': 
                    n=int(l/6.4); O=[op(l*(i+.5)/n,zg+H*.42,3.3,H*.50,'point','tracery',.26,.7,lights=3) for i in range(n)]+[op(l*(i+.5)/n,zg+1.8,1.0,2.2,'round','glass',.18,.5) for i in range(n)]
                else:
                    n=int(l/4.4); O=[op(l*(i+.5)/n,zg+2+j*5.,1.35,2.5,'point' if j else 'round','tracery' if j else 'glass',.2,.5,lights=2) for i in range(n) for j in range(int((H-3)/5.))]
            if inn is not None and k in(0,2):                               # state room: painted glass, a door to the court, inner wall faces
                O=[dict(o,gmat='hallglass',r=.72) for o in O]; Od=[o for o in O if not(k==2 and o['z']<zg+3 and abs(o['u']-l*1.5/n)<.1)]; O=Od+([op(l*1.5/n,zg+.0,2.4,4.3,'point','open',.3,.76,sill=False,proud=.1)] if k==2 else [])
                from interiors import lining
                with inn.at(T((p0[0],p0[1],0),a)):
                    x0_,x1_=ext if k==0 else (L-ext[1],L-ext[0]); f3=(lambda f,x0_:lambda u,z,d=0.:f(u+x0_,z,d))(f,x0_); f3.round=False; f3.L=x1_-x0_; lining(inn,f3,x1_-x0_,zg,z1-.2,'hallplaster',[dict(o,u=o['u']-x0_) for o in O if x0_+.9<o['u']<x1_-.9],.75)
                if k==0: ops_s=[o for o in O if o['z']>zg+3]
                else: ops_n=O
            wall(m,f,0,l,z0 if k==0 else zg-3,z1,mat,O,dz=5); sb(m,f,0,l,z1-.45,z1,.32,'ashlar'); sb(m,f,0,l,zg+H*.36,zg+H*.36+.28,.16,'ashlar')
            if k in(0,2): balustrade(m,f,0,l,z1,1.2,over=.3)
            if butt and k in(0,2):
                n=int(l/6.4)
                for i in range(n+1): u=min(max(l*i/n,.7),l-.7); buttress(m,f,u,z0 if k==0 else zg-3,0,1.2,[(zg+H*.36,1.8),(z1-2.5,1.2)],mat); p=f(u,z1,-.5); pinnacle(m,p[0],p[1],z1,.95,3.6,shaft=1.6)
        t=math.tan(math.radians(pitch)); rh=dep/2*t
        if inn is not None:
            from interiors import hall_interior
            with inn.at(T((p0[0],p0[1],0),a)): hall_interior(inn,ext[0],ext[1],dep,zg,z1,rh,ops_s,ops_n,L)
        for f in(F[1],F[3]): gable_wall(m,f,0,dep,z1,rh,mat,[op(dep/2,z1+1.4,1.3,2.8,'point','tracery',.18,.4,lights=2)])
        gable_roof(m,.35,L-.35,.4,dep-.4,z1+.15,math.radians(pitch),kind,'x',.15,0,.10,barge=False,rafters=False)
        for f,s in((F[0],1),(F[2],-1)):
            for i in range(dorm):
                u=L*(i+.5)/dorm; w=2.; x=f(u,0)[0]
                with m.at(T((x,1.0 if s>0 else dep-1.0,z1),0 if s>0 else math.pi)):
                    g=flat((-w/2,0),(w/2,0)); hh=3.; wall(m,g,0,w,0,hh,'ashlar',[op(w/2,.7,1.1,2.,'point','tracery',.12,.25,lights=2,sill=False)]); [m.poly(q_ if sg>0 else q_[::-1],'ashlar') for sg in(-1,1) for q_ in([V(sg*w/2,0,max(0,.45)),V(sg*w/2,0,hh),V(sg*w/2,(hh-.15)/t-.55,hh)],)]; gablet(m,g,w/2,hh,w+.2,2.4,pr=.1); gable_roof(m,-w/2,w/2,0,3.0,hh,math.atan(2.1),kind,'y',.1,0,0,barge=False,rafters=False); [pinnacle(m,q,.0,hh-.6,.4,1.7,gab=False) for q in(-w/2,w/2)]
        for i in range(max(1,int(L/14))): chimney(m,L*(i+.72)/max(1,int(L/14)),dep*.5+.9,z1+rh*.5,z1+rh+2.4,1.9,.8,'stoneA',3)
def great_keep(m,cx,cy,w,z0,zg,H,mat='keep'):
    h=w/2; m.zg=zg
    def wins(k,L): 
        O=[]
        for j,z in enumerate((zg+9,zg+17,zg+25.5,zg+34)): O+=[op(L*(i+1)/4,z,1.5 if j else .9,4.2 if j>1 else 3.2,'point','tracery',.22,.7,lights=2) for i in range(3) if j or i==1]
        return O
    zt=sqtower(m,cx-h,cx+h,cy-h,cy+h,z0,zg+H,zg,mat,False,wins=wins,over=.9)
    F=[flat((cx-h,cy-h),(cx+h,cy-h)),flat((cx+h,cy-h),(cx+h,cy+h)),flat((cx+h,cy+h),(cx-h,cy+h)),flat((cx-h,cy+h),(cx-h,cy-h))]
    for f in F:
        for z in(7.4,15.5,24,32.6): sb(m,f,0,f.L,zg+z,zg+z+.32,.2,'ashlar')
        for u in(w*.375,w*.625): buttress(m,f,u,z0,0,1.7,[(zg+16,1.3),(zg+33,.9),(zg+H-4,.6)],mat)
        if f is F[0] or f is F[1]: banner(m,f,w*.5,zg+H-3.4,2.8,13.)
    for sx in(-1,1):
        for sy in(-1,1): rtower(m,(cx+sx*h,cy+sy*h),3.7,z0,zg+H+5,zg,mat,'cone',11,'slate',windows=2,face=math.atan2(sy,sx)-math.pi,over=.5)
    i=2.4; m.zg=zg; block(m,cx-h+i,cx+h-i,cy-h+i,cy+h-i,zt,zt+4.6,mat,{k:[op((w-2*i)*(j+.5)/4,zt+1.2,1.2,2.5,'point','tracery',.18,.4,lights=2) for j in range(4)] for k in 'frbl'}); pyramid_roof(m,cx-h+i,cx+h-i,cy-h+i,cy+h-i,zt+4.6,17.,'slate',.6,ridge_len=5.)
    for sx in(-1,1): chimney(m,cx+sx*4.6,cy+2,zt+6,zt+19,2.2,1.1,'stoneA',3)
    banner_pole(m,cx,cy,zt+21,9,.4,w=5.)
def chapel(m,x0,y,z,L=30,w=10.6,h=19.5,inn=None):
    """royal chapel: a glass cage of buttresses, apse to the east"""
    S='cath'; hw=w/2; n=5; bay=(L-6)/n; from interiors import lining,chapel_interior; I='gildstone'
    with m.at(T((x0,y,z))),inn.at(T((x0,y,z))):
        m.zg=0;m.top=h
        for fl in(1,-1):
            f=flat((0,-hw),(n*bay,-hw)) if fl>0 else flat((n*bay,hw),(0,hw)); oa=[op(bay*(i+.5),5.6,3.3,12.6,'point','tracery',.22,.6,lights=2,gmat='glassC') for i in range(n)]; lining(inn,f,n*bay,0,h,I,oa,.67,fm='gold',fr=.09); wall(m,f,0,n*bay,-4,h,S,oa+[op(bay*(i+.5),1.3,1.6,2.6,'point','glass',.16,.4) for i in range(n)]); sb(m,f,0,n*bay,4.7,5.,.2,'ashlar'); sb(m,f,0,n*bay,h-.3,h,.3,'ashlar'); balustrade(m,f,0,n*bay,h,1.1,over=.2)
            for i in range(n+1): u=i*bay; buttress(m,f,u,-4,0,1.,[(4.8,1.9),(h-.5,1.35)],S,cap=False); p=f(u,h,-.75); pinnacle(m,p[0],p[1],h-.5,1.05,4.2,shaft=1.8); gablet(m,f,min(max((i+.5)*bay,0),n*bay-bay/2),h+.1,2.6,2.6,pr=.25) if i<n else None
        A=[-math.pi/2+math.pi*i/5 for i in range(6)]; xe=n*bay
        for i in range(5):
            p,q=[(xe+hw*math.cos(a),hw*math.sin(a)) for a in A[i:i+2]]; f=flat(p,q); oa=[op(f.L/2,5.6,f.L-1.1,12.6,'point','tracery',.18,.6,lights=2,gmat='glassD')]; lining(inn,f,f.L,0,h,I,oa,.67,fm='gold',fr=.09); wall(m,f,0,f.L,-4,h,S,oa); sb(m,f,0,f.L,h-.3,h,.3,'ashlar'); balustrade(m,f,0,f.L,h,1.1,over=.2); m.poly([V(p[0],p[1],h),V(q[0],q[1],h),V(xe,0,h+9.5)],'roof_slate')
            if i: a=A[i]; c=(xe+(hw+.7)*math.cos(a),(hw+.7)*math.sin(a)); 
            if i:
                with m.at(T((c[0],c[1],0),a)): m.box((-.9,-.5,-4),(.9,.5,h-.5),S)
                pinnacle(m,c[0],c[1],h-.5,1.05,4.2,shaft=1.8,a=a)
        f=flat((0,hw),(0,-hw)); rw=op(hw,8.6,7.,8.6,'point','stained',.25,.6,mull=0,sill=False,gmat='rose3',rr=.52); wall(m,f,0,w,-4,h,S,[op(hw,0,3.2,5.,'point','open',0,1.1,sill=False),rw],seg=8); lining(inn,f,w,0,h,I,[op(hw,0,1.60,2.4,'rect','open',.2,.1,rr=.06),rw],1.14,seg=8,fm='gold'); chapel_interior(inn,L,w,h,n,bay); portal(m,f,hw,3.2,5.,0,1.1,3,gab=3.,opened=True); rose(m,f,hw,8.6+4.7,3.05,.2); rose(inn,f,hw,8.6+4.7,3.05,.6,'gold'); gable_wall(m,f,0,w,h,9.5,S); 
        gable_roof(m,.2,xe,-hw,hw,h+.1,math.atan(9.5/hw),'slate','x',.05,0,.04,barge=False,rafters=False)
        for yy in(-hw,hw): 
            with m.at(T((0,yy,0),math.pi/8)): m.lathe([(1.2,-4),(1.2,h+4),(1.4,h+4.2),(1.1,h+4.5),(.04,h+11)],8,'ashlar',smooth=False)
        with m.at(T((n*bay*.5,0,0),math.pi/8)): m.lathe([(1.5,h+7),(1.4,h+10.5),(1.6,h+10.8),(1.1,h+11),(1.05,h+14.5),(1.3,h+14.7),(.9,h+15),(.05,h+31)],8,'lead',smooth=False); m.lathe([(.05,h+30.8),(.22,h+31.2),(.04,h+31.6),(0,h+33.4)],8,'gold'); [pinnacle(m,1.25*math.cos(k*math.pi/4),1.25*math.sin(k*math.pi/4),h+14.6,.28,1.8,'lead',gab=False) for k in range(8)]
def upper_castle():
    out=[]; O=plan.CASTLE_OUT; n=len(O); r=np.random.default_rng(11); g0=67.
    if np.sum(O[:,0]*np.roll(O[:,1],-1)-np.roll(O[:,0],-1)*O[:,1])<0: O=O[::-1]
    m=Mesh(901); m.name='Castle_OuterCurtain'
    P=[tuple(p) for p in O]; gate=(P[-1],P[0]) 
    ge=[i for i in range(n) if {tuple(O[i]),tuple(O[(i+1)%n])}=={(-92.,92.),(-86.,132.)}][0]
    HT={(-92.,92.):(5.2,85),(-128.,62.):(6.2,92),(-178.,58.):(7.4,97),(-228.,76.):(6.4,92),(-262.,112.):(7.,96),(-268.,156.):(6.4,90),(-240.,192.):(6.8,94),(-192.,208.):(5.6,88),(-142.,200.):(6.,90),(-104.,172.):(5.4,86),(-86.,132.):(5.2,85)}
    for i in range(n):
        p,q=O[i],O[(i+1)%n]; 
        def low(t): 
            c=np.array(plan.Polygon(O).centroid.coords[0]); e=t+norm(t-c)*7; return min(gz(*e),66.)
        rr,zt=HT[tuple(p)]; zl=low(p); rtower(m,p,rr,zl-7,zt,zl,'castle','cone' if i%4!=3 else 'flat',rr*2.5,'slate',face=r.uniform(0,6),windows=2 if zt>91 else 0,flag=i%3==0)
        if i==ge: continue
        k=2; L=math.dist(p,q)
        for j in range(k):
            a,b=p+(q-p)*j/k,p+(q-p)*(j+1)/k; m.r=np.random.default_rng(i*10+j); curtain(m,a,b,78.5,'castle',2.6,low(a),low(b),dep=6.,mach=True)
    p,q=O[ge],O[(ge+1)%n]; c=(p+q)/2; 
    out.append(m); m=Mesh(902); m.name='Castle_Gatehouse'
    gc=np.array([-85.5,116.]); gatehouse(m,gc,math.pi+.02,63.0,W=23,H=21,aw=4.6,ah=6.2,mat='castle',r=5.2,depth=12,ch=14)
    for a,b in((p,(-89,104)),((-89.5,128),q)) if p[1]<q[1] else ((p,(-89.5,128)),((-89,104),q)): curtain(m,a,b,78.5,'castle',2.4,60,60,dep=5)
    out.append(m)
    m=Mesh(903); m.name='Castle_GreatHall'; hi=Mesh(953); hi.name='HallInterior'; range_(m,(-207,93),(-160,93),14.5,60,95.5,74,'castle','slate','hall',60,4,butt=True,inn=hi); out+=[m,hi]
    m=Mesh(904); m.name='Castle_WestRanges'; range_(m,(-236,121),(-208,95),11.5,58,92,74,'castle','slate','lodg',60,3); range_(m,(-238,155),(-236,122),11.5,58,92,74,'castle','slate','lodg',60,3); range_(m,(-164,185),(-203,186),11.5,58,90,74,'castle','slate','lodg',58,3); 
    # wall under inner ward, east side, with inner gate tower
    for a,b in(((-158,92),(-158.6,128)),((-159.2,144),(-160,184))): curtain(m,a,b,84,'castle',2.2,67,67,mach=True)
    out.append(m); m=Mesh(905); m.name='Castle_InnerTowers'
    for c,rr,zt,w in(((-207,93),6.6,110,3),((-237,121),6.2,104,3),((-159,93),5.6,106,3),((-162,185),5.4,102,2),((-238,155),6.,103,3)): rtower(m,c,rr,58,zt,74 if c[0]>-200 else 70,'castle','cone',rr*3.,'slate',windows=w,flag=rr>6.5)
    with m.at(T((-158.9,136,0),math.pi/2)):                                                    # inner gate tower: passage runs west (local +Y after rotation = -X)
        F=None
        with m.at(T((0,0,68.2))):
            hw=5.2;dd=8.; F=[flat((-hw,-1),(hw,-1)),flat((hw,-1),(hw,dd)),flat((hw,dd),(-hw,dd)),flat((-hw,dd),(-hw,-1))]; m.zg=0;m.top=26
            wall(m,F[0],0,2*hw,0,26,'castle',[op(hw,5.75,3.8,5.6,'point','open',.4,9.,sill=False,proud=.12),op(hw,12.6,2.4,4.4,'point','tracery',.22,.5,lights=2),op(hw,18.5,1.4,3.,'point','glass',.2,.5)]); wall(m,F[2],0,2*hw,5.6,26,'castle',[op(hw,5.8,3.8,5.6,'point','open',.4,.02,sill=False,proud=.1),op(hw,18.5,1.4,3.,'point','glass',.2,.5)])
            for k in(1,3): wall(m,F[k],0,F[k].L,-4,26,'castle',[op(F[k].L/2,14,1.3,2.8,'point','glass',.2,.5)])
            for f in F: zt=machicolation(m,f,0,f.L,24.6,1.4,.5,'castle')
            for f in F: crenel(m,f,-.5,f.L+.5,zt,'castle',over=.5,merlon=.9,gap=.6)
            block(m,-hw+.8,hw-.8,-.2,dd-.8,zt,zt+1.6,'castle'); pyramid_roof(m,-hw+.8,hw-.8,-.2,dd-.8,zt+1.6,13,'slate',.35,ridge_len=2.5); banner(m,F[0],2.0,22,1.3,7.5);banner(m,F[0],2*hw-2.0,22,1.3,7.5)
    out.append(m); m=Mesh(906); m.name='Castle_GreatKeep'; great_keep(m,-214,163,23,56,74,48); out.append(m)
    m=Mesh(907); m.name='Castle_RoyalChapel'; ci=Mesh(954); ci.name='ChapelInterior'; chapel(m,-196,157,74,inn=ci); out+=[m,ci]
    return out
def queens_castle():
    out=[]; O=plan.QC_OUT; n=len(O); z=48.
    if np.sum(O[:,0]*np.roll(O[:,1],-1)-np.roll(O[:,0],-1)*O[:,1])<0: O=O[::-1]
    m=Mesh(921); m.name='QueensCastle_Curtain'; ge=[i for i in range(n) if {tuple(O[i]),tuple(O[(i+1)%n])}=={(236.,206.),(262.,190.)}][0]; r=np.random.default_rng(4)
    for i in range(n):
        p,q=O[i],O[(i+1)%n]; c=O.mean(0); lw=lambda t:min(gz(*(t+norm(t-c)*6)),48.); zl=lw(p); rtower(m,p,4.4+.5*(i%3),zl-6,z+15+3*(i%3),zl,'keep','cone',12+2*(i%2),'slate',face=r.uniform(0,6),windows=2 if i%2 else 0,flag=i%4==1)
        if i==ge: continue
        curtain(m,p,q,z+10.5,'keep',2.2,lw(p),lw(q),dep=6,mach=True)
    out.append(m); m=Mesh(922); m.name='QueensCastle_Inner'; p,q=O[ge],O[(ge+1)%n]; d=norm(q-p); c=(p+q)/2; a=math.atan2(d[1],d[0]); gatehouse(m,c,a+math.pi/2,48.0,W=17,H=17,aw=3.8,ah=5.2,mat='keep',r=3.7,depth=9,ch=10)
    s=1 if ((p-c)@d)<0 else -1; [curtain(m,x,y,z+10.5,'keep',2.2,42,42,dep=5,mach=True) for x,y in((p,c-d*7.5),(c+d*7.5,q))]
    range_(m,(262,214),(304,214),11,44,63,48,'keep','slate','lodg',58,3); range_(m,(306,262),(262,262),11,44,64,48,'keep','slate','hall',60,3); rtower(m,(306,238),6.2,42,86,48,'keep','cone',21,'slate',windows=3,flag=True); out.append(m)
    return out
def river_fort():
    out=[]; O=plan.RF_OUT; n=len(O); z=11.
    if np.sum(O[:,0]*np.roll(O[:,1],-1)-np.roll(O[:,0],-1)*O[:,1])<0: O=O[::-1]
    m=Mesh(931); m.name='RiverFort'; r=np.random.default_rng(6); c=O.mean(0)
    for i in range(n):
        p,q=O[i],O[(i+1)%n]; lw=lambda t:min(gz(*(t+norm(t-c)*4)),11.); zl=lw(p)
        if i%2==0: rtower(m,p,4.2,zl-6,z+12.5,zl,'wallstone','cone' if i%4==0 else 'flat',9,'tile',hoard=i%4==0)
        else:
            with m.at(T((p[0],p[1],0),math.atan2(*(p-c)[::-1])+math.pi/2)): sqtower(m,-3.6,3.6,-3.6,3.6,zl-6,z+13,zl,'wallstone',True,'tile')
        curtain(m,p,q,z+8.2,'wallstone',2.2,lw(p),lw(q),dep=6)
    # Norman great tower, two centuries older than the rest of the town
    def wins(k,L): return [op(L*(i+.5)/4,zz,.95,2.,'round','glass' if j else 'dark',.2,.8,sill=False) for i in(0,1,2,3) for j,zz in enumerate((z+7.5,z+14,z+20.5)) if (i+j)%2==0 or j==2]
    with m.at(T((c[0],c[1],0),.25)): sqtower(m,-9,9,-8,8,z-4,z+29,z,'wallstone',False,wins=wins,mach=False,butt=4); [sqtower(m,sx*9-2.1+sx*.3,sx*9+2.1+sx*.3,sy*8-2.1+sy*.3,sy*8+2.1+sy*.3,z-4,z+33.5,z,'wallstone',True,'tile',4.5,mach=False) for sx in(-1,1) for sy in(-1,1)]; pyramid_roof(m,-6.4,6.4,-5.6,5.6,z+29.2,6.5,'tile',.3,ridge_len=4); banner_pole(m,0,0,z+35.5,7,.3,'cloth_red')
    out.append(m); return out
def city_gates():
    m=Mesh(941); m.name='BridgeGate'; g=plan.SGATE; gatehouse(m,(g[0],g[1]-1),math.pi/2+.03,9.6,W=24,H=20,aw=4.8,ah=6.2,mat='castle',r=5.2,depth=11,ch=13); k=Mesh(942); k.name='NorthGate'; g=plan.NGATE; gatehouse(k,(g[0]+.6,g[1]+6),-math.pi/2,gz(g[0],g[1]+3)+.1,W=22,H=16,aw=4.4,ah=5.6,mat='wallstone',r=4.6,depth=11,ch=11,kind='tile'); return [m,k]
def all_landmarks():
    out=[]; b=Mesh(951); b.name='Bridge'; bridge(b); c=Mesh(952); c.name='Cathedral'; d=Mesh(955); d.name='CathedralInterior'; cathedral(c,d); out+=[b,c,d,d.shafts]+upper_castle()+queens_castle()+river_fort()+city_gates(); townwall(out); return out
if __name__=='__main__':
    import time; t=time.time(); L=all_landmarks(); print(len(L),'meshes',round(time.time()-t,1),'s'); 
    for m in L[:16]: print(m.name,len(m.n),'polys')
    print('town wall polys',sum(len(m.n) for m in L if m.name.startswith('Town')))
