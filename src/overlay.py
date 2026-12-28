"""What moves in the film, laid over the re-projected city: people with their shadows, chimney smoke, birds."""
import os,json,math; import numpy as np,cv2
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SUN=np.array((-.80,-.42,.40)); SUN=SUN/np.linalg.norm(SUN); SMOKE=np.array([q[:3] for q in json.load(open(ROOT+'/assets/walk/city.json'))['smoke']]); WIND=np.array((.92,.38,0.))
FLOCKS=(((64,86,92),9,34,7),((-185,135,118),10,46,9),((20,-235,34),8,52,5),((-60,20,78),7,60,8)); INSIDE='EFIQRTge'
def proj(p,M,l,sy,W,H):
    q=(np.asarray(p,float)-M[:3,3])@M[:3,:3]; z=-q[...,2]; zz=np.maximum(z,1e-3); f=l/36.; return (q[...,0]/zz*f+.5)*W-.5,(.5-(q[...,1]/zz*f-sy)*W/H)*H-.5,z
def world(M,l,sy,W,H,Z,y0,y1,x0,x1):
    f=l/36.; u=(np.arange(x0,x1)+.5)/W-.5; v=(.5-(np.arange(y0,y1)+.5)/H)*H/W+sy; U,V=np.meshgrid(u,v); D=np.stack([U/f,V/f,-np.ones_like(U)],-1); return (D*Z[y0:y1,x0:x1,None])@M[:3,:3].T+M[:3,3]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def shade(x,Z,W_,M,l,sy):
    """contact shade and sun shadow of every walker, computed on the visible surfaces around them"""
    H,W=Z.shape
    for px,py,pz,h,sun in W_:
        p=np.array((px,py,pz)); c=[p+np.array(d) for d in((.7,.7,0),(-.7,.7,0),(.7,-.7,0),(-.7,-.7,0),(0,0,.3))]+([p-np.array((SUN[0],SUN[1],0))/np.hypot(*SUN[:2])*3.9+np.array(d) for d in((.4,.4,0),(-.4,-.4,0),(.4,-.4,0),(-.4,.4,0),(0,0,1.))] if sun>.02 else []); X,Y,z=proj(c,M,l,sy,W,H)
        if z.min()<.6: continue
        x0,x1,y0,y1=max(0,int(X.min())-2),min(W,int(X.max())+3),max(0,int(Y.min())-2),min(H,int(Y.max())+3)
        if x1-x0<2 or y1-y0<2: continue
        P=world(M,l,sy,W,H,Z,y0,y1,x0,x1); d=P-p; r=np.hypot(d[...,0],d[...,1]); g=np.exp(-(d[...,2]/.22)**2); m=1-(.55*np.exp(-(r/.27)**2)+.20*np.exp(-(r/.62)**2))*g; k=np.repeat(m[...,None],3,-1)
        if sun>.02:
            s2=SUN[0]**2+SUN[1]**2; t=-(d[...,0]*SUN[0]+d[...,1]*SUN[1])/s2; e=np.hypot(d[...,0]+t*SUN[0],d[...,1]+t*SUN[1]); zc=d[...,2]+t*SUN[2]; wd=np.where(zc>1.42,.13,np.where(zc>1.30,.10+.12*(1.42-zc)/.12,.24)); sh=ss(1.25,.75,e/np.maximum(wd,.02))*ss(1.72,1.62,zc)*ss(-.12,.02,zc)*(t>-.05)*np.exp(-np.maximum(t,0)*.05)*sun; k=k*(1-sh[...,None]*(1-np.array((.30,.36,.48))))
        x[y0:y1,x0:x1]*=k
    return x
def people(x,Z,d,i,M,l,sy):
    import OpenEXR
    p=f'{d}/{i:04d}.exr'
    if not os.path.exists(p): return x
    log=json.load(open(d+'/walkers.json')); x=shade(x,Z,log[min(i,len(log)-1)],M,l,sy); a=next(iter(OpenEXR.File(p).channels().values())).pixels.astype(np.float32); H,W=Z.shape
    if a.shape[:2]!=(H,W): a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)
    al=np.clip(a[...,3:],0,1); return x*(1-al)+np.maximum(a[...,:3],0)
def smoke(x,Z,t,M,l,sy):
    H,W=Z.shape; X,Y,z=proj(SMOKE+np.array((0,0,8)),M,l,sy,W,H); J=[j for j in range(len(SMOKE)) if 12<z[j]<1100 and -.15*W<X[j]<1.15*W and -.3*H<Y[j]<1.3*H]; K=16; Q=[]
    for j in J:
        r=np.random.default_rng(j); tau=r.uniform(10,14); jit=r.normal(0,1,(K,4)); a=(t/tau+np.arange(K)/K+r.random())%1; rise=r.uniform(9,15); p=SMOKE[j]+np.stack([(WIND[0]*(a*7+a*a*9)+jit[:,0]*a*1.2),(WIND[1]*(a*7+a*a*9)+jit[:,1]*a*1.2),.4+rise*a**.82+jit[:,2]*a*.8],1); Q+=[(*p[k],.30+2.5*a[k]**.9*(1+.18*jit[k,3]),.44*(1-a[k])**1.25*float(ss(0,.07,a[k])),k*97+j) for k in range(K)]
    if not Q: return x
    Q=np.array(Q); X,Y,z=proj(Q[:,:3],M,l,sy,W,H); f=l/36.*W
    for q in np.argsort(-z):
        if z[q]<4: continue
        R=Q[q,3]*f/z[q]*1.35; R=max(R,.8); a=Q[q,4]*(1. if R>1.5 else R/1.5)
        if a<.006 or X[q]<-R or X[q]>W+R or Y[q]<-R or Y[q]>H+R: continue
        x0,x1,y0,y1=max(0,int(X[q]-R)),min(W,int(X[q]+R)+2),max(0,int(Y[q]-R)),min(H,int(Y[q]+R)+2); yy,xx=np.mgrid[y0:y1,x0:x1]; e=((xx-X[q])**2+(yy-Y[q])**2)/(R*R); s=Q[q,5]; n=.5+.5*np.sin((xx-X[q])/R*2.6+s)*np.sin((yy-Y[q])/R*3.1+s*1.7); A=a*np.exp(-e*3.2)*(e<1.6)*(.62+.6*n)*ss(-1.2,1.2,Z[y0:y1,x0:x1]-z[q]); hz=math.exp(-z[q]/1500.); c=np.array((.60,.62,.66))*hz+np.array((.70,.74,.80))*(1-hz); A=A[...,None]; x[y0:y1,x0:x1]=x[y0:y1,x0:x1]*(1-A)+c*A
    return x
def birds(x,Z,t,M,l,sy):
    H,W=Z.shape; f=l/36.*W; r=np.random.default_rng(4); q4=4 if W<2000 else 2; cv=np.zeros((H*q4,W*q4),np.uint8)
    for C,n,R,hv in FLOCKS:
        for b in range(n):
            q=r.random(6); w=(.17+.05*q[0]); th=w*t+q[1]*1.7+(b%3)*.5; rad=R*(.6+.6*q[2]); p=np.array(C)+np.array((rad*math.cos(th),rad*.8*math.sin(th),hv*(q[3]-.5)+2.5*math.sin(t*.5+q[4]*6))); v=np.array((-math.sin(th),.8*math.cos(th),0)); v/=np.linalg.norm(v); s=np.array((-v[1],v[0],0)); fl=math.sin(2*math.pi*(2.9+q[5])*t+q[4]*6) if (t*.23+q[5]*3)%1<.72 else .25; tip=[p+s*e*.46+np.array((0,0,.30*fl)) for e in(-1,1)]; mid=[p+s*e*.20+np.array((0,0,.17*fl+.03)) for e in(-1,1)]
            X,Y,z=proj([tip[0],mid[0],p,mid[1],tip[1],p-v*.22,p+v*.16],M,l,sy,W,H)
            if z.min()<8 or not(2<X[2]<W-2 and 2<Y[2]<H-2) or Z[int(Y[2]),int(X[2])]<z[2]: continue
            k=int(np.clip(255*(.95-z[2]/900),90,235)); pts=((np.stack([X,Y],1)+.5)*q4*16).round().astype(np.int32); wd=q4*f/z[2]; cv2.polylines(cv,[pts[1:4].reshape(-1,1,2)],False,k,max(1,int(round(.11*wd))),cv2.LINE_AA,4); cv2.polylines(cv,[pts[:5].reshape(-1,1,2)],False,k,max(1,int(round(.055*wd))),cv2.LINE_AA,4); cv2.line(cv,tuple(int(v_) for v_ in pts[5]),tuple(int(v_) for v_ in pts[6]),k,max(1,int(round(.085*wd))),cv2.LINE_AA,4)
    A=(cv2.resize(cv,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255.)[...,None]; return x*(1-A)+np.array((.045,.047,.055))*A
def labyrinth(x,Z,M,l,sy):
    """the pavement maze of the nave, for key frames made before its texture was centred"""
    H,W=Z.shape; C=np.array((92.,86.,46.02)); a=np.linspace(0,2*math.pi,48); X,Y,z=proj(C+np.stack([5.4*np.cos(a),5.4*np.sin(a),0*a],1),M,l,sy,W,H); ok=z>.4
    if ok.sum()<3: return x
    y0,y1=max(0,int(Y[ok].min())-3),H if (~ok).any() else min(H,int(Y[ok].max())+4); x0,x1=(0,W) if (~ok).any() else (max(0,int(X[ok].min())-3),min(W,int(X[ok].max())+4))
    if y1-y0<3 or x1-x0<3: return x
    acc=0
    for ox,oy in((-.25,-.375),(.25,-.125),(-.25,.125),(.25,.375)):
        f=l/36.; u=(np.arange(x0,x1)+.5+ox)/W-.5; v=(.5-(np.arange(y0,y1)+.5+oy)/H)*H/W+sy; U,V_=np.meshgrid(u,v); D=np.stack([U/f,V_/f,-np.ones_like(U)],-1)@M[:3,:3].T; t=(C[2]-M[2,3])/np.minimum(D[...,2],-1e-4); p=D*t[...,None]+M[:3,3]-C; X_,Y_=p[...,0],p[...,1]; R=np.hypot(X_,Y_); g=(R-1)/.385; k=np.floor(g); od=k%2; wl=((g-k)<.20)&(R>1)&(R<5.24)&~(((np.abs(X_)<.34)&(od==1))|((np.abs(Y_)<.34)&(od==0))); pet=(R<.62+.22*np.cos(6*np.arctan2(Y_,X_)))&(R>.16); acc=acc+(wl|pet)*.25
    P=world(M,l,sy,W,H,Z,y0,y1,x0,x1); on=(np.abs(P[...,2]-C[2])<.05)&(np.hypot(P[...,0]-C[0],P[...,1]-C[1])<5.35); x[y0:y1,x0:x1]*=1-(acc*on)[...,None]*np.array((.76,.75,.72)); return x
def apply(x,Z,shot,i,fps,M,l,sy,walk,maze=True):
    x=x.astype(np.float32); x=labyrinth(x,Z,M,l,sy) if maze and shot[0]=='E' else x; t=i/fps+40+7*(ord(shot[0])-65); x=people(x,Z,f'{walk}/{shot}',i,M,l,sy)
    if shot[0] not in INSIDE: x=birds(smoke(x,Z,t,M,l,sy),Z,t,M,l,sy)
    return x.astype(np.float32)
