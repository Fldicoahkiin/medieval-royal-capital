"""City plan of Flacier: river, terrain, streets, walls, landmark sites, house lots.  Units: metres, X east, Y north."""
import numpy as np, math
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity, prepared

def ss(a,b,x):
    t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)

def spline(pts,step=1.0):
    """Resample a control polyline (any dim) as a centripetal-ish cubic spline at ~step metres."""
    p=np.asarray(pts,float); d=np.r_[0,np.cumsum(np.sqrt(np.hypot(*np.diff(p[:,:2],axis=0).T)))]
    cs=CubicSpline(d,p,bc_type='natural'); t=np.linspace(0,d[-1],9000); q=cs(t)
    if p.shape[1]>2: q[:,2]=np.interp(t,d,p[:,2]); 
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(q[:,:2],axis=0).T))]; n=max(2,int(round(s[-1]/step))+1); 
    u=np.linspace(0,s[-1],n); out=np.stack([np.interp(u,s,q[:,k]) for k in range(q.shape[1])],1)
    if p.shape[1]>2:
        k=np.hanning(13); k/=k.sum(); z=np.pad(out[:,2],6,mode='edge'); z=np.convolve(z,k,'valid'); z[0],z[-1]=out[0,2],out[-1,2]; out[:,2]=z
    return out

# ------------------------------------------------------------------ river
RIVER=spline([(-9000,-1500),(-5200,900),(-2700,-250),(-1650,420),(-1000,300),(-660,215),(-450,95),(-345,-70),(-195,-212),(0,-275),(190,-255),(335,-160),(405,0),(450,180),(580,330),(1000,430),(1700,250),(2900,900),(5400,200),(9000,1500)],4)
RHALF=29.0; WATER=0.0; QZ=2.75
_rt=cKDTree(RIVER[:,:2]); _rx,_ry=RIVER[:,0],RIVER[:,1]
def river_sd(x,y):
    """signed distance to river centreline; + on the city side"""
    d,_=_rt.query(np.stack([np.ravel(x),np.ravel(y)],1)); d=d.reshape(np.shape(x))
    return np.where(y>np.interp(x,_rx,_ry),d,-d)

# ------------------------------------------------------------------ sites
CASTLE=dict(c=(-165,135),z=74)          # Upper Castle on the crag
CATH=dict(x0=62,x1=176,y=86,z=46)       # cathedral, west front at x0
QCASTLE=dict(c=(272,232),z=48)          # Queen's Castle on the east hill
RFORT=dict(c=(-341,92),z=11)            # River Fort at the west bend
def rect(cx,cy,w,h,a=0): return affinity.rotate(box(cx-w/2,cy-h/2,cx+w/2,cy+h/2),a,origin=(cx,cy))
CASTLE_OUT=np.array([(-92,92),(-128,62),(-178,58),(-228,76),(-262,112),(-268,156),(-240,192),(-192,208),(-142,200),(-104,172),(-86,132)],float)
INNER=np.array([(-158,92),(-206,92),(-236,120),(-238,156),(-214,186),(-160,184)],float)
QC_OUT=np.array([(236,206),(262,190),(300,194),(322,220),(318,256),(292,276),(256,272),(234,244)],float)
RF_OUT=np.array([(-376,72),(-344,52),(-314,60),(-304,92),(-314,122),(-346,132),(-376,112)],float)
SQUARE=Polygon([(2,50),(62,44),(64,128),(8,130),(-4,96)])
FISH=Polygon([(6,-196),(76,-198),(80,-158),(44,-146),(4,-160)])
LAND=[Polygon(CASTLE_OUT).buffer(16),Polygon(QC_OUT).buffer(9),Polygon(RF_OUT).buffer(8),box(58,50,182,122),SQUARE.buffer(1),FISH.buffer(1)]

# ------------------------------------------------------------------ streets: name -> (width, stairs?, control points xyz)
ST={
'road_s':(6.5,0,[(120,-560,34),(96,-470,33),(72,-418,30),(96,-378,22),(74,-344,13),(62,-322,9.6)]),
'bridge':(9,0,[(62,-322,9.6),(56,-296,11.2),(50,-270,12),(44,-246,11.2),(39,-222,9.6)]),
'gate_s':(9,0,[(39,-222,9.6),(38,-205,9.8),(38,-178,10.6)]),
'market':(8.2,0,[(38,-178,10.6),(62,-146,13),(98,-112,17.5),(121,-72,23),(125,-26,30),(108,14,37),(80,38,42.6),(48,58,46)]),
'high':(8.0,0,[(26,86,46),(0,86,46.6),(-28,95,52),(-52,106,57.5),(-74,116,62)]),
'castle_rd':(6,0,[(-74,116,62),(-86,116,63.0),(-104,118.5,65.3),(-119,122,67.0),(-130,130,67.0),(-139,135.5,67.0)]),
'vennel':(4.2,1,[(-118,-178,8.6),(-104,-128,18),(-80,-66,33),(-52,-4,46),(-38,46,50),(-28,95,52)]),
'quay_w':(5.5,0,[(38,-178,10.6),(-36,-186,9),(-118,-178,8.6),(-214,-124,8.8),(-284,-46,9),(-306,22,9.8),(-300,48,10.6)]),
'quay_e':(5.5,0,[(38,-178,10.6),(124,-186,9),(212,-160,9),(284,-92,9.4),(330,0,10.4),(354,96,12.5),(360,190,17)]),
'mid_w':(4.6,0,[(62,-146,13),(0,-126,16.5),(-104,-128,18),(-190,-78,20),(-246,-8,22),(-272,58,24),(-289,104,21),(-300,170,17),(-282,226,20)]),
'mid_e':(4.6,0,[(121,-72,23),(186,-92,19.5),(254,-46,18.5),(288,36,20),(296,120,25),(330,170,24)]),
'up_w':(4.4,0,[(125,-26,30),(50,-40,33.5),(-16,-42,36),(-80,-66,33),(-160,-30,37),(-216,26,42),(-262,54,34)]),
'up_e':(4.4,0,[(125,-26,30),(188,-22,28.5),(236,36,30),(246,108,35),(222,166,41)]),
'choir':(4.6,0,[(48,58,46),(60,38,44.5),(120,42,42),(186,52,38),(236,36,30)]),
'north':(5.0,0,[(30,120,46),(52,156,42),(128,162,41),(222,166,41),(244,196,46)]),
'gate_n':(6.5,0,[(52,156,42),(40,214,36.5),(30,280,32),(28,352,30),(20,440,28),(-30,600,30)]),
'n_w':(4.4,0,[(40,214,36.5),(-34,226,38),(-104,246,33),(-190,252,26),(-282,226,20)]),
'n_e':(4.4,0,[(40,214,36.5),(118,226,37),(200,262,37),(286,304,30),(352,262,22),(360,190,17)]),
'n_mid':(3.8,0,[(30,280,32),(-60,282,31),(-150,284,26)]),
'steps_e':(3.4,1,[(212,-160,9),(186,-92,19.5),(188,-22,28.5),(186,52,38)]),
'steps_m':(3.2,1,[(0,-126,16.5),(-16,-42,36),(-20,20,46),(-10,58,47.5),(0,86,46.6)]),
'steps_w':(3.2,1,[(-214,-124,8.8),(-190,-78,20),(-160,-30,37)]),
'suburb':(5,0,[(74,-344,13),(0,-350,12),(-90,-330,10),(-190,-300,9),(-290,-220,9)]),
'suburb_e':(5,0,[(74,-344,13),(150,-352,13),(240,-330,12),(340,-262,11)]),
}
STREET={}
for k,(w,stairs,c) in ST.items(): STREET[k]=dict(w=w,stairs=stairs,p=spline(c,1.0))
PRIORITY=['bridge','gate_s','market','high','castle_rd','quay_w','quay_e','up_w','up_e','mid_w','mid_e','north','gate_n','choir','n_w','n_e','n_mid','vennel','steps_m','steps_e','steps_w','road_s','suburb','suburb_e']
def _rooms():
    """footprints of the furnished interiors (their own floors replace the paving)"""
    import math
    x0,y=CATH['x0'],CATH['y']; ap=[(x0+88.7+12.6*math.cos(t),y+12.6*math.sin(t)) for t in np.linspace(-math.pi/2,math.pi/2,18)]
    c=unary_union([box(x0+2.7,y-14.1,x0+13.2,y+14.1),box(x0+13,y-12.7,x0+88.8,y+12.7),box(x0+54.3,y-22.4,x0+67.8,y+22.4),Polygon(ap)]+[Point(x0+88.7+14.6*math.cos(t),y+14.6*math.sin(t)).buffer(3.4) for t in [-math.pi/2+math.pi*(i+.5)/7 for i in(1,3,5)]])
    ch=unary_union([box(-194.9,152.3,-172,161.7),Point(-172,157).buffer(4.7)]); ha=box(-199.8,93.7,-166.2,106.9); return dict(cathedral=(c,46.012),chapel=(ch,74.05),hall=(ha,74.07))
ROOMS=_rooms()
def yields(name,x,y,inset=.35):
    """True where a lesser street lies inside the carriageway of a greater one (it is not paved twice)"""
    out=np.zeros(np.shape(x),bool)
    for k in PRIORITY[:PRIORITY.index(name)]:
        if k=='bridge': continue
        d,_=cKDTree(STREET[k]['p'][:,:2]).query(np.stack([np.ravel(x),np.ravel(y)],1)); out|=(d<STREET[k]['w']/2-inset).reshape(np.shape(x))
    return out
def _junctions():
    """make crossing streets agree in level: the lesser street is bent to the greater one's grade"""
    pr=['bridge','gate_s','market','high','castle_rd','quay_w','quay_e','up_w','up_e','mid_w','mid_e','north','gate_n','choir','n_w','n_e','n_mid','vennel','steps_m','steps_e','steps_w','road_s','suburb','suburb_e']; done=[]
    for k in pr:
        p=STREET[k]['p']; L=np.r_[0,np.cumsum(np.hypot(*np.diff(p[:,:2],axis=0).T))]; S_,D=[],[]
        for q in done:
            t=cKDTree(q[:,:2]); d,i=t.query(p[:,:2]); 
            for a in np.nonzero(d<1.6)[0]: S_.append(L[a]); D.append(q[i[a],2]-p[a,2])
        if S_:
            o=np.argsort(S_); S_=np.array(S_)[o]; D=np.array(D)[o]; far=55.; xs=np.r_[S_[0]-far,S_,S_[-1]+far]; p[:,2]+=np.interp(L,xs,np.r_[0,D,0])
            z=p[:,2].copy(); kk=np.hanning(9); kk/=kk.sum(); sm=np.convolve(np.pad(z,4,mode='edge'),kk,'valid'); near=np.min(np.abs(L[:,None]-S_[None]),1); w=ss(2.,7.,near); p[:,2]=z*(1-w)+sm*w
        done.append(p)
_junctions()
_sp=np.vstack([s['p'] for k,s in STREET.items() if k!='bridge']); _st=cKDTree(_sp[:,:2])
_sw=np.concatenate([np.full(len(s['p']),s['w']) for k,s in STREET.items() if k!='bridge'])

def finish(lots):
    """after the plots are drawn: lift the end of the north street to the Queen's Castle gate"""
    global _sp,_res
    p=STREET['north']['p']; d=np.linspace(0,1,20)*(47.95-p[-1,2]); a=len(p)-20
    for l in lots:
        if l['street']=='north' and l['t']+l['w']/2>a: l['z']+=float(np.interp(l['t']+l['w']/2,np.arange(20)+a,d))
    p[-20:,2]+=d; _sp=np.vstack([s['p'] for k,s in STREET.items() if k!='bridge']); _res=_sp[:,2]-base_height(_sp[:,0],_sp[:,1]); return lots
# ------------------------------------------------------------------ terrain
RIDGE=spline([(-250,140,73),(-165,135,75),(-95,122,65),(-40,104,55),(20,92,47),(120,84,46),(190,74,37),(262,60,23),(330,60,10)],4); _rd=cKDTree(RIDGE[:,:2])
def _fbm(x,y,seed=0,o=5,f=1/90.):
    r=np.random.default_rng(seed); out=0;a=1.
    for _ in range(o):
        for _ in range(4):
            th=r.uniform(0,2*np.pi); ph=r.uniform(0,6.3); g=f*r.uniform(.7,1.4)
            out=out+a*.35*np.sin(6.283*g*(x*np.cos(th)+y*np.sin(th))+ph+1.3*np.sin(6.283*g*.6*(y*np.cos(th)-x*np.sin(th))))
        a*=.5; f*=2.03
    return out
def _poly_sd(poly,x,y):
    from shapely import distance,points,contains_xy
    pts=points(np.ravel(x),np.ravel(y)); d=distance(poly.exterior,pts); i=contains_xy(poly,np.ravel(x),np.ravel(y)); return np.where(i,-d,d).reshape(np.shape(x))
def base_height(x,y):
    sd=river_sd(x,y); n=_fbm(x,y,3)
    city=sd>0; d=np.abs(sd)-RHALF
    # general rise away from river
    qx=ss(-372,-345,x)*(1-ss(338,368,x)); quay=(QZ-.1)*ss(.8,2.4,d)+(8.5-QZ+.1)*ss(18.2,24,d)-.45*(1-ss(0,2.4,d)); bank=8.9*ss(-.5,14,d)-.4
    h=np.where(city, bank*(1-qx)+quay*qx+12*ss(20,150,d)+10*ss(150,330,d), 6.9*ss(-.5,17,d)-.4+9*ss(20,90,d)+22*ss(80,260,d)+30*ss(250,700,d))
    # ridge (crag-and-tail)
    rd,i=_rd.query(np.stack([np.ravel(x),np.ravel(y)],1)); rd=rd.reshape(np.shape(x)); H=RIDGE[i,2].reshape(np.shape(x))
    fall=ss(14,205,rd); hr=H*(1-fall)
    h=np.maximum(h,hr)+ .0
    q=np.hypot(x-QCASTLE['c'][0],y-QCASTLE['c'][1]); h=np.maximum(h,48*(1-ss(30,125,q)))
    kn=np.hypot((x-18)*1.0,(y+468)*1.25); h=np.maximum(h,54*(1-ss(16,120,kn)))                    # belvedere knoll
    h=h+n*np.where(city&(d<19),0.,1.)*(.7+1.6*ss(60,260,np.where(city,0,d))+1.6*ss(360,560,y))
    # crag: vertical rock faces round the Upper Castle except on the town (east) side
    sdc=_poly_sd(Polygon(CASTLE_OUT).buffer(7),x,y)
    east=ss(-120,-70,x)
    foot=np.where(True,h,h)
    drop=ss(0,11,sdc)*(1-east*.75)
    low=np.minimum(h, 74-30*ss(0,14,sdc)-34*ss(10,120,sdc)+n*2.2)
    h=np.where(sdc<60, h*(1-drop)+low*drop, np.minimum(h,np.maximum(low,0)*0+h))
    # river bed
    bed=-4*(1-ss(-RHALF,0,d)); h=np.where(d<0,np.minimum(bed-.4,h),h)
    return h
FLATS=[]  # (polygon, z, blend)
def _flats(x,y,h):
    for poly,z,b in FLATS:
        x0,y0,x1,y1=poly.bounds; m=(x>x0-b)&(x<x1+b)&(y>y0-b)&(y<y1+b)
        if m.any():
            sd=_poly_sd(poly,x[m],y[m]); w=1-ss(0,b,sd); h[m]=h[m]*(1-w)+z*w
    return h
FLATS+=[(Polygon(QC_OUT).buffer(3),48,9),(Polygon(RF_OUT).buffer(3),11,8),(box(60,56,180,116),45.8,12),(SQUARE,45.8,6),
        (Polygon(CASTLE_OUT).buffer(4),67,5),(Polygon(INNER),74,3)]
_res=_sp[:,2]-base_height(_sp[:,0],_sp[:,1])
def height(x,y,street=True):
    """terrain surface; near streets it is pulled to the street grade"""
    x=np.asarray(x,float); y=np.asarray(y,float); sh=x.shape; x=np.atleast_1d(x).ravel(); y=np.atleast_1d(y).ravel()
    h=base_height(x,y); d,i=_st.query(np.stack([x,y],1),k=12)
    w=1/(d+1.0)**3; r=(w*_res[i]).sum(1)/w.sum(1); near=d[:,0]
    sd=river_sd(x,y); keep=np.where(sd>0,ss(RHALF+12,RHALF+20,np.abs(sd)),ss(RHALF-1,RHALF+9,np.abs(sd)))
    zs=(w*_sp[i,2]).sum(1)/w.sum(1); hw=_sw[i[:,0]]*.5
    h2=h+r*(1-ss(16,62,near))*keep
    a=1-ss(hw+1.0,hw+9.0,near); h2=h2*(1-a*keep)+zs*a*keep
    h2=_flats(x,y,h2)
    a=(1-ss(hw+.2,hw+3.5,near))*keep; h2=h2*(1-a)+zs*a
    if street:
        h2=h2-.22*(1-ss(hw-.2,hw+1.2,near))
        for q in (SQUARE.buffer(2.6),FISH.buffer(2.6)):
            x0,y0,x1,y1=q.bounds; m=(x>x0)&(x<x1)&(y>y0)&(y<y1)
            if m.any(): h2[m]-=.28*(1-ss(-1.2,0,_poly_sd(q,x[m],y[m])))
    return h2.reshape(sh)
def street_near(x,y): d,i=_st.query(np.stack([np.ravel(x),np.ravel(y)],1)); return d-_sw[i]*.5

# ------------------------------------------------------------------ town wall
def _offset(line,d):
    t=np.gradient(line,axis=0); n=np.stack([-t[:,1],t[:,0]],1); n/=np.linalg.norm(n,axis=1)[:,None]; return line+n*d
_rv=RIVER[(RIVER[:,0]>-372)&(RIVER[:,0]<436)][:,:2]; _bw=_offset(_rv,RHALF+17)
WALL_S=_bw[(_bw[:,0]<0)&(_bw[:,1]<112)|(_bw[:,0]>=0)&(_bw[:,1]<140)]
WALL_N=np.array([(-392,96),(-388,170),(-340,250),(-240,306),(-110,330),(28,338),(170,332),(300,334),(392,286),(424,212),(428,150)],float)
def _wallring():
    s=LineString(WALL_S).simplify(1.2); n=WALL_N; return Polygon(list(s.coords)+list(n[::-1])).buffer(0)
CITY=_wallring()
SGATE=(39,-222); NGATE=(28,338)

VIEW=Polygon([(-20,-480),(70,-480),(110,-372),(60,-335),(-60,-345)])      # belvedere on the south road, kept free of buildings
# ------------------------------------------------------------------ house lots
def make_lots(seed=7):
    r=np.random.default_rng(seed); lots=[]; from shapely.strtree import STRtree
    keep=[l for l in LAND]; road={k:LineString(s['p'][:,:2]).buffer(s['w']/2+.05) for k,s in STREET.items()}
    allroad=unary_union(list(road.values())); inner=CITY.buffer(-7.5); blocked=unary_union(keep); used=[]; 
    order=['market','high','vennel','quay_w','quay_e','up_w','choir','up_e','mid_w','mid_e','north','gate_n','n_w','n_e','steps_m','steps_e','steps_w','n_mid','suburb','suburb_e','road_s']
    proad=prepared.prep(allroad); pblk=prepared.prep(blocked); pin=prepared.prep(inner)
    from collections import defaultdict
    grid=defaultdict(list)
    def cells(b): 
        for i in range(int(b[0]//12),int(b[2]//12)+1):
            for j in range(int(b[1]//12),int(b[3]//12)+1): yield i,j
    def clash(P,tol):
        for c in cells(P.bounds):
            for q in grid[c]:
                if q.intersects(P) and q.intersection(P).area>tol*min(P.area,q.area): return True
        return False
    def fr(pts): q=spline([(a,b,0.) for a,b in pts],1.) if len(pts)>2 else np.stack([np.linspace(pts[0][i],pts[1][i],int(math.dist(*pts))+1) for i in(0,1)]+[np.zeros(int(math.dist(*pts))+1)],1); q[:,2]=height(q[:,0],q[:,1],False); return dict(w=.3,stairs=0,p=q)
    FRONT={'sqA':(fr([(2,49),(61,43)]),-1),'sqB':(fr([(1,51),(-5,90)]),1),'sqC':(fr([(-5,98),(7,130)]),1),'sqD':(fr([(9,131),(63,129)]),1),'fmA':(fr([(4,-161),(44,-147)]),1),'fmB':(fr([(77,-198),(81,-158)]),-1),'fmC':(fr([(5,-196),(3,-162)]),1),'fmD':(fr([(48,-146),(80,-157)]),1)}
    for k in list(FRONT)+order:
        s,only=(STREET[k],0) if k in STREET else FRONT[k]; p=s['p']; L=len(p)-1; out=k.startswith('suburb') or k=='road_s'
        rich={'market':1.,'high':1.,'choir':.8,'north':.6,'up_e':.5,'up_w':.45,'gate_n':.5}.get(k,1. if only else .25 if not out else 0)
        for side in ((1,-1) if not only else (only,)):
            t=r.uniform(1,4) if not only else .3
            while t<L-3:
                w=r.choice([4.8,5.4,6,6.6,7.4,8.4],p=[.12,.2,.24,.2,.14,.1]); w=w*(1.08 if rich>.7 else 1)
                if out and r.random()<.45: t+=r.uniform(5,22); continue
                if t+w>L-1: break
                a,b=p[int(t)],p[min(L,int(t+w))]; tv=(b-a)[:2]; tl=np.hypot(*tv)
                if tl<1: t+=w; continue
                tv/=tl; nv=np.array([-tv[1],tv[0]])*side; m=(a+b)/2
                ok=False
                for dep in (r.uniform(10,14.5),9.0,7.0):
                    off=s['w']/2+r.uniform(-.05,.35)
                    F=m[:2]+nv*off; C=F+nv*dep/2; hw=w/2*1.0
                    P=Polygon([F-tv*hw,F+tv*hw,F+tv*hw+nv*dep,F-tv*hw+nv*dep])
                    if not out and not pin.contains(P): continue
                    if out and river_sd(np.array([C[0]]),np.array([C[1]]))[0]>-(RHALF+14): continue
                    if pblk.intersects(P): continue
                    if allroad.intersection(P).area>.35: continue
                    if clash(P,.10): continue
                    if out and VIEW.intersects(P): continue
                    ok=True; break
                if not ok: t+=1.5; continue
                zf=max(a[2],b[2]); hgrid=height(np.array([q[0] for q in P.exterior.coords[:4]]),np.array([q[1] for q in P.exterior.coords[:4]]))
                rot=np.arctan2(-nv[1],-nv[0])+np.pi/2     # local -Y faces the street
                lots.append(dict(street=k,x=F[0],y=F[1],z=(a[2]+b[2])/2*.4+zf*.6,rot=rot,w=w,d=dep,rich=rich,out=out,low=float(hgrid.min()),slope=abs(a[2]-b[2])/w,t=t,side=side))
                for c in cells(P.bounds): grid[c].append(P)
                used.append(P); t+=w+ (0 if r.random()<.93 else r.uniform(1.2,2.2))
    # back-court buildings filling the block interiors
    n=0
    for _ in range(15000):
        x,y=r.uniform(-385,425),r.uniform(-235,335); w,d=r.uniform(4.5,8),r.uniform(6,10)
        if not pin.contains(Point(x,y)): continue
        ds,i=_st.query((x,y)); 
        if ds>58: continue
        tv=_sp[min(i+1,len(_sp)-1),:2]-_sp[i-1,:2]; a=np.arctan2(tv[1],tv[0])+r.choice([0,np.pi/2,np.pi])+r.normal(0,.06)
        P=rect(x,y,w,d,np.degrees(a))
        if not pin.contains(P) or pblk.intersects(P) or proad.intersects(P.buffer(1)) or clash(P,.04): continue
        cs=np.array(P.exterior.coords[:4]); hh=height(cs[:,0],cs[:,1])
        if hh.max()-hh.min()>6.5: continue
        nv=np.array([-np.sin(a),np.cos(a)]); F=np.array([x,y])-nv*d/2
        lots.append(dict(street='back',x=F[0],y=F[1],z=float(hh.mean()+.3*(hh.max()-hh.mean())),rot=a,w=w,d=d,rich=.1,out=False,low=float(hh.min()),slope=0,t=0,side=0))
        for c in cells(P.bounds): grid[c].append(P)
        used.append(P); n+=1
    return lots,used
if __name__=='__main__':
    import sys; from PIL import Image,ImageDraw; import time
    t0=time.time(); x,y=np.meshgrid(np.arange(-520,520,2.),np.arange(-520,520,2.)); h=height(x,y); print('terrain',time.time()-t0)
    gx,gy=np.gradient(h,2.0); sl=np.hypot(gx,gy); sh=np.clip(.55-(gy*.5+gx*-.5)*.6,0,1); c=np.stack([sh*(.45+h/130),sh*(.6+h/260),sh*.45],-1); c[h<0]=(.15,.3,.45)
    im=Image.fromarray((np.clip(c[::-1],0,1)*255).astype('uint8')).resize((1560,1560)); D=ImageDraw.Draw(im); T=lambda q:[((a+520)*1.5,(520-b)*1.5) for a,b in q]
    lots,used=make_lots(); print('lots',len(lots),time.time()-t0)
    for P in used: D.polygon(T(P.exterior.coords),fill=(170,90,60),outline=(60,30,20))
    for k,s in STREET.items(): D.line(T(s['p'][:,:2]),fill=(235,220,170) if not s['stairs'] else (255,160,60),width=int(s['w']*1.2))
    D.line(T(CITY.exterior.coords),fill=(255,255,255),width=4)
    for q in LAND: D.polygon(T(q.exterior.coords),outline=(255,240,0))
    im.save(sys.argv[1]); 
    for q in [(-165,140),(-285,140),(-165,40),(-165,225),(120,86),(272,232),(60,-420),(0,-240)]: print(q,round(float(height(*map(np.array,q))),1))
    g=[(k,round(max(abs(np.diff(s['p'][::5,2])))/5,2)) for k,s in STREET.items()]; print('max grade',g)
