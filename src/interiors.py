"""Interior architecture and furnishing: cathedral, royal chapel, great hall. Local frames follow landmarks.py."""
import numpy as np, math
from geo import *
P_=lambda q:math.sqrt(max(0.,4-(1+min(1.,abs(q)))**2))/math.sqrt(3)          # pointed-arch profile, 1 at the crown, 0 at the springing
def lining(m,f,L,z0,z1,mat,ops,D,fr=.13,fm='intstone',rr=.03,**k):
    """inner face of an outside wall: the same openings seen from within"""
    g=lambda u,z,d=0.:f(L-u,z,D-d); g.L=L; g.round=f.round
    if f.round: g.r=f.r
    o2=[op(L-o['u'],o['z'],o['w'],o['h'],o['kind'],'open',fr if o['w']>1. else 0,o.get('rr',rr),sill=False,proud=.05) for o in ops]
    if LOD[0]==2: return g
    wall(m,g,0,L,z0,z1,mat,o2,fmat=fm,zg=-30,top=z1+8,**k); return g
def sweep(m,path,n,prof,mat,smooth=True):
    """sweep a moulding (side, depth) along a planar path; n = plane normal (side), depth is to the right of travel"""
    p=[np.asarray(q,float) for q in path]; n=norm(n); R=[]; L=0
    for i,q in enumerate(p): t=norm(p[min(i+1,len(p)-1)]-p[max(i-1,0)]); b=norm(np.cross(t,n)); R.append([q+n*s+b*d for s,d in prof])
    c=[0]; [c.append(c[-1]+math.dist(a,b)) for a,b in zip(prof[:-1],prof[1:])]
    for i in range(len(p)-1):
        l=np.linalg.norm(p[i+1]-p[i])
        for j in range(len(prof)-1): m.poly([R[i][j],R[i+1][j],R[i+1][j+1],R[i][j+1]],mat,uv=[(c[j],L),(c[j],L+l),(c[j+1],L+l),(c[j+1],L)],wx=[(9,9,0)]*4,smooth=smooth)
        L+=l
RIB=[(-.17,0),(-.17,.10),(-.13,.15),(-.08,.17),(-.06,.25),(0,.30),(.06,.25),(.08,.17),(.13,.15),(.17,.10),(.17,0)]
RIB1=[(-.17,0),(-.15,.16),(0,.29),(.15,.16),(.17,0)]
def rib(m,path,n,mat='intstone',k=1.): sweep(m,path,n,[(a*k,b*k) for a,b in(RIB if not LOD[0] else RIB1)],mat)
def vault(m,x0,x1,y0,y1,zs,zc,mat,rm='intstone',n=None,k=1.,tr=(1,1),wallribs=(0,0),boss='gold'):
    """quadripartite rib vault over one bay; tr = transverse arches at x0,x1; wallribs at y0,y1"""
    n=n or (14 if not LOD[0] else 6); S=np.linspace(-1,1,n+1); xm,ym,a,b=(x0+x1)/2,(y0+y1)/2,(x1-x0)/2,(y1-y0)/2; H=zc-zs
    P=lambda s,t:V(xm+a*s,ym+b*t,zs+H*max(P_(s),P_(t)))
    for i in range(n):
        for j in range(n):
            s0,s1,t0,t1=S[i],S[i+1],S[j],S[j+1]; q=[P(s0,t0),P(s0,t1),P(s1,t1),P(s1,t0)]; uv=[(xm+a*s,ym+b*t) for s,t in((s0,t0),(s0,t1),(s1,t1),(s1,t0))]; w=[(9,9,.10)]*3
            # split along the groin so the crease stays sharp
            if (s0+s1)*(t0+t1)>0: F=((0,1,2),(0,2,3))
            else: F=((0,1,3),(1,2,3))
            for f in F: m.poly([q[e] for e in f],mat,uv=[uv[e] for e in f],wx=w)
    N=16 if not LOD[0] else 7; T_=np.linspace(-1,1,N+1)
    for sg in(-1,1): rib(m,[P(t,t*sg)+V(0,0,-.02) for t in T_],V(b*sg,-a,0)*-1,rm,k)
    for e,x in((tr[0],x0),(tr[1],x1)):
        if e: rib(m,[V(x,ym+b*t,zs+H*P_(t)-.02) for t in T_],V(-1,0,0),rm,k*1.55)
    for e,y in((wallribs[0],y0),(wallribs[1],y1)):
        if e: rib(m,[V(xm+a*t,y,zs+H*P_(t)-.02) for t in T_],V(0,1,0),rm,k*.8)
    if boss:
        with m.at(T((xm,ym,zc-.42*k))): m.lathe([(0,0),(.16*k,.0),(.30*k,.08),(.36*k,.2),(.30*k,.42)],12,boss if not LOD[0] else rm); 
        if not LOD[0]:
            for i in range(8): c=2*math.pi*i/8; p=V(xm+.30*k*math.cos(c),ym+.30*k*math.sin(c),zc-.30*k); m.box(p-.05*k,p+.05*k,boss)
def shaft(m,x,y,z0,z1,r,mat='intstone',cap=True,base=True,seg=10,cm=None):
    with m.at(T((x,y,0))):
        b=[(r*1.9,z0),(r*1.9,z0+r*.8),(r*1.5,z0+r*1.1),(r*1.62,z0+r*1.5),(r*1.15,z0+r*2.),(r,z0+r*2.2)] if base else [(r,z0)]
        t=[(r,z1-r*4.2),(r*1.18,z1-r*4.1),(r*1.18,z1-r*3.8),(r,z1-r*3.7),(r*1.1,z1-r*2.6),(r*1.55,z1-r*1.2),(r*2.05,z1-r*.55),(r*2.05,z1)] if cap else [(r,z1)]
        if LOD[0]: b=[(r*1.8,z0),(r,z0+r*2.)] if base else b; t=[(r,z1-r*3.6),(r*2.0,z1-r*.5),(r*2.0,z1)] if cap else t
        m.lathe(b+[t[0]],seg,mat); m.lathe(t,seg,cm or mat)
        if cap and not LOD[0] and r>.13:                                      # crocket foliage
            for i in range(8): a=2*math.pi*(i+.5)/8; p=V(r*1.75*math.cos(a),r*1.75*math.sin(a),z1-r*1.15); m.lathe([(0,0)],3,mat) if 0 else m.box(p-r*.30,p+r*.30,cm or mat,j=r*.10)
def pier(m,x,y,zs_arc,zs_vault,side,r=.92,mat='intstone',cap2=None,aisle=6.6):
    """compound pier: octagonal core, four arcade shafts, triple vault shaft rising on the nave side (side=+1 when the nave lies towards +y)"""
    with m.at(T((x,y,0),math.pi/8)): m.lathe([(r*1.38,0),(r*1.38,.28),(r*1.22,.36),(r*1.22,.62),(r*1.04,.72),(r,.8),(r,zs_arc)],8,mat,smooth=False)
    q=r*.98
    for a in range(4): shaft(m,x+q*math.cos(a*math.pi/2),y+q*math.sin(a*math.pi/2),.6,(zs_arc if (a!=(1 if side>0 else 3)) else zs_arc) if a!=(3 if side>0 else 1) else aisle,.17,mat)
    yv=y+side*(r*.98+.02)
    for dx,rr in((-.26,.10),(0,.15),(.26,.10)): shaft(m,x+dx,yv+(side*.05 if dx==0 else 0),.6,zs_vault+.05,rr,mat)
def statue_on(m,x,y,z,h,a,mat='ashlar'):
    from landmarks import statue
    with m.at(T((x,y,0),a)): m.lathe([(.06,z-.75),(.30,z-.12),(.34,z-.1),(.34,z)],8,mat,smooth=False); 
    with m.at(T((x,y,z),a)): statue(m,0,0,0,h,mat)
    with m.at(T((x,y,z+h+.12),a)): m.lathe([(.36,0),(.38,.12),(.30,.16),(.05,.95),(0,.97)],8,mat,smooth=False)
def candle(m,x,y,z,h=.22,r=.022):
    with m.at(T((x,y,z))): m.lathe([(r,0),(r,h),(r*.6,h+.004),(0,h-.004)],7,'wax'); m.lathe([(0,h+.01),(.011,h+.03),(.013,h+.045),(.006,h+.075),(0,h+.095)],6,'candleflame')
def candlestand(m,x,y,z,h=1.5,n=1,mat='gold'):
    with m.at(T((x,y,z))): m.lathe([(.20,0),(.20,.03),(.07,.09),(.03,.16),(.026,h*.5),(.05,h*.52),(.026,h*.55),(.026,h-.06),(.10,h-.03),(.11,h)],10,mat)
    candle(m,x,y,z+h,.42,.035)
def chandelier(m,x,y,z,R,n,ztop,mat='iron'):
    """wrought-iron corona with candles and turrets"""
    k=24 if not LOD[0] else 12; q=[V(x+R*math.cos(a),y+R*math.sin(a),z) for a in np.linspace(0,2*math.pi,k+1)]
    for a,b in zip(q[:-1],q[1:]): m.obox(a,b,.03,.16,mat,grain=False); m.obox(a+V(0,0,.12),b+V(0,0,.12),.05,.03,'gold' if not LOD[0] else mat,grain=False)
    for i in range(n): a=2*math.pi*i/n; p=(x+R*math.cos(a),y+R*math.sin(a)); (m.lathe([(0,0)],3,mat) if 0 else None); m.box((p[0]-.05,p[1]-.05,z+.10),(p[0]+.05,p[1]+.05,z+.15),mat); candle(m,p[0],p[1],z+.15,.24,.026)
    for i in range(4): a=math.pi/4+i*math.pi/2; m.obox((x+R*math.cos(a),y+R*math.sin(a),z+.05),(x,y,z+R*1.15),.022,.022,mat,grain=False)
    m.obox((x,y,z+R*1.15),(x,y,ztop),.035,.035,mat,up=(0,1,0),grain=False)
def dado(m,f,L,D,z0=.62,h=2.0,step=1.12,mat='intstone',skip=()):
    """blind arcade with a bench along the foot of a wall; f is the outside wall map, D its depth"""
    g=lambda u,z,d=0.:f(L-u,z,D-d); g.round=False; g.L=L; n=max(1,int(L/step)); s=L/n; A=arch('point',s*.80,5 if not LOD[0] else 2); ri=max(y for _,y in A)
    def ok(u): return not any(abs(L-u-a)<b/2+s*.5 for a,b in skip)
    for i in range(n):
        u=(i+.5)*s
        if not ok(u): continue
        sb(m,g,u-s/2,u+s/2,0,z0-.12,.42,mat); sb(m,g,u-s/2,u+s/2,z0-.12,z0,.50,mat); P=[(u+x,z0+h-ri+y) for x,y in A]
        for a,b in zip(P[:-1],P[1:]): bar(m,g,a,b,.10,-.15,.0,mat)
        sb(m,g,u-s/2,u+s/2,z0+h+.10,z0+h+.24,.19,mat)
        for e in(-1,1): q=g(u+e*s*.47,0,-.12); shaft(m,q[0],q[1],z0,z0+h-ri+.02,.055,'marbledark',seg=7)
def cathedral_interior(m,P):
    """P: the dimensions used by landmarks.cathedral (called inside its transform)"""
    bay,nw,aw,ha,hc,hp,xn,nb,xt0,xt1,tl,cb,xa,yb=[P[k] for k in('bay','nw','aw','ha','hc','hp','xn','nb','xt0','xt1','tl','cb','xa','yb')]; S='intstone'; Vt='vaultstone'; ni,no=nw-.65,nw+.65; zv,zc=21.4,30.45; av0,av1=6.7,11.75; m.zg=-30; m.top=60; m.soot=.0; aw_i=aw-.62
    # ---- floor: tiled nave, raised choir, sanctuary steps
    from shapely.geometry import Polygon,box as B; from shapely.ops import unary_union
    ap=lambda r,k=28:Polygon([(xa,-r)]+[(xa+r*math.cos(t),r*math.sin(t)) for t in np.linspace(-math.pi/2,math.pi/2,k)]+[(xa,r)])
    fl=unary_union([B(2.6,-yb+.3,xn+.1,yb-.3),B(xn,-aw,xa,aw),B(xt0,-24,xt1,24),ap(aw)]+[Polygon([(xa+(aw+1.6)*math.cos(t)+3.6*math.cos(b),(aw+1.6)*math.sin(t)+3.6*math.sin(b)) for b in np.linspace(0,2*math.pi,12,endpoint=False)]) for t in [-math.pi/2+math.pi*(i+.5)/7 for i in(1,3,5)]])
    st=2.4
    for x in np.arange(2,xa+aw+6,st):
        for y in np.arange(-24,24.1,st):
            c=fl.intersection(B(x,y,x+st,y+st))
            for g in(getattr(c,'geoms',[c]) if not c.is_empty else []):
                if g.geom_type=='Polygon': q=list(g.exterior.coords)[:-1]; q=q if g.exterior.is_ccw else q[::-1]; m.poly([V(a,b,.012) for a,b in q],'floortile',uv=q,wx=[(9,9,0)]*len(q))
    for i,(x,r) in enumerate(((xt1+1.2,ni-.3),(xt1+1.6,ni-.3),(xa-3.4,ni-.35),(xa-3.0,ni-.35),(xa-2.6,ni-.35))):
        zt=.16*(i+1); po=unary_union([B(x,-r,xa,r),ap(r)]); q=list(po.exterior.coords)[:-1]; q=q if po.exterior.is_ccw else q[::-1]; m.poly([V(a,b,zt) for a,b in q],'floortile' if i in(1,4) else 'marble',uv=q); 
        for a,b in zip(q,q[1:]+q[:1]): m.poly([V(*a,zt-.16),V(*b,zt-.16),V(*b,zt),V(*a,zt)],'marble')
    lx=xn+bay*2.5                                                              # pavement labyrinth
    an=np.linspace(0,2*math.pi,64 if not LOD[0] else 28,endpoint=False); m.poly([V(lx+5.35*math.cos(a),5.35*math.sin(a),.020) for a in an],'labyrinth',uv=[(30+5.35*math.cos(a),5.35*math.sin(a)) for a in an])      # the pattern is drawn about u=30

    # ---- nave, choir: three-storey elevation, compound piers, vaults
    def side(x0,k,s):
        """s=+1 for the north side (y>0)"""
        L=k*bay; f=flat((x0,s*ni),(x0+L,s*ni)) if s>0 else flat((x0+L,s*ni),(x0,s*ni)); b=flat((x0+L,s*no),(x0,s*no)) if s>0 else flat((x0,s*no),(x0+L,s*no)); U=[bay*(i+.5) for i in range(k)]
        A=[op(u,0,bay-1.95,10.7,'point','open',.0,2*(no-nw),sill=False) for u in U]; T3=[op(u+d,13.05,1.22,3.35,'point','dark',.12,.55,sill=False,proud=.05) for u in U for d in(-1.75,0,1.75)]; C=[op(u,hp+1.1,4.4,hc-hp-2.4,'point','open',.16,.12,sill=False,proud=.06) for u in U]
        wall(m,f,0,L,0,hc+.2,S,A+T3+C,fmat=S,zg=-30,top=60,seg=9); wall(m,b,0,L,0,ha,S,[op(u,0,bay-1.95,10.7,'point','open',0,.02,sill=False) for u in U],fmat=S,zg=-30,top=60,seg=9)
        for z in(12.25,17.25): sb(m,f,0,L,z,z+.26,.17,S)
        if not LOD[0]:
            for u in U:
                for d in(-2.42,-.87,.87,2.42): p=f(u+d,0,-.06); shaft(m,p[0],p[1],13.05,15.6,.07,'marbledark',seg=7)
        A1=arch('point',bay-1.95,10 if not LOD[0] else 5); ri=max(y for _,y in A1)
        for g,dd in((f,1),(b,-1)):                                                 # arcade mouldings on both faces
            for w_,k_ in((1.05,1.),(1.18,.8)):
                for u in U: q=[g(u+x*w_,10.7-ri+y*w_,-.0) for x,y in A1]; e=(g(1,0)-g(0,0)); rib(m,q[::-1],np.cross(e,V(0,0,1))*-1,S,k_*.8)
        for i in range(k+1):
            x=x0+i*bay
            if (x0<20 and i==k) or (x0>20 and i==0): continue                      # crossing piers are separate
            pier(m,x,s*nw,10.7-ri,zv,-s,mat=S,aisle=av0)
            shaft(m,x,s*(aw_i-.05),.0,av0,.2,S); 
        for i in range(k):
            X0,X1=x0+i*bay,x0+(i+1)*bay; y0,y1=(no,aw_i) if s>0 else (-aw_i,-no); vault(m,X0,X1,y0,y1,av0,av1,Vt,S,k=.72,n=8 if not LOD[0] else 4)
    for s in(1,-1): side(xn,nb,s); side(xt1,cb,s)
    for x0,k in((xn,nb),(xt1,cb)):
        for i in range(k): vault(m,x0+i*bay,x0+(i+1)*bay,-ni,ni,zv,zc,Vt,S,k=1.05)
    vault(m,xt0,xt1,-ni-.1,ni+.1,zv,zc,Vt,S,k=1.25)
    for x in(xt0,xt1):                                                             # crossing piers
        for s in(1,-1):
            with m.at(T((x,s*nw,0),math.pi/8)): m.lathe([(2.1,0),(2.1,.3),(1.85,.4),(1.85,.7),(1.62,.8),(1.55,.9),(1.55,zv)],8,S,smooth=False)
            for a in range(8): r_=1.55; shaft(m,x+r_*math.cos(a*math.pi/4),s*nw+r_*math.sin(a*math.pi/4),.7,zv+.1,.19 if a%2==0 else .13,S)
    for s in(1,-1):                                                                # transept arms
        ys=[s*(nw+.0),s*(nw+8.35),s*22.2]
        for a,b in zip(ys[:-1],ys[1:]): vault(m,xt0+.55,xt1-.55,min(a,b),max(a,b),zv,zc,Vt,S,k=1.05,tr=(0,0),wallribs=(1,1))
        for x,e in((xt0+.62,1),(xt1-.62,-1)): shaft(m,x,ys[1],0,zv,.24,S)
        for x in(xt0+.62,xt1-.62): shaft(m,x,s*22.05,0,zv,.2,S)
    # ---- apse and ambulatory
    n=7; A=[-math.pi/2+math.pi*i/n for i in range(n+1)]; pt=lambda r,t:(xa+r*math.cos(t),r*math.sin(t))
    for i in range(n):
        t0,t1=A[i],A[i+1]; p,q=pt(ni,t1),pt(ni,t0); f=flat(p,q); L=f.L; wall(m,f,0,L,0,hc+.2,S,[op(L/2,0,L-1.15,10.7,'point','open',0,1.2,sill=False)]+[op(L/2+d,13.05,.72,3.35,'point','dark',.09,.5,sill=False,proud=.05) for d in(-.55,.55)]+[op(L/2,hp+1.1,L-.75,hc-hp-2.4,'point','open',.1,.12,sill=False)],fmat=S,zg=-30,top=60,seg=8)
        b=flat(pt(no,t0),pt(no,t1)); wall(m,b,0,b.L,0,ha,S,[op(b.L/2,0,L-1.15,10.7,'point','open',0,.02,sill=False)],fmat=S,zg=-30,top=60)
        for z in(12.25,17.25): sb(m,f,0,L,z,z+.26,.15,S)
        k=8 if not LOD[0] else 4; ni2=ni; rr=np.linspace(0,1,k+1); cc=np.linspace(-1,1,k+1)                 # radial vault cell with its window lunette
        Pz=lambda r,c:V(xa+ni2*r*math.cos((t0+t1)/2+c*(t1-t0)/2),ni2*r*math.sin((t0+t1)/2+c*(t1-t0)/2),zv+(zc-zv)*max(P_(r),P_(c)*.93 if r>.02 else 1))
        for a in range(k):
            for d in range(k):
                Q=[Pz(rr[a],cc[d]),Pz(rr[a],cc[d+1]),Pz(rr[a+1],cc[d+1]),Pz(rr[a+1],cc[d])]; 
                if a==0: Q=Q[1:]
                m.poly(Q[::-1],Vt,uv=[(e[0],e[1]) for e in Q[::-1]],wx=[(9,9,.1)]*len(Q))
        if i: rib(m,[V(xa+ni2*r*math.cos(t0),ni2*r*math.sin(t0),zv+(zc-zv)*P_(r)-.02) for r in np.linspace(1,0,10)],V(-math.sin(t0),math.cos(t0),0),S,1.05)
        Pa=lambda r,c:V(xa+(no+(aw_i-no)*(r+1)/2)*math.cos((t0+t1)/2+c*(t1-t0)/2),(no+(aw_i-no)*(r+1)/2)*math.sin((t0+t1)/2+c*(t1-t0)/2),av0+(av1-av0)*max(P_(r),P_(c)))
        g=np.linspace(-1,1,(8 if not LOD[0] else 4)+1)
        for a in range(len(g)-1):
            for d in range(len(g)-1): Q=[Pa(g[a],g[d]),Pa(g[a],g[d+1]),Pa(g[a+1],g[d+1]),Pa(g[a+1],g[d])]; m.poly(Q[::-1],Vt,uv=[(e[0],e[1]) for e in Q[::-1]],wx=[(9,9,.1)]*4)
        for sg in(-1,1): rib(m,[Pa(t,t*sg)-V(0,0,.02) for t in np.linspace(-1,1,9)],V(-math.sin((t0+t1)/2),math.cos((t0+t1)/2),0)*sg+V(math.cos(t0),math.sin(t0),0)*.6,S,.7)
        if i:
            x,y=pt(nw,t0); r_=.62
            with m.at(T((x,y,0),t0)): m.lathe([(r_*1.4,0),(r_*1.4,.3),(r_*1.1,.6),(r_,.7),(r_,6.6),(r_*1.35,7.1),(r_*1.35,7.35)],12,S)
            p=pt(ni-.05,t0); [shaft(m,*p,7.3,zv+.05,.15,S)]; p=pt(aw_i-.1,t0); shaft(m,*p,0,av0,.18,S)
    m.poly([V(xa+(ni)*math.cos(t),(ni)*math.sin(t),zc+.12) for t in A][::-1],S) if 0 else None
    # ---- west block: narthex under the organ loft, great arch before the rose
    vault(m,2.9,xn-.3,-ni,ni,6.6,11.6,Vt,S,k=.9); 
    for s in(1,-1): y0,y1=sorted((s*no,s*(yb-.6))); vault(m,2.3,xn-.3,y0,y1,6.6,11.6,Vt,S,k=.8); 
    for s in(1,-1):
        for x in(3.4,xn):
            with m.at(T((x,s*nw,0),math.pi/8)): m.lathe([(1.75,0),(1.75,.3),(1.5,.4),(1.5,.7),(1.32,.8),(1.3,zv if x>5 else 11.9)],8,S,smooth=False)
        for a in range(8): shaft(m,xn+1.3*math.cos(a*math.pi/4),s*nw+1.3*math.sin(a*math.pi/4),.7,zv+.05,.15,S)
        f=flat((1.2,s*6.15),(xn,s*6.15)) if s>0 else flat((xn,s*6.15),(1.2,s*6.15)); wall(m,f,0,f.L,11.9,40,S,[op(f.L/2,14.,3.2,7.,'point','dark',.14,.4,sill=False)],fmat=S,zg=-30,top=60)
        for p,q in(((xn-.32,s*no),(xn-.32,s*(yb-.4))),): f=flat(p,q) if s>0 else flat(q,p); wall(m,f,0,f.L,0,ha+.1,S,[op(f.L/2,0,4.6,10.4,'point','open',.14,.6,sill=False)],fmat=S,zg=-30,top=60); f2=flat((xn+.3,s*(yb-.4)),(xn+.3,s*no)) if s>0 else flat((xn+.3,s*no),(xn+.3,s*(yb-.4))); wall(m,f2,0,f2.L,0,ha+.1,S,[op(f2.L/2,0,4.6,10.4,'point','open',.14,.02,sill=False)],fmat=S,zg=-30,top=60)
    m.box((1.2,-ni,11.9),(xn-.4,ni,12.2),'floortile',skip=''); vault(m,1.5,xn,-6.1,6.1,29.6,38.8,Vt,S,k=1.05,tr=(0,1)); rib(m,[V(xn,ni*t,zv+(zc-zv)*P_(t)) for t in np.linspace(-1,1,18)],V(-1,0,0),S,2.4)
    f=flat((xn+.05,ni),(xn+.05,-ni)); balustrade_(m,f,0,2*ni,12.2)
    organ(m,xn-1.9,0,12.2)
    # ---- fittings
    choir(m,xt1,xa,ni); altar(m,xa+.6,0,.8); rood(m,xt1+.9,ni)
    for i in range(5): chandelier(m,xn+bay*(i+1),0,8.6,1.25,12,zc-.4)
    chandelier(m,(xt0+xt1)/2,0,9.4,2.1,20,zc-.5)
    for i in range(1,nb):
        for s in(1,-1): statue_on(m,xn+i*bay,s*(ni-.62),4.6,1.9,math.pi if s>0 else 0.)
    pulpit(m,xn+4*bay,-(ni-1.35)); font(m,xn+1.3*bay,4.6 if 0 else 3.6)
    for x,y,a in((xt0+4.2,17.5,0),(xt0+9.6,17.5,0),(xt0+7.,-18.,0)): tomb(m,x,y,a)
    for i in(1,3,5):
        t=-math.pi/2+math.pi*(i+.5)/7; c=(xa+(aw+2.6)*math.cos(t),(aw+2.6)*math.sin(t))
        with m.at(T((c[0],c[1],0),t-math.pi/2)): m.box((-1.1,-.4,0),(1.1,.4,1.),'marble'); m.box((-1.2,-.48,1.),(1.2,.48,1.08),'marble'); m.box((-.9,.30,1.08),(.9,.42,2.5),'gold'); m.poly([V(-.8,.29,1.2),V(.8,.29,1.2),V(.8,.29,2.4),V(-.8,.29,2.4)],'altarpaint',uv=[(0,0),(1,0),(1,1),(0,1)]); [candle(m,x,.05,1.08,.3) for x in(-.9,-.6,.6,.9)]
    r=np.random.default_rng(3)
    for s in(1,-1):                                                                # votive racks
        with m.at(T((xt0+1.6,s*8.6,0))):
            for k in range(4): m.box((-.8,-.3+.17*k,.55+.16*k),(.8,-.16+.17*k,.58+.16*k),'iron'); [candle(m,-.74+.114*i,-.23+.17*k,.58+.16*k,r.uniform(.05,.16),.016) for i in range(14) if r.random()<.8]
            [m.obox((x,y,0),(x,y,z),.04,.04,'iron',up=(0,1,0),grain=False) for x in(-.78,.78) for y,z in((-.25,.56),(.28,1.05))]
    for i in range(nb+1):
        for s in(1,-1): wallbanner(m,xn+bay*(i+.5) if i<nb else xt1+bay*.5,s*(ni-.12),12.1,1.25,5.2,s,'cloth_royal' if i%2==0 else 'cloth_red')
def balustrade_(m,f,u0,u1,z): 
    from landmarks import balustrade; balustrade(m,f,u0,u1,z,1.1,over=.1)
def wallbanner(m,x,y,z,w,h,s,cl):
    """hanging gonfalon projecting from the triforium"""
    n=7; o=.55; m.obox((x,y,z+.05),(x,y-s*(o+w),z+.05),.045,.045,'timber'); q=lambda t,v:V(x+.05*math.sin(v*6+t*3)*v,y-s*(o+w*t),z-h*v*(1-.0*t))
    for i in range(n):
        a,b=i/n,(i+1)/n
        for t0,t1,c in((0,.12,'gold'),(.12,.88,cl),(.88,1,'gold')): m.poly([q(t0,b),q(t1,b),q(t1,a),q(t0,a)],c,smooth=True)
    m.poly([q(0,1),q(.5,1.1),q(1,1)],cl); 
    for d in(-.02,.02): e=lambda t,v:q(t,v)+V(d,0,0); m.poly([e(.25,.42),e(.55,.42),e(.40,.28)],'cloth_linen'); m.poly([e(.42,.42),e(.80,.42),e(.61,.22)],'cloth_linen'); m.poly([e(.25,.47),e(.8,.47),e(.8,.445),e(.25,.445)],'gold')
def organ(m,x,y,z):
    """early blockwerk organ in an oak case"""
    m.box((x-.8,-2.5,z),(x+.5,2.5,z+2.),'plank',grain=(0,0,1)); m.box((x-.9,-2.7,z+2.),(x+.6,2.7,z+2.2),'timber',grain=(0,1,0))
    for i in range(25): t=(i-12)/12.; h=2.1+2.6*(1-abs(t))**.8+.5*(abs(t)>.8); yy=t*2.4; r=.055+.035*(1-abs(t)); m.obox((x+.35,yy,z+2.2),(x+.35,yy,z+2.2+h),2*r,2*r,'tin',up=(0,1,0),grain=False) if LOD[0] else None; 
    if not LOD[0]:
        for i in range(25):
            t=(i-12)/12.; h=2.1+2.6*(1-abs(t))**.8+.5*(abs(t)>.8); r=.055+.035*(1-abs(t))
            with m.at(T((x+.38,t*2.4,z+2.2))): m.lathe([(.01,0),(r,.38),(r,.40+h),(r*.9,.40+h),(r*.9,h)],9,'tin'); m.box((r*.7,-r*.55,.42),(r*1.05,r*.55,.50),'dark')
    for s in(-1,1): m.box((x-.5,s*2.6-.12,z+2.2),(x+.5,s*2.6+.12,z+5.6),'timber',grain=(0,0,1)); m.obox((x+.3,s*2.6,z+5.6),(x+.3,0,z+7.6),.2,.3,'timber')
    m.box((x-.45,-2.6,z+2.2),(x-.38,2.6,z+5.6),'plank',grain=(0,0,1))
def choir(m,xt1,xa,ni):
    """oak stalls with traceried canopies on both sides, and a low screen"""
    x0,x1=xt1+2.2,xa-4.; n=int((x1-x0)/.78); w=(x1-x0)/n
    for s in(1,-1):
        for row,(yy,zz) in enumerate(((ni-1.0,.75),(ni-2.35,.42))):
            y=s*yy; back=y+s*.55
            m.box((x0,min(y-s*.75,back),.32),(x1,max(y-s*.75,back),zz),'plank',grain=(1,0,0))
            for i in range(n+1): xx=x0+i*w; m.box((xx-.04,min(y-s*.05,back),zz),(xx+.04,max(y-s*.05,back),zz+1.02),'timber',grain=(0,0,1)); m.obox((xx,back,zz+1.05),(xx,y-s*.12,zz+1.05),.10,.07,'timber')
            m.box((x0,min(back,back+s*.06),zz),(x1,max(back,back+s*.06),zz+(3.4 if row==0 else 1.15)),'plank',grain=(0,0,1)); m.box((x0,min(y+s*.1,back),zz+.42),(x1,max(y+s*.1,back),zz+.47),'plank',grain=(1,0,0))
            if row==0:
                for i in range(n):
                    c=x0+(i+.5)*w; f=flat((x0,back-s*.6),(x1,back-s*.6)) if s<0 else flat((x1,back-s*.6),(x0,back-s*.6)); u=(c-x0) if s<0 else (x1-c); A=arch('point',w*.86,4 if not LOD[0] else 2)
                    for a,b in zip(A[:-1],A[1:]): bar(m,f,(u+a[0],zz+2.45+a[1]),(u+b[0],zz+2.45+b[1]),.06,-.03,.03,'timber')
                    gy=back-s*.62; bar(m,f,(u-w*.5,zz+3.12),(u,zz+3.72),.07,-.06,.02,'timber'); bar(m,f,(u,zz+3.72),(u+w*.5,zz+3.12),.07,-.06,.02,'timber'); m.box((c-.035,min(gy,gy+s*.05),zz+3.66),(c+.035,max(gy,gy+s*.05),zz+3.98),'timber'); m.box((c-w/2-.04,min(gy-s*.03,gy+s*.05),zz+2.3),(c-w/2+.04,max(gy-s*.03,gy+s*.05),zz+3.95),'timber',grain=(0,0,1)); cn=V(c-w/2,gy+s*.01,0); [m.poly([V(cn[0]+a*.07,cn[1]+b*.07,zz+3.95),V(cn[0]+a2*.07,cn[1]+b2*.07,zz+3.95),V(cn[0],cn[1],zz+4.45)],'timber') for (a,b),(a2,b2) in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1)))]
                    if not LOD[0]: [bar(m,f,(u+w*.18*math.cos(t),zz+3.28+w*.13*math.sin(t)),(u+w*.18*math.cos(t+.8),zz+3.28+w*.13*math.sin(t+.8)),.03,-.03,.01,'timber') for t in np.arange(0,6.2,.785)]
                m.box((x0,min(back,back-s*.62),zz+3.05),(x1,max(back,back-s*.62),zz+3.13),'timber',grain=(1,0,0))
            else: m.box((x0,min(y-s*.72,y-s*.80),.32),(x1,max(y-s*.72,y-s*.80),1.35),'plank',grain=(0,0,1)); m.obox((x0,y-s*.70,1.38),(x1,y-s*.70,1.38),.34,.05,'timber')
def altar(m,x,y,z):
    m.box((x-.6,-1.75,z),(x+.55,1.75,z+1.02),'marble'); m.box((x-.72,-1.9,z+1.02),(x+.62,1.9,z+1.12),'marble'); m.poly([V(x-.725,1.6,z+.05),V(x-.725,-1.6,z+.05),V(x-.725,-1.6,z+1.04),V(x-.725,1.6,z+1.04)],'cloth_royal'); m.poly([V(x-.73,1.75,z+.80),V(x-.73,-1.75,z+.80),V(x-.73,-1.75,z+1.13),V(x-.73,1.75,z+1.13)],'cloth_linen'); m.box((x-.73,-1.76,z+1.12),(x+.3,1.76,z+1.135),'cloth_linen')
    xb=x+.5; m.box((xb,-2.3,z+1.12),(xb+.14,2.3,z+1.35),'gold')                     # gilded polyptych
    for k,(yy,w,h) in enumerate(((0,1.15,2.7),(-1.0,.80,2.05),(1.0,.80,2.05),(-1.82,.76,1.7),(1.82,.76,1.7))):
        f=flat((xb,yy+w/2),(xb,yy-w/2)); wall(m,f,0,w,z+1.35,z+1.35+h,'gold',[op(w/2,z+1.45,w-.16,h-.2,'point','open',0,.05,sill=False)],zg=-30,top=60); A=arch('point',w-.16,5); zs=z+1.45+h-.2-max(q for _,q in A); m.poly([f(w/2-(w-.16)/2,z+1.45,.05),f(w/2+(w-.16)/2,z+1.45,.05)]+[f(w/2+a,zs+b,.05) for a,b in A[::-1]],'altarpaint',uv=[(k*.2,0),(k*.2+.2,0)]+[(k*.2+.1+a/(w-.16)*.2,(zs+b-z-1.45)/(h-.2)) for a,b in A[::-1]]); 
        from landmarks import gablet,pinnacle; m.poly([V(xb-.02,yy+w/2+.03,z+1.35+h),V(xb-.02,yy-w/2-.03,z+1.35+h),V(xb-.02,yy,z+1.35+h+w*.85)],'gold'); pinnacle(m,xb+.05,yy+w/2,z+1.35+h-.3,.13,.9,'gold',gab=False)
    for yy in(-1.45,-1.05,-.7,.7,1.05,1.45): candlestand(m,x-.1,yy,z+1.13,.48)
    with m.at(T((x-.1,0,z+1.13))): m.lathe([(.16,0),(.16,.03),(.05,.08),(.03,.3),(.07,.33),(.03,.36),(.03,.42)],10,'gold'); m.box((-.03,-.03,.42),(.03,.03,1.15),'gold'); m.box((-.03,-.22,.85),(.03,.22,.92),'gold')
    for yy in(-3.1,3.1): candlestand(m,x-2.2,yy,z,1.75); candlestand(m,x-1.2,yy*1.12,z,1.75)
def rood(m,x,ni):
    """painted cross on a beam over the choir entrance, low traceried screen beneath"""
    from landmarks import statue; m.box((x-.16,-ni,9.3),(x+.16,ni,9.65),'timber',grain=(0,1,0)); [m.obox((x,s*ni*.98,8.1),(x,s*(ni-1.5),9.35),.2,.2,'timber') for s in(-1,1)]
    m.box((x-.09,-.14,9.65),(x+.09,.14,14.3),'timber_lt',grain=(0,0,1)); m.box((x-.09,-1.55,12.35),(x+.09,1.55,12.65),'timber_lt',grain=(0,1,0)); [m.box((x-.11,a-.22,b-.22),(x+.11,a+.22,b+.22),'gold') for a,b in((-1.6,12.5),(1.6,12.5),(0,14.35))]
    with m.at(T((x-.16,0,10.7),-math.pi/2,(1,1,1))): m.lathe([(.06,0),(.09,.5),(.13,.9),(.16,1.25),(.18,1.45),(.07,1.62)],10,'skin'); m.lathe([(0,1.6),(.09,1.68),(.11,1.80),(.07,1.93),(0,1.95)],9,'leather'); m.lathe([(.15,.72),(.17,.95),(.14,1.0)],10,'cloth_linen'); [m.obox((s*.15,0,1.48),(s*1.25,-.0,1.86),.09,.09,'skin',grain=False) for s in(-1,1)]
    for s in(-1,1):
        with m.at(T((x,s*2.6,9.65),-math.pi/2)): statue(m,0,0,0,1.9,'timber_lt')
        f=flat((x-.1,s*ni),(x-.1,s*1.15)) if s>0 else flat((x-.1,s*1.15),(x-.1,s*ni)); wall(m,f,0,f.L,0,1.25,'intstone',[op(f.L*(k+.5)/5,.3,.62,.8,'point','open',0,.2,sill=False) for k in range(5)],zg=-30,top=60); m.box((x-.18,min(s*ni,s*1.1),1.25),(x+.2,max(s*ni,s*1.1),1.37),'marble')
def pulpit(m,x,y):
    with m.at(T((x,y,0),math.pi/8)):
        m.lathe([(.5,0),(.5,.15),(.22,.3),(.2,1.3),(.42,1.8),(1.0,2.05),(1.0,2.2),(.92,2.25),(.92,3.15),(1.02,3.2),(1.02,3.32),(.88,3.32),(.88,2.3)],8,'marble',smooth=False); m.lathe([(.9,2.3),(0,2.3)],8,'plank',smooth=False); m.lathe([(0,5.5),(1.1,5.5),(1.15,5.75),(.8,5.85),(.1,7.4),(0,7.45)],8,'timber',smooth=False)
    for i in range(12): a=.6+i*.17; z=2.2*(i+1)/12; m.box((x+1.4*math.cos(a+1.2)-.28,y-1.0+i*.0+1.2*math.sin(a+1.2)-.2,z-.12),(x+1.4*math.cos(a+1.2)+.28,y-1.0+1.2*math.sin(a+1.2)+.2,z),'plank') if not LOD[0] else None
def font(m,x,y):
    with m.at(T((x,y,0),math.pi/8)): m.lathe([(1.5,0),(1.5,.16),(1.1,.16),(1.1,.32)],8,'marble',smooth=False); m.lathe([(.55,.32),(.55,.45),(.3,.55),(.28,.95),(.62,1.12),(.68,1.18),(.68,1.5),(.72,1.52),(.72,1.6),(.55,1.6),(.5,1.3),(0,1.28)],8,'marble',smooth=False); m.lathe([(.55,1.52),(0,1.52)],8,'water',smooth=False); m.lathe([(0,0)],3,'gold') if 0 else None
def tomb(m,x,y,a):
    with m.at(T((x,y,0),a)):
        m.box((-1.3,-.75,0),(1.3,.75,.14),'marble'); m.box((-1.15,-.6,.14),(1.15,.6,.95),'marble'); m.box((-1.22,-.67,.95),(1.22,.67,1.07),'marbledark')
        if not LOD[0]:
            for i in range(7):
                for s in(-1,1): 
                    with m.at(T((-.96+i*.32,s*.63,.2),0 if s<0 else math.pi)): from landmarks import statue; statue(m,0,0,0,.62,'marble')
        with m.at(T((-1.0,0,1.22),math.pi/2*-1,(1,1,1),0)):
            pass
        for (r0,h0,x0),(r1,h1,x1) in zip([(.16,.10,-.98),(.13,.12,-.82),(.28,.15,-.62),(.30,.17,-.3),(.24,.14,.1),(.22,.13,.6),(.13,.12,.95)][:-1],[(.13,.12,-.82),(.28,.15,-.62),(.30,.17,-.3),(.24,.14,.1),(.22,.13,.6),(.13,.12,.95)]):
            k=8; f=lambda r,h,xx:[V(xx,r*math.cos(t),1.07+h*1.5*math.sin(t)) for t in np.linspace(0,math.pi,k+1)]; A,B=f(r0,h0,x0),f(r1,h1,x1); [m.poly([A[i],A[i+1],B[i+1],B[i]],'marble',smooth=True) for i in range(k)]
        m.box((-1.12,-.22,1.07),(-.78,.22,1.17),'marble')
def shafts(m,f,ops,sun,mat='lightshaft',L=26.,D=.6,every=1):
    """faint light beams entering through windows (display geometry only)"""
    s=-norm(np.array(sun,float))
    for o in ops[::every]:
        w=o['w']*.42; z0,z1=o['z']+.4,o['z']+o['h']-.6; a=[f(o['u']-w,z0,D),f(o['u']+w,z0,D),f(o['u']+w,z1,D),f(o['u']-w,z1,D)]; n=f(0,0,-1)-f(0,0,0)
        if n@np.array(sun)<.12: continue
        l=min(L,(z1+0.)/max(-s[2],.05)); b=[p+s*l for p in a]
        for i in range(4): j=(i+1)%4; m.poly([a[i],a[j],b[j],b[i]],mat,uv=[(0 if i%2==0 else 0,0),(1,0),(1,1),(0,1)])
# ================================================================== royal chapel
def chapel_interior(m,L,w,h,n,bay):
    hw=w/2; xe=n*bay; D=.68; ni=hw-D; zs,zc=11.6,h-.35; S='gildpaint'; m.zg=-30; m.top=60; m.soot=0.
    A=[-math.pi/2+math.pi*i/5 for i in range(6)]; q=[(1.15,-hw+.1),(xe,-hw+.1)]+[(xe+(hw-.1)*math.cos(a),(hw-.1)*math.sin(a)) for a in A[1:-1]]+[(xe,hw-.1),(1.15,hw-.1)]; m.poly([V(a,b,.05) for a,b in q],'encaustic',uv=q)
    for i in range(n): vault(m,i*bay+(1.1 if i==0 else 0),(i+1)*bay,-ni,ni,zs,zc,'starvault',S,k=.72,n=10 if not LOD[0] else 5)
    k=8 if not LOD[0] else 4; rr=np.linspace(0,1,k+1); cc=np.linspace(-1,1,k+1)
    for i in range(5):
        t0,t1=A[i],A[i+1]; Pz=lambda r,c:V(xe+ni*r*math.cos((t0+t1)/2+c*(t1-t0)/2),ni*r*math.sin((t0+t1)/2+c*(t1-t0)/2),zs+(zc-zs)*max(P_(r),P_(c)*.94 if r>.02 else 1))
        for a in range(k):
            for d in range(k): Q=[Pz(rr[a],cc[d]),Pz(rr[a],cc[d+1]),Pz(rr[a+1],cc[d+1]),Pz(rr[a+1],cc[d])]; Q=Q[1:] if a==0 else Q; m.poly(Q[::-1],'starvault',uv=[(e[0],e[1]) for e in Q[::-1]])
        if i: rib(m,[V(xe+ni*r*math.cos(t0),ni*r*math.sin(t0),zs+(zc-zs)*P_(r)-.02) for r in np.linspace(1,0,10)],V(-math.sin(t0),math.cos(t0),0),S,.72)
    pts=[(i*bay,s*ni) for i in range(1,n+1) for s in(1,-1)]+[(xe+ni*math.cos(a),ni*math.sin(a)) for a in A[1:-1]]
    for x,y in pts:
        a=math.atan2(-y,(-(x-xe) if x>xe else 0)+1e-6) if x>xe else (-math.pi/2 if y>0 else math.pi/2); d=V(math.cos(a),math.sin(a)); t=V(-d[1],d[0])
        for o,r in((0,.13),(-.24,.085),(.24,.085)): p=V(x,y)+t*o+d*(.06 if o==0 else 0); shaft(m,p[0],p[1],.05,zs+.05,r,S,cm='gold')
        p=V(x,y)+d*.34; statue_on(m,p[0],p[1],4.9,1.7,a+math.pi/2,'painted')
    for s in(1,-1):
        f=flat((1.15,s*ni),(xe,s*ni)) if s>0 else flat((xe,s*ni),(1.15,s*ni)); sb(m,f,0,f.L,4.55,4.82,.12,'gold'); sb(m,f,0,f.L,.05,.5,.35,'marble')
        for i in range(n):
            u=(i+.5)*bay-1.15 if s>0 else xe-(i+.5)*bay
            for d in(-1.15,0,1.15):
                if not .5<u+d<f.L-.5: continue
                A2=arch('point',.95,5 if not LOD[0] else 2); zz=3.1; [bar(m,f,(u+d+a[0],zz+a[1]),(u+d+b[0],zz+b[1]),.09,-.10,0,'gold') for a,b in zip(A2[:-1],A2[1:])]; m.poly([f(u+d-.46,.55,-.012),f(u+d+.46,.55,-.012),f(u+d+.46,3.1,-.012),f(u+d-.46,3.1,-.012)],'diaper',uv=[(0,0),(.92,0),(.92,2.55),(0,2.55)]); [shaft(m,*f(u+d+e,0,-.08)[:2],.5,3.1,.045,'gildpaint',seg=6,cm='gold') for e in(-.5,)]
    m.box((xe-1.6,-ni+.05,.05),(xe+2.6,ni-.05,.21),'marble'); m.box((xe-1.2,-ni+.4,.21),(xe+2.6,ni-.4,.37),'marble'); altar_small(m,xe+1.7,.37)
    for x in(4.,10.,16.): chandelier(m,x,0,6.2,.62,8,zc-.3,'gold')
    for s in(1,-1): candlestand(m,xe-.6,s*2.6,.21,1.6); candlestand(m,xe-1.,s*3.2,.21,1.6); m.box((8,s*2.6-.2,.05),(15,s*2.6+.2,.5),'plank',grain=(1,0,0)); m.box((8,s*2.6-.22,.5),(15,s*2.6+.22,.56),'timber',grain=(1,0,0))
def altar_small(m,x,z):
    m.box((x-.5,-1.2,z),(x+.4,1.2,z+1.),'marble'); m.box((x-.58,-1.3,z+1.),(x+.45,1.3,z+1.08),'marble'); m.poly([V(x-.585,1.1,z+.05),V(x-.585,-1.1,z+.05),V(x-.585,-1.1,z+1.03),V(x-.585,1.1,z+1.03)],'cloth_royal')
    for a in(-1.1,1.1):                                                              # canopy sheltering a gold shrine
        for b in(-.45,.45): shaft(m,x+.1+b,a,z+1.08,z+3.4,.05,'gold',seg=8)
    from landmarks import pinnacle,gablet
    for k in range(4):
        with m.at(T((x+.1,0,0),k*math.pi/2)): a,b=(.45,1.1) if k%2==0 else (1.1,.45); f=flat((-a,-b),(a,-b)); wall(m,f,0,2*a,z+3.0,z+3.7,'gold',[op(a,z+3.0,2*a-.24,.62 if a<1 else .66,'seg' if a>1 else 'point','open',0,.05,sill=False)],zg=-30,top=60)
    for a in(-1.1,1.1): [pinnacle(m,x+.1+b,a,z+3.7,.16,.9,'gold',gab=False) for b in(-.45,.45)]
    pinnacle(m,x+.1,0,z+3.7,.8,2.4,'gold',gab=True); m.box((x-.15,-.55,z+1.6),(x+.35,.55,z+2.05),'gold'); m.poly([V(x-.17,-.58,z+2.05),V(x-.17,.58,z+2.05),V(x+.1,.5,z+2.45),V(x+.1,-.5,z+2.45)],'gold'); m.poly([V(x+.37,.58,z+2.05),V(x+.37,-.58,z+2.05),V(x+.1,-.5,z+2.45),V(x+.1,.5,z+2.45)],'gold'); m.box((x-.05,-.4,z+1.08),(x+.25,.4,z+1.6),'marble'); [candlestand(m,x-.3,a,z+1.08,.4) for a in(-1.,-.7,.7,1.)]
# ================================================================== great hall (local: x along the range, y 0..dep, floor z)
def hall_interior(m,x0,x1,dep,z,z1,rh,ops_s,ops_n,L):
    D=.75; ya,yb=D,dep-D; S='hallplaster'; m.zg=-30; m.top=z1+40; m.soot=.05; H=z1-z; ym=dep/2; r=m.r
    for x in np.arange(x0,x1,2.4):
        for y in np.arange(ya-.7,yb+.7,2.4): e,f_=min(x+2.4,x1),min(y+2.4,yb+.7); m.poly([V(x,y,z+.07),V(e,y,z+.07),V(e,f_,z+.07),V(x,f_,z+.07)],'floortile',uv=[(x,y),(e,y),(e,f_),(x,f_)])
    # end walls and boarded roof lining
    zl=z1-1.7; t=math.tan(math.radians(60)); zr=zl+(ym-ya)*t
    for xx,sg in((x0,1),(x1,-1)):
        f=flat((xx,yb),(xx,ya)) if sg<0 else flat((xx,ya),(xx,yb)); f=flat((xx,ya-.1),(xx,yb+.1)) if sg<0 else flat((xx,yb+.1),(xx,ya-.1)); W=f.L; wall(m,f,0,W,z,zl,S,[op(W/2+q*3.6,z,1.3,2.5,'point','door',.16,.25,sill=False) for q in((-1,1) if sg<0 else ())],fmat='intstone',zg=-30,top=z1+40); m.poly([f(0,zl),f(W,zl),f(W/2,zr+.1)],S)
    for s in(0,1):
        a=[V(x0,ya-.05,zl-.1),V(x1,ya-.05,zl-.1),V(x1,ym,zr),V(x0,ym,zr)] if s==0 else [V(x1,yb+.05,zl-.1),V(x0,yb+.05,zl-.1),V(x0,ym,zr),V(x1,ym,zr)]; m.poly(a[::-1],'plank',grain=(0,0,1) if 0 else norm(a[3]-a[0]))
        for k in range(1,6): e=a[0]+(a[3]-a[0])*k/6; g=a[1]+(a[2]-a[1])*k/6; m.obox(e-V(0,0,.12),g-V(0,0,.12),.2,.22,'timber')
        m.box((x0,(ya if s==0 else yb-.3),zl-.55),(x1,(ya+.3 if s==0 else yb),zl-.15),'timber',grain=(1,0,0))
    n=6
    for i in range(n+1):                                                             # hammerbeam trusses
        x=x0+.25+(x1-x0-.5)*i/n
        for s in(1,-1):
            y0=ya if s>0 else yb; Y=lambda d:y0+s*d
            m.obox((x,Y(0),zl-.2),(x,Y(2.5),zl-.2),.30,.36,'timber'); m.obox((x,Y(2.35),zl-.1),(x,Y(2.35),zl+2.2*t*.93),.26,.26,'timber',up=(0,1,0)); m.obox((x,Y(.1),zl-.05),(x,ym,zr-.25),.28,.34,'timber')
            c=[V(x,Y(.12+2.15*(1-math.cos(a))),zl-3.2+2.95*math.sin(a)) for a in np.linspace(0,math.pi/2,7 if not LOD[0] else 4)]; [m.obox(a,b,.26,.28,'timber') for a,b in zip(c[:-1],c[1:])]
            c=[V(x,Y(2.35+(ym-ya-2.35)*(1-math.cos(a))),zl+.1+3.7*math.sin(a)) for a in np.linspace(0,math.pi/2,8 if not LOD[0] else 4)]; [m.obox(a,b,.24,.28,'timber') for a,b in zip(c[:-1],c[1:])]
            m.obox((x,Y(.0),zl-3.3),(x,Y(.42),zl-3.3),.34,.4,'intstone',grain=False)
            if not LOD[0]:                                                            # carved angel with a shield on every hammer
                from landmarks import statue
                with m.at(T((x,Y(2.62),zl-.75),-s*math.pi/2+(math.pi if s<0 else 0)*0,(1,1,1))): m.lathe([(.05,0),(.15,.1),(.14,.4),(.2,.55),(.08,.7),(.1,.8),(.06,.93),(0,.95)],8,'timber_lt'); [m.poly([V(q*.08,.05,.25),V(q*.75,.12,.95),V(q*.6,.12,.35),V(q*.3,.08,.05)],'gold') for q in(-1,1)]; m.poly([V(-.16,-.2,.42),V(.16,-.2,.42),V(.16,-.2,.2),V(0,-.2,.02),V(-.16,-.2,.2)][::-1],'cloth_royal')
        m.obox((x,Y(2.35) if 0 else ya+2.35,zl+3.95),(x,yb-2.35,zl+3.95),.28,.34,'timber'); m.obox((x,ym,zl+3.95),(x,ym,zr-.2),.24,.24,'timber',up=(0,1,0))
    # ---- dais, throne and canopy at the west end
    for k in range(3): m.box((x0,ya-.1,z+.05),(x0+6.6-.55*k,yb+.1,z+.05+.17*(k+1)),'marble' if k<2 else 'floortile')
    zd=z+.56; throne(m,x0+1.7,ym,zd); xw=x0+.06
    fw=flat((x0,yb),(x0,ya)); fw=flat((xw,yb),(xw,ya)) if 0 else flat((xw,ya),(xw,yb)); 
    n_=16; w=3.8; hh=7.9; ztop=z+10.9                                                 # cloth of estate
    for i in range(n_):
        for j in range(8):
            f=lambda a,b:V(xw+.08+.05*math.sin(a*16)+.03*math.sin(b*9+a*5),ym-w/2+w*a,ztop-hh*b); q=[f(i/n_,(j+1)/8),f((i+1)/n_,(j+1)/8),f((i+1)/n_,j/8),f(i/n_,j/8)]; m.poly(q,'gold' if i in(0,n_-1) else 'cloth_royal',smooth=True)
    e=lambda a,b:V(xw+.22,ym-w/2+w*a,ztop-hh*b); m.poly([e(.16,.66),e(.52,.66),e(.34,.46)],'cloth_linen'); m.poly([e(.38,.66),e(.86,.66),e(.62,.37)],'cloth_linen'); m.poly([e(.16,.695),e(.86,.695),e(.86,.67),e(.16,.67)],'gold'); [m.poly([e(.30+.1*k,.29),e(.40+.1*k,.29),e(.35+.1*k,.22)],'gold') for k in range(4)]; m.poly([e(.30,.315),e(.70,.315),e(.70,.29),e(.30,.29)],'gold')
    m.box((x0,ym-2.1,ztop),(x0+2.7,ym+2.1,ztop+.18),'timber'); 
    for i in range(14 if not LOD[0] else 7):                                          # valance
        N=14 if not LOD[0] else 7; a,b=ym-2.1+4.2*i/N,ym-2.1+4.2*(i+1)/N; m.poly([V(x0+2.72,a,ztop+.1),V(x0+2.72,b,ztop+.1),V(x0+2.72,b,ztop-.55),V(x0+2.72,(a+b)/2,ztop-.85),V(x0+2.72,a,ztop-.55)],'cloth_red' if i%2 else 'gold')
    for s in(-1,1): [m.poly([V(x0+.1+2.6*i/6,ym+s*2.1,ztop+.1),V(x0+.1+2.6*(i+1)/6,ym+s*2.1,ztop+.1),V(x0+.1+2.6*(i+1)/6,ym+s*2.1,ztop-.55),V(x0+.1+2.6*(i+.5)/6,ym+s*2.1,ztop-.85),V(x0+.1+2.6*i/6,ym+s*2.1,ztop-.55)],'cloth_red' if i%2 else 'gold') for i in range(6)]
    for s in(-1,1): tapestry(m,V(xw+.03,ym+s*4.55-1.75*1,z+3.2),V(xw+.03,ym+s*4.55+1.75,z+3.2),5.6,0 if s<0 else 1); candlestand(m,x0+3.4,ym+s*1.7,zd,1.8); candlestand(m,x0+5.,ym+s*2.6,zd,1.8); chair(m,x0+1.8,ym+s*2.6,zd,-math.pi/2 if 0 else math.pi/2,.8)
    hx0,hx1=x0+9.,x1-8.2                                                               # ---- boards, benches, feast
    for s in(-1,1): table(m,hx0,hx1,ym+s*2.55,z+.07,r)
    m.poly([V(x0+5.6,ym-.75,z+.085),V(x1-6.0,ym-.75,z+.085),V(x1-6.0,ym+.75,z+.085),V(x0+5.6,ym+.75,z+.085)],'carpet',uv=[(0,0),(1,0),(1,1),(0,1)] if 0 else [(x0+5.6,0),(x1-6.0,0),(x1-6.0,1.5),(x0+5.6,1.5)])
    for k in range(3): m.poly([V(x0+1.7+.0,ym-.75,z+.07+.17*(k+1)+.012)]*0 or [V(x0+2.6 if k==2 else x0+6.6-.55*(k+1),ym-.75,z+.062+.17*(k+1)),V(x0+6.6-.55*k,ym-.75,z+.062+.17*(k+1)),V(x0+6.6-.55*k,ym+.75,z+.062+.17*(k+1)),V(x0+2.6 if k==2 else x0+6.6-.55*(k+1),ym+.75,z+.062+.17*(k+1))],'carpet',uv=[(0,0),(1.,0),(1.,1.5),(0,1.5)])
    for x in np.linspace(hx0+2.4,hx1-2.4,3): chandelier(m,x,ym,z+7.2,1.55,14,zl+4)
    # ---- fireplaces between the north windows, tapestries, shields, gallery
    U=[o['u'] for o in ops_s]; mids=[(a+b)/2 for a,b in zip(U[:-1],U[1:]) if x0+4<(a+b)/2<x1-4]
    for s,yy in((1,yb),(-1,ya)):
        for j,x in enumerate(mids):
            if s>0 and j in(1,): fireplace(m,x,yy,z+.07,zl-2.6)
            elif abs(x-x0)>7 and x<x1-7: tapestry(m,V(x+s*1.45*-1,yy-s*.05,z+2.9),V(x+s*1.45,yy-s*.05,z+2.9),4.4,(j+(s>0))%3)
        fz=flat((x0,yy),(x1,yy)) if s>0 else flat((x1,yy),(x0,yy)); [sb(m,fz,0,x1-x0,a,b,.025,c) for a,b,c in((z+7.62,z+7.70,'gold'),(z+7.70,z+8.62,'diaper'),(z+8.62,z+8.70,'gold'))]
        for j,x in enumerate(np.arange(x0+7.5,x1-4,1.9)): shield(m,x,yy-s*.10,z+8.15,s,j)
    gallery(m,x1,ya,yb,z)
def throne(m,x,y,z):
    m.box((x-.5,y-.62,z),(x+.45,y+.62,z+.18),'marble'); m.box((x-.42,y-.5,z+.18),(x+.30,y+.5,z+.62),'gold'); m.box((x-.36,y-.42,z+.62),(x+.34,y+.42,z+.72),'cloth_red'); m.box((x-.50,y-.5,z+.18),(x-.38,y+.5,z+2.0),'gold'); m.box((x-.385,y-.36,z+.8),(x-.36,y+.36,z+1.8),'cloth_red')
    for s in(-1,1):
        m.box((x-.42,y+s*.56-.07,z+.18),(x+.36,y+s*.56+.07,z+1.05),'gold'); 
        with m.at(T((x+.36,y+s*.56,z+1.05))): m.lathe([(.09,0),(.11,.06),(.05,.12),(.10,.2),(.06,.3),(0,.32)],10,'gold')
        from landmarks import pinnacle; pinnacle(m,x-.44,y+s*.5,z+2.0,.16,1.1,'gold',gab=False)
    f=flat((x-.38,y-.5),(x-.38,y+.5)); m.poly([f(0,z+2.0),f(1.,z+2.0),f(.5,z+2.75)],'gold'); m.poly([f(1.,z+2.0,.12),f(0,z+2.0,.12),f(.5,z+2.75,.12)],'gold')
def chair(m,x,y,z,a,s=1.):
    with m.at(T((x,y,z),a,(s,s,s))): m.box((-.33,-.3,.42),(.33,.3,.5),'timber'); [m.box((i*.3-.04,j*.27-.04,0),(i*.3+.04,j*.27+.04,.42 if j<0 else 1.5),'timber') for i in(-1,1) for j in(-1,1)]; m.box((-.3,.24,.5),(.3,.29,1.45),'plank'); m.box((-.28,-.26,.5),(.28,.22,.56),'cloth_red')
def table(m,xa,xb,y,z,r):
    """trestle board laid for a feast, benches either side"""
    n=int((xb-xa)/2.6); m.box((xa,y-.46,z+.74),(xb,y+.46,z+.80),'plank',grain=(1,0,0)); m.poly([V(xa-.05,y-.50,z+.804),V(xb+.05,y-.50,z+.804),V(xb+.05,y+.50,z+.804),V(xa-.05,y+.50,z+.804)],'cloth_linen')
    for s in(-1,1): 
        k=int((xb-xa)/.5) if not LOD[0] else 4; X=np.linspace(xa-.05,xb+.05,k+1); q=lambda i,t:V(X[i],y+s*(.505+.03*math.sin(i*2.3)*t),z+.804-(.30+.03*math.sin(i*1.7))*t); [m.poly([q(i,1),q(i+1,1),q(i+1,0),q(i,0)],'cloth_linen',smooth=True) for i in range(k)]
        m.box((xa+.1,y+s*.98-.16,z+.40),(xb-.1,y+s*.98+.16,z+.45),'plank',grain=(1,0,0)); [m.box((x-.05,y+s*.98-.14,z),(x+.05,y+s*.98+.14,z+.4),'timber') for x in np.linspace(xa+.5,xb-.5,n+1)]
    for x in np.linspace(xa+.6,xb-.6,n+1): m.box((x-.05,y-.36,z+.0),(x+.05,y+.36,z+.08),'timber'); m.box((x-.05,y-.06,z),(x+.05,y+.06,z+.74),'timber'); m.box((x-.05,y-.36,z+.66),(x+.05,y+.36,z+.74),'timber')
    zt=z+.806; k=int((xb-xa)/.62)
    if LOD[0]:
        for i in range(0,k,3): candlestand(m,xa+.4+i*.62,y,zt,.34)
        return
    for i in range(k):
        x=xa+.35+i*.62
        for s in(-1,1):
            with m.at(T((x+r.normal(0,.03),y+s*.31,zt))): m.lathe([(0,.006),(.07,.006),(.115,.018),(.12,.022)],16,'tin'); 
            if r.random()<.7: 
                with m.at(T((x+.03,y+s*.31,zt+.012))): c=str(r.choice(['leather','hay','roof_tile','wool_ochre'])); m.lathe([(.075,0),(.07,.03),(.04,.055),(0,.06)],9,c)
            with m.at(T((x+.17,y+s*.24,zt))): g=str(r.choice(['gold','tin','gold'])); m.lathe([(.035,0),(.036,.006),(.008,.014),(.007,.06),(.02,.07),(.034,.10),(.036,.14),(.033,.14),(.03,.10),(0,.085)],12,g)
        t=i%6
        if t==0:
            for d in(-.0,): candlestand(m,x+.3,y+d,zt,.36)
        elif t==2:
            with m.at(T((x,y,zt))): m.lathe([(0,.01),(.16,.01),(.26,.035),(.27,.045)],18,'tin'); m.lathe([(0,.03),(.18,.04),(.19,.10),(.12,.17),(0,.19)],12,'leather')
        elif t==3:
            with m.at(T((x,y,zt))): m.lathe([(.05,0),(.075,.03),(.08,.10),(.05,.18),(.035,.23),(.045,.26),(.04,.26),(.03,.22)],14,'tin')
        elif t==4:
            with m.at(T((x,y,zt))): m.lathe([(0,.01),(.06,.01),(.05,.06),(.15,.10),(.17,.12)],16,'gold')
            for q in range(14): a=r.uniform(0,6.28); e=.11*math.sqrt(r.random()); sph(m,x+e*math.cos(a),y+e*math.sin(a),zt+.13+(.05 if e<.05 else 0),.035,str(r.choice(['cloth_red','cloth_ochre','cloth_green'])))
        elif t==5:
            for q in range(3): sph(m,x+r.normal(0,.08),y+r.normal(0,.06),zt+.05,.075,'hay',(1.4,1.,.7),r.uniform(0,3))
def sph(m,x,y,z,r,mat,s=(1,1,1),a=0.):
    with m.at(T((x,y,z),a,(r*s[0],r*s[1],r*s[2]))): m.lathe([(math.cos(t),math.sin(t)) for t in np.linspace(-math.pi/2,math.pi/2,7)],10,mat)
def tapestry(m,a,b,h,k):
    n=14 if not LOD[0] else 1; d=(b-a); nn=norm(np.cross(d,V(0,0,1))); L=np.linalg.norm(d); m.obox(a+V(0,0,h+.04)+nn*.05-norm(d)*.12,b+V(0,0,h+.04)+nn*.05+norm(d)*.12,.05,.05,'timber')
    P=lambda t,v:a+d*t+V(0,0,h*v)+nn*(.04+.028*math.sin(t*19)*(1-v*.8)+.012*math.sin(t*41+v*3)*(1-v))
    for i in range(n):
        for j in range(4 if not LOD[0] else 1): J=4 if not LOD[0] else 1; q=[(i/n,j/J),((i+1)/n,j/J),((i+1)/n,(j+1)/J),(i/n,(j+1)/J)]; m.poly([P(*e) for e in q],f'tapestry{k}',uv=q,smooth=True)
def shield(m,x,y,z,s,k):
    q=[(-.28,.40),(.28,.40),(.28,.02),(.17,-.24),(0,-.42),(-.17,-.24),(-.28,.02)]; c=[('cloth_royal','gold'),('cloth_red','cloth_linen'),('gold','cloth_red'),('cloth_linen','cloth_royal'),('cloth_green','gold')][k%5]; P=lambda a,b,d=0:V(x+s*-a,y-s*(.02+d+.05*(1-(a/.28)**2)),z+b); m.poly([P(a,b) for a,b in q],c[0])
    if k%3==0: m.poly([P(-.28,.0,.004),P(-.16,-.2,.004),P(.28,.28,.004),P(.28,.40,.004),P(.2,.40,.004)],c[1])
    elif k%3==1: m.poly([P(-.06,.4,.004),P(.06,.4,.004),P(.06,-.34,.004),P(-.06,-.34,.004)],c[1]); m.poly([P(-.28,.16,.004),P(-.28,.04,.004),P(.28,.04,.004),P(.28,.16,.004)],c[1])
    else: m.poly([P(-.28,-.0,.004),P(0,.24,.004),P(.28,0,.004),P(.28,-.12,.004),P(0,.12,.004),P(-.28,-.12,.004)],c[1])
def fireplace(m,x,y,z,ztop):
    """great hooded chimneypiece on the north wall (y = wall face)"""
    for s in(-1,1): m.box((x+s*1.5-.22,y-.95,z),(x+s*1.5+.22,y,z+1.9),'intstone'); m.box((x+s*1.5-.30,y-1.08,z+1.9),(x+s*1.5+.30,y,z+2.15),'ashlar'); shaft(m,x+s*1.5,y-.98,z,z+1.9,.11,'marbledark')
    m.box((x-1.85,y-1.15,z+2.15),(x+1.85,y,z+2.65),'ashlar'); h0,h1=z+2.65,min(ztop,z+7.6); a=[V(x-1.7,y-1.02,h0),V(x+1.7,y-1.02,h0),V(x+.75,y-.42,h1),V(x-.75,y-.42,h1)]; m.poly(a,'intstone'); m.poly([a[1],V(x+1.7,y,h0),V(x+.75,y,h1),a[2]],'intstone'); m.poly([V(x-1.7,y,h0),a[0],a[3],V(x-.75,y,h1)],'intstone'); m.box((x-.8,y-.45,h1),(x+.8,y,h1+.2),'ashlar')
    m.poly([V(x-.42,y-.92,h0+.55),V(x+.42,y-.92,h0+.55),V(x+.42,y-.86,h0+1.1),V(x,y-.80,h0+1.6),V(x-.42,y-.86,h0+1.1)] if 0 else [V(x,y-.965,h0+.35),V(x+.45,y-.90,h0+.85),V(x+.45,y-.84,h0+1.45),V(x-.45,y-.84,h0+1.45),V(x-.45,y-.90,h0+.85)],'cloth_royal')
    m.box((x-1.28,y-.12,z),(x+1.28,y+.0,z+2.2),'sootstone'); m.box((x-1.5,y-1.5,z),(x+1.5,y,z+.10),'ashlar'); r=np.random.default_rng(int(abs(x)*10))
    for s in(-1,1): m.box((x+s*.6-.03,y-.95,z+.1),(x+s*.6+.03,y-.35,z+.16),'iron'); m.box((x+s*.6-.03,y-.97,z+.1),(x+s*.6+.03,y-.90,z+.62),'iron')
    for i in range(7): a=r.uniform(-.2,.2); m.obox((x-.75,y-.45-.09*(i%4)+a*.3,z+.22+.13*(i//4)),(x+.75,y-.48-.09*(i%4)-a*.3,z+.24+.13*(i//4)+a*.15),.13,.12,'charlog')
    for i in range(26 if not LOD[0] else 9): px,py=x+r.normal(0,.36),y-.55+r.normal(0,.10); h=r.uniform(.35,.95)*(1-abs(px-x)*.7); w=r.uniform(.05,.12); a=r.uniform(0,3.14); d=V(math.cos(a),math.sin(a),0); q=[V(px,py,z+.28)-d*w*.6,V(px,py,z+.28)+d*w*.6,V(px,py,z+.28+h*.4)+d*w,V(px+r.normal(0,.05),py,z+.28+h),V(px,py,z+.28+h*.4)-d*w]; m.poly(q,'fire',uv=[(0,0),(1,0),(1,.4),(.5,1),(0,.4)])
def gallery(m,x1,ya,yb,z):
    """carved screen and minstrels' gallery at the low end"""
    x=x1-5.6; W=yb-ya+.2; f=flat((x,yb+.1),(x,ya-.1)); zz=z+.07
    wall(m,f,0,W,zz,zz+4.2,'plank',[op(W*.27,zz,2.2,3.3,'point','open',.14,.14,fmat='timber',sill=False),op(W*.73,zz,2.2,3.3,'point','open',.14,.14,fmat='timber',sill=False)]+[op(W*k,zz+1.2,.9,1.9,'point','dark',.10,.08,fmat='timber',sill=False) for k in(.06+.0,.44,.56,.94)],fmat='timber',zg=-30,top=60)
    [bar(m,f,(W*k,zz),(W*k,zz+4.2),.16,-.08,.02,'timber') for k in(.003,.12,.42,.5,.58,.88,.997)]; m.box((x,ya-.1,zz+4.2),(x1,yb+.1,zz+4.45),'timber',grain=(0,1,0)); 
    from landmarks import balustrade; balustrade(m,f,0,W,zz+4.45,1.05,'timber_lt',over=.05); [m.obox((x-.02,y,zz+3.2),(x-.6,y,zz+4.2),.16,.16,'timber') for y in np.linspace(ya+.2,yb-.2,7)]
