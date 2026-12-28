"""Python side of native/fx.cpp: key frames in, finished 16-bit frames out."""
import os,json,math,ctypes as C; import numpy as np,cv2
R_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); so=R_+'/src/native/fx.so'
if not os.path.exists(so): os.system(f'g++ -O3 -march=native -ffast-math -fopenmp -shared -fPIC {R_}/src/native/fx.cpp -o {so}')
lib=C.CDLL(so); FAR=6e4; f4=np.float32
class Cam(C.Structure): _fields_=[('R',C.c_double*9),('p',C.c_double*3),('f',C.c_double),('sy',C.c_double)]
def cam(M,lens,sy): M=np.asarray(M,float); return Cam((C.c_double*9)(*M[:3,:3].ravel()),(C.c_double*3)(*M[:3,3]),lens/36.,sy)
P=lambda a:a.ctypes.data_as(C.c_void_p); FL=C.c_float
def read(p):
    """colour and depth of one key (half-float multilayer EXR)"""
    import grade; c,d=grade.read(p); d=np.minimum(np.nan_to_num(d,nan=FAR,posinf=FAR),FAR); return np.ascontiguousarray(c,f4),np.ascontiguousarray(d,f4)
def hazed(c,d,M,lens,sy,hz):
    """height haze exactly as in grade.py"""
    H,W=d.shape; f=lens/36.; M=np.asarray(M,float); u=((np.arange(W)+.5)/W-.5).astype(f4); v=((.5-(np.arange(H)+.5)/H)*H/W+sy).astype(f4); U,V=np.meshgrid(u,v); Dx,Dy=U/f,V/f; L=np.sqrt(Dx*Dx+Dy*Dy+1); Rz=(Dx*M[2,0]+Dy*M[2,1]-M[2,2])/L; s=np.array((-.80,-.42,.40)); s/=np.linalg.norm(s); q=s@M[:3,:3]; mu=(Dx*q[0]+Dy*q[1]-q[2])/L; sky=d>=FAR*.99; dist=np.minimum(d*L,2.5e4); z0=M[2,3]; dz=Rz*dist; sm=np.abs(dz)<1e-2; k=np.where(sm,1.,(1-np.exp(-np.clip(dz/95.,-20,50)))/np.where(sm,1.,dz/95.)); tau=.00042*hz*dist*math.exp(-max(z0,0)/95.)*k+3.2e-5*hz*dist; tau=np.where(sky,np.clip(1.15*np.exp(-np.clip(Rz,0,1)/.045),0,3)*max(hz,.6),tau).astype(f4); T=np.exp(-tau)[...,None]; ph=np.clip(mu,0,1)[...,None].astype(f4); air=np.array([.546,.63,.756],f4)*(.80+.2*ph)+np.array([1.,.74,.47],f4)*(1.5*ph**8+.55*ph**2); return np.ascontiguousarray(c*T+air*(1-T),f4)
def tidy(c,d):
    """interior depth: drop speckle from the see-through light shafts, and give thin bright flames the depth of their candle"""
    H,W=d.shape; n=np.zeros((H,W),np.uint8); q=np.pad(d,2,mode='edge'); r=max(1,round(W/1600)); inv=1/np.maximum(d,1e-3)
    for dy in range(-2,3):
        for dx in range(-2,3):
            if dx or dy: n+=np.abs(q[2+dy:2+dy+H,2+dx:2+dx+W]*inv-1)<.03
    m5=cv2.medianBlur(d,5); d=np.where((n<6)&(d<m5*.985),m5,d); m5=cv2.medianBlur(d,5); d=np.where((n<4)&(d<m5*.985),m5,d); L=np.minimum(c.max(-1),60.).astype(f4); base=cv2.blur(np.minimum(L,1.),(25*r,25*r)); hot=cv2.dilate(((L>1.6)&(L>5*base)).astype(np.uint8),np.ones((2*r+1,2*r+1),np.uint8))>0; near=cv2.erode(d,np.ones((8*r+1,4*r+1),np.uint8)); return np.ascontiguousarray(np.where(hot&(near<d*.95),near,d),f4)
class Key:
    def __init__(s,p,J=None,colours=None,depth=None):
        s.J=J or json.load(open(p+'.json')); s.c,s.d=(colours,depth) if colours is not None else read(p); s.H,s.W=s.d.shape; hz=s.J.get('haze',1.)
        if hz==0: s.d=tidy(s.c,s.d)
        s.c=np.minimum(hazed(s.c,s.d,s.J['M'],s.J['lens'],s.J['sy'],hz),40.); s.k=cam(s.J['M'],s.J['lens'],s.J['sy']); s.e=np.empty_like(s.d); lib.edges(P(s.d),s.W,s.H,P(s.e))
def depth_between(A,B,n):
    Z=np.full((A.H,A.W),1e30,f4)
    for K in (A,B): lib.splat(P(K.d),C.byref(K.k),C.byref(n),A.W,A.H,P(Z))
    lib.crack(P(Z),A.W,A.H,FL(FAR)); return Z
def fill(o,cf,Z):
    bad=cv2.blur(cv2.dilate((cf<.12).astype(f4),np.ones((3,3),np.uint8)),(3,3))
    if bad.max()<=0: return o
    H,W=Z.shape; h,w=H//2,W//2; far=min(float(np.percentile(Z[::16,::16],85)),3000.); q=cv2.resize(cv2.erode((cf>.4).astype(f4),np.ones((3,3),np.uint8))*(np.minimum(Z/far,1.)**2+.004),(w,h),interpolation=cv2.INTER_AREA).astype(f4); c=cv2.resize(o,(w,h),interpolation=cv2.INTER_AREA); c=c*q[...,None]; g=c/np.maximum(q,1e-9)[...,None]; done=np.zeros((h,w),bool); s=W/3200.
    for r in (1.2,2.5,5.,11.,24.): r*=s; k=int(r*3)|1; b=cv2.GaussianBlur(q,(k,k),r); x=cv2.GaussianBlur(c,(k,k),r)/np.maximum(b,1e-9)[...,None]; m=(b>1e-3)&~done; g[m]=x[m]; done|=m
    if (~done&(cv2.resize(bad,(w,h))>.02)).any():                            # wide gaps that neither key looked into: pull the background in from further off
        qs,cs=(cv2.resize(a,(w//8,h//8),interpolation=cv2.INTER_AREA) for a in (q,c))
        for r in (6.,14.,34.,80.): r*=s; k=int(r*3)|1; b=cv2.GaussianBlur(qs,(k,k),r,borderType=cv2.BORDER_REPLICATE); x=cv2.resize(cv2.GaussianBlur(cs,(k,k),r,borderType=cv2.BORDER_REPLICATE)/np.maximum(b,1e-12)[...,None],(w,h),interpolation=cv2.INTER_LINEAR); m=(cv2.resize(b,(w,h),interpolation=cv2.INTER_LINEAR)>1e-4)&~done; g[m]=x[m]; done|=m
    b=bad[...,None]; return o*(1-b)+cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)*b
def between(A,B,t,n):
    """the view n, a share t of the way from key A to key B -> colour, depth"""
    Z=depth_between(A,B,n); o=np.zeros((A.H,A.W,3),f4); ws=np.zeros((A.H,A.W),f4); cf=np.zeros((A.H,A.W),f4)
    for K,w in ((A,1-t),(B,t)): lib.fetch(P(K.c),P(K.d),P(K.e),C.byref(K.k),C.byref(n),P(Z),FL(w),A.W,A.H,P(o),P(ws),P(cf))
    return fill(o/ws[...,None],cf,Z).astype(f4),Z
def mblur(c,Z,n,a,b): c=np.ascontiguousarray(c,f4); o=np.empty_like(c); lib.mblur(P(c),P(Z),C.byref(n),C.byref(a),C.byref(b),Z.shape[1],Z.shape[0],P(o)); return o
_l=None
def lut():
    """AgX with the look of the stills, sampled once from Blender itself"""
    global _l
    if _l is None:
        p=R_+'/build/agx65.npy'
        if not os.path.exists(p):
            import bpy; from PIL import Image; n=65; v=2.**np.linspace(-12,6.5,n)-1/4096.; g=np.stack(np.meshgrid(v,v,v,indexing='ij'),-1)[...,::-1].reshape(n,n*n,3); s=bpy.data.scenes.new('lut'); s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; im=bpy.data.images.new('lut',n*n,n,float_buffer=True,alpha=False); im.colorspace_settings.name='Linear Rec.709'; a=np.ones((n,n*n,4),f4); a[...,:3]=g; im.pixels.foreach_set(a.ravel()); im.update(); I=s.render.image_settings; I.file_format='PNG'; I.color_depth='16'; im.save_render('/tmp/lut.png',scene=s); np.save(p,(cv2.imread('/tmp/lut.png',cv2.IMREAD_UNCHANGED)[...,:3][::-1,:,::-1]/65535.).astype(f4).reshape(n,n,n,3))
        _l=np.ascontiguousarray(np.load(p),f4)
    return _l
_n=None
def finish(x,ev,i,grain=.0055,bloom=1.):
    """exposure, bloom, view transform, vignette, split toning, grain -> uint16 RGB"""
    global _n; H,W=x.shape[:2]; x=np.clip(x*2.**ev,0,60).astype(f4); m=x.max(-1,keepdims=True); hi=cv2.resize(x*np.clip((m-1.1)/np.maximum(m,1e-4),0,1),(W//4,H//4),interpolation=cv2.INTER_AREA); b=sum(w*bloom*cv2.GaussianBlur(hi,(0,0),r*W/7680.) for w,r in ((.10,6),(.06,24),(.035,80))); x=np.ascontiguousarray(x+cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR),f4)
    if _n is None or _n[1]!=W: g=np.random.default_rng(1).normal(0,1,(1024,1024)).astype(f4); g=cv2.GaussianBlur(g,(0,0),.55*max(1,W/1920.)); _n=(np.ascontiguousarray(g/g.std(),f4),W)
    o=np.empty((H,W,3),np.uint16); r=np.random.default_rng(i); L=lut(); lib.finish(P(x),W,H,P(L),65,FL(-12),FL(6.5),P(_n[0]),1024,int(r.integers(1024)),int(r.integers(1024)),FL(grain),P(o)); return o
