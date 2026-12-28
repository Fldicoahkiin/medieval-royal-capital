"""Finished shots of the long cut: in-between frames, moving layers, and the shots that show how the city is made.
cut4.py keydir walkdir outdir shots [fps]        writes one near-lossless clip per shot"""
import sys,os,json,math,subprocess,glob,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,cv2,fx,film,ctypes as C
f4=np.float32; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); V3=lambda *a:np.array(a,f4); DARK=V3(.0050,.0066,.0092)
def world(Z,M,lens,sy):
    H,W=Z.shape; M=np.asarray(M,float); f=lens/36.; u=((np.arange(W)+.5)/W-.5).astype(f4)/f; v=((.5-(np.arange(H)+.5)/H)*H/W+sy).astype(f4)[:,None]/f; m=M.astype(f4); return [Z*(m[i,0]*u+m[i,1]*v-m[i,2])+m[i,3] for i in range(3)]
class Keys:
    """the key frames of one pass, loaded as they are needed"""
    def __init__(s,d,tag,K,raw=False): s.d,s.tag,s.K,s.raw,s.c=d,tag,K,raw,{}
    def get(s,k):
        if k not in s.c:
            p=f'{s.d}/{s.tag}{k:03d}'
            if s.raw: J=json.load(open(p+'.json')); c,d=fx.read(p); q=object.__new__(fx.Key); q.J,q.c,q.d,q.H,q.W=J,c,d,*d.shape; q.k=fx.cam(J['M'],J['lens'],J['sy']); q.e=np.empty_like(d); fx.lib.edges(fx.P(d),q.W,q.H,fx.P(q.e)); s.c[k]=q
            else: s.c[k]=fx.Key(p)
            for e in [e for e in s.c if e<k-1]: del s.c[e]
        return s.c[k]
    def at(s,u,n): g=u*(s.K-1); k=min(int(g),s.K-2); return fx.between(s.get(k),s.get(k+1),g-k,n)
def curve(P,Q): return 1/(1+math.exp(-(P-Q)))
# ---------------------------------------------------------------- the city building itself
_g=None
def ground(X,Y):
    global _g
    if _g is None: import plan; q=np.arange(-760,761,2.); gx,gy=np.meshgrid(q,q); _g=np.ascontiguousarray(np.asarray(plan.height(gx.ravel(),gy.ravel(),street=False)).reshape(gx.shape),f4)
    return cv2.remap(_g,((X+760)/2).astype(f4),((Y+760)/2).astype(f4),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
#   layer, start, origin (None: the camera, so the front is always built before what it hides), first metre, metres a second outwards, metres a second upwards, all done by
LAY=[('S',2.2,(39,-222),0.,250.,13.,7.6),('L',4.6,(-190,130),0.,230.,27.,13.),('H',8.3,None,215.,165.,15.,15.2),('N',12.9,None,150.,520.,13.,99.)]; TB=15.3
def build(t,get,M,lens,sy):
    """t seconds into the shot; get(tag) -> colour, depth of a pass at this camera"""
    k=fx.cam(M,lens,sy); P,FL=fx.P,fx.FL; ground(np.zeros((2,2),f4),np.zeros((2,2),f4)); done=[l for l in LAY if t>l[6]]
    if t>TB+4.2: return get('B')[0].copy()
    if done: c,Z=get(done[-1][0]); H,W=Z.shape; o=np.zeros_like(c); Z=Z.copy(); st=np.zeros(1); lib_rise(c,Z,None,None,k,W,H,99.,(0,-99.,0,0,1e6,1.),o,np.full_like(Z,6.1e4))
    else: c,Z0=get('T'); H,W=Z0.shape; Z=Z0.copy(); o=np.zeros_like(c); fx.lib.survey(P(c),P(Z0),C.byref(k),W,H,FL(t),P(o))
    for l in LAY:
        if l in done or t<l[1]-.05: continue
        c,Zl=get(l[0]); wc,wz=get('W'); ce=l[2] or (M[0][3],M[1][3]); lib_rise(c,Zl,wc,wz,k,W,H,t,(l[1],ce[0],ce[1],l[3],l[4],l[5]),o,Z)
    if t>TB-.05: c,Zb=get('B'); fx.lib.bloomin(P(c),P(Zb),C.byref(k),W,H,FL(t-TB),P(o))
    return o
def lib_rise(c,Zl,wc,wz,k,W,H,t,q,o,Z):
    P,FL=fx.P,fx.FL; wc=c if wc is None else wc; wz=np.zeros_like(Zl) if wz is None else wz; t0,cx,cy,r0,sp,v=q; fx.lib.rise(P(c),P(Zl),P(wc),P(wz),C.byref(k),W,H,P(_g),_g.shape[0],FL(760.),FL(2.),FL(t),FL(t0),FL(cx),FL(cy),FL(r0),FL(sp),FL(v),P(o),P(Z))
# ---------------------------------------------------------------- the cut through the cathedral
def section(c,m,d,clip,M,lens,sy):
    H,W=d.shape; X,Y,z=world(d,M,lens,sy); Xc,Yc,Zc=world(np.full((H,W),clip,f4),M,lens,sy); yc=abs(M[1][3]+clip-86.) if False else abs(float(np.median(Yc))-86.)
    nave=(Xc>63.)&(Xc<164.); tr=(Xc>115.2)&(Xc<130.); tw=Xc<76.
    top=np.where(tr,np.where(yc<7.5,92.5,92.5-1.0*np.abs(Xc-122.6)*1.55),np.where(tw,140.,np.where(yc<7.6,92.5-max(0.,yc)*1.55,np.where(yc<14.2,61.5-(yc-7.6)*.55,0.))));
    if yc<24: inside=nave&(Zc<top)&(Zc>45.8)&((yc<14.4)|tr|(tw&(yc<16.5)))
    else: inside=np.zeros_like(nave)
    rm=((np.abs(Y-86)<13.6)|((X>115.5)&(X<130.5)&(np.abs(Y-86)<23.4)))&(X>64.2)&(X<166)&(z>45.9)&(z<77.6)&((z<59.5)|(np.abs(Y-86)<7.4)|((X>115.5)&(X<130.5))); room=inside&rm&(Zc<77.5)
    lum=c.max(-1); hollow=inside&~room&((m>.4)|(lum<.05)); soil=(Zc<np.minimum(ground(Xc,Yc),46.)-.02)&(Zc>-40); P=V3(.150,.030,.018)*.9
    o=c*np.where(room,3.1,1.)[...,None]; g=np.clip((46-Zc)/40,0,1)[...,None]; E=V3(.050,.036,.026)*(1-g)+V3(.012,.010,.009)*g; st=.5+.5*np.sin(Zc*1.9+np.sin(Xc*.05)*2.2+np.sin(Xc*.013)*5); E=E*(.80+.35*st[...,None]); k=cv2.blur(hollow.astype(f4),(3,3))[...,None]; o=o*(1-k)+P*k; k=cv2.blur(soil.astype(f4),(3,3))[...,None]; o=o*(1-k)+E*k
    e=(hollow|soil).astype(np.uint8); w=max(1,round(W/1500)); L=cv2.morphologyEx(e,cv2.MORPH_GRADIENT,np.ones((w+1,w+1),np.uint8)).astype(f4)*(inside|soil); return o+V3(1.,.42,.16)*(cv2.blur(L,(3,3))*.55)[...,None]
# ---------------------------------------------------------------- one evening
def evening(t,T,S,sky,lamps,d,gain,suns):
    """t 0..1: afternoon -> sunset -> night"""
    K=len(suns); tl=lambda *p:np.interp(t,[q[0] for q in p],[q[1] for q in p]); g=np.clip(t/.56,0,1)*(K-1); k=min(int(g),K-2); w=g-k; w=w*w*(3-2*w); el=1-t/.56; warm=V3(1,.84,.66)*max(el,0)**.35+V3(1.0,.36,.10)*(1-max(el,0)**.35); s=(suns[k]*(1-w)+suns[k+1]*w)*gain*warm/V3(1,.84,.66)*float(tl((0,1),(.35,.85),(.52,.45),(.60,0),(1,0)))
    c=V3(tl((0,1),(.35,.62),(.55,.30),(.72,.055),(1,.010)),tl((0,1),(.35,.54),(.55,.25),(.72,.070),(1,.015)),tl((0,1),(.35,.52),(.55,.30),(.72,.130),(1,.034))); a=sky*c; H,W=d.shape; bg=(d>=fx.FAR*.99); v=(np.arange(H)/H)[:,None]; glow=np.exp(-((v-.40)/.16)**2)*bg*float(tl((.25,0),(.52,1),(.66,.45),(.85,0),(1,0))); a=a+V3(.95,.34,.10)*glow[...,None]*.42
    n=float(tl((.66,0),(.9,1),(1,1)));
    if n>0:
        r=np.random.default_rng(3); st=np.zeros((H,W),f4); N=900; x,y=r.integers(2,W-2,N),(r.random(N)**1.3*H*.46).astype(int); b=r.random(N)**5*1.0+.05
        for i in range(N): cv2.circle(st,(int(x[i]),int(y[i])),max(1,int(W/3840*(1+1.6*b[i]))),float(b[i])*(.8+.2*math.sin(t*T*(3+i%5)+i)),-1,cv2.LINE_AA)
        cl=np.clip(1.35-sky[...,0:1]/np.maximum(sky[...,2:3],1e-3)*1.25,0,1); a=a+st[...,None]*bg[...,None]*V3(.75,.85,1.)*.10*n*cl
    ev=float(tl((0,0),(.4,.15),(.58,.75),(.75,1.45),(1,1.75))); on=float(tl((.36,0),(.62,.55),(.8,1),(1,1))); return (a+s+lamps*on*.9)*2.**ev
class Out:
    def __init__(s,p,W,H,fps=24): s.p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb48le','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-preset','veryfast','-crf','9','-pix_fmt','yuv444p10le','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',p],stdin=subprocess.PIPE)
    def put(s,x): s.p.stdin.write(x.tobytes())
    def close(s): s.p.stdin.close(); s.p.wait()
def shot(n,D,walk,out,fps=24,only=None):
    import overlay; sec,K,_,_=film.CUT[n]; N=int(round(sec*fps)); d=f'{D}/{n}'; S=film.SHOTS.get(n); fr=range(N) if only is None else only; w=None; t0=time.time()
    def emit(x,i):
        nonlocal w
        if only is not None: cv2.imwrite(f'{out}/{n}_{i:04d}.png',(x>>8).astype(np.uint8)[...,::-1]); return
        if w is None: w=Out(f'{out}/{n}.part.mkv',x.shape[1],x.shape[0],fps)
        w.put(x)
    if n=='Z_people':
        for i in fr: c,q=fx.read(f'{d}/{i:04d}'); J=json.load(open(f'{d}/{i:04d}.json')); emit(fx.finish(fx.hazed(c,q,J['M'],J['lens'],J['sy'],1.),.05,i),i)
    elif n=='W_section':
        J=json.load(open(f'{d}/k000.json')); clip=[json.load(open(f'{d}/k{k:03d}.json'))['clip'] for k in range(K)]; cc={}
        def g(k):
            if k not in cc: c,q=fx.read(f'{d}/k{k:03d}'); m,_=fx.read(f'{d}/m{k:03d}'); cc[k]=(fx.hazed(c,q,J['M'],J['lens'],J['sy'],.4),q,m[...,0]); [cc.pop(e) for e in [e for e in cc if e<k-1]]
            return cc[k]
        for i in fr:
            t=i/(N-1); u=ss(.10,.80,t); u=.55*u+.45*np.clip((t-.10)/.70,0,1); x=clip[0]+(clip[-1]-clip[0])*float(u); k=min(max(int(np.searchsorted(clip,x,'right'))-1,0),K-2); A,B=g(k),g(k+1); q=(A[1]>x)&(x<clip[-1]-1e-3); c=np.where(q[...,None],A[0],B[0]); dd=np.where(q,A[1],B[1]); m=np.where(q,A[2],B[2]); o=section(c,m,dd,x,J['M'],J['lens'],J['sy']); H,W=dd.shape; z=1+.06*t; o=cv2.warpAffine(o.astype(f4),np.float32([[z,0,W/2*(1-z)],[0,z,H*.50*(1-z)]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); emit(fx.finish(np.maximum(o,0),.0,i),i)
    elif n=='X_night':
        J=json.load(open(f'{d}/sky.json')); full,q=fx.read(d+'/full'); sky,_=fx.read(d+'/sky'); la,_=fx.read(d+'/lamps'); su=[fx.read(p[:-5])[0] for p in sorted(glob.glob(d+'/sun*.json'))]; g_=q<fx.FAR*.9; L=su[0].mean(-1); lit=g_&(L>np.percentile(L[g_],80)); gain=np.median((full-sky)[lit]/np.maximum(su[0][lit],1e-3),0).astype(f4); hz=lambda c:fx.hazed(c,q,J['M'],J['lens'],J['sy'],1.)
        sh=hz(sky); T_=np.clip((hz(np.ones_like(sky))-hz(np.zeros_like(sky))),0,1); su=[c*T_ for c in su]; la=la*T_
        for i in fr: t=i/(N-1); o=evening(t,sec,None,sh,la,q,gain,su); z=1+.05*t; H,W=q.shape; o=cv2.warpAffine(o.astype(f4),np.float32([[z,0,W*.48*(1-z)],[0,z,H*.55*(1-z)]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); emit(fx.finish(np.maximum(o,0),0.,i),i)
    elif n=='V_build':
        P={k:Keys(d,k,K,raw=k!='B') for k in 'TSLHNWB'}
        for i in fr:
            t=i/fps; u=i/(N-1); M,l,sy=film.dcam(n,u); c=fx.cam(M,l,sy); H_={}
            def get(k):
                if k not in H_: H_[k]=P[k].at(u,c)
                return H_[k]
            o=build(t,get,M,l,sy)
            if t>TB+1.: o2=overlay.apply(o,get('B')[1],'A',i,fps,M,l,sy,'-',maze=False); a=float(ss(TB+1.,TB+2.6,t)); o=o*(1-a)+o2*a
            emit(fx.finish(o,-.05,i),i)
    elif n=='Y_houses':
        A,B=Keys(d,'N',K),Keys(d,'B',K)
        for i in fr: 
            t=i/(N-1); g=t*(K-1); k=min(int(g),K-2); J0,J1=A.get(k).J,A.get(k+1).J; w1=g-k; M=np.array(J0['M'])*(1-w1)+np.array(J1['M'])*w1; q,_,r=np.linalg.svd(M[:3,:3]); M[:3,:3]=q@r; sy=J0['sy']*(1-w1)+J1['sy']*w1; c=fx.cam(M,J0['lens'],sy); a,_=A.at(t,c); b,Z=B.at(t,c); X,Y,_=world(Z,M,J0['lens'],sy); e=(X*.55+Y)-(-70+330*float(ss(.12,.80,t))); m=ss(3,-3,e)[...,None]; o=a*.52*(1-m)+b*m+V3(1.,.62,.24)*(np.exp(-(e/1.3)**2)*(Z<900)*1.2)[...,None]; emit(fx.finish(o,.0,i),i)
    else:
        Q=Keys(d,'k',K)
        for i in fr:
            u=i/(N-1); h=.25/(N-1); M,l,sy=film.dcam(n,u); c=fx.cam(M,l,sy); o,Z=Q.at(u,c); a,b=(fx.cam(*film.dcam(n,min(max(q,0),1))) for q in (u-h,u+h)); o=fx.mblur(o,Z,c,a,b); o=overlay.apply(o,Z,n,i,fps,M,l,sy,walk,maze=False); emit(fx.finish(o,S[3],i),i)
    if w: w.close(); os.replace(f'{out}/{n}.part.mkv',f'{out}/{n}.mkv')
    print(n,len(list(fr)),'frames',round(time.time()-t0),'s',flush=True)
if __name__=='__main__':
    os.makedirs(sys.argv[3],exist_ok=True)
    for q in sys.argv[4].split(','): shot(next(n for n,*_ in film.DEMO if n.startswith(q)),*sys.argv[1:4])
