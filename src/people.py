"""Townsfolk built on the CC0 MakeHuman base mesh: skinned to poses, dressed in 14th-century wool and linen."""
import numpy as np,json,math,os
from scipy.spatial import cKDTree
from geo import *
R_=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/assets/mh/'; _D={}
def data():
    if _D: return _D
    V=[];F={};g=None
    for l in open(R_+'base.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): g=l[2:].strip()
        elif l.startswith('f '): F.setdefault(g,[]).append([int(t.split('/')[0])-1 for t in l.split()[1:]])
    V=np.array(V); T_={}
    for n in('caucasian-male-young','caucasian-female-young','caucasian-male-old','caucasian-female-old'):
        d=np.zeros_like(V)
        for l in open(R_+n+'.target'):
            if l[0] not in '#\n': i,x,y,z=l.split(); d[int(i)]=(float(x),float(y),float(z))
        T_[n]=d
    J=json.load(open(R_+'default.mhskel')); W=json.load(open(R_+'default_weights.mhw'))['weights']; B=list(J['bones']); bi={b:i for i,b in enumerate(B)}; M=np.zeros((len(V),len(B)),'f4')
    for b,l in W.items():
        if b in bi:
            a=np.array(l); M[a[:,0].astype(int),bi[b]]=a[:,1]
    body=np.arange(13380); t=cKDTree(V[body]); hs=np.arange(15328,19158); _,k=t.query(V[hs]); M[hs]=M[k]; M/=M.sum(1,keepdims=True)+1e-9
    _D.update(V=V,F=F,T=T_,J=J,W=M,B=B,bi=bi); return _D
def quat(a,b):
    """rotation matrix taking direction a to b"""
    a,b=norm(a),norm(b); c=float(a@b); v=np.cross(a,b)
    if c<-.9999: return -np.eye(3)
    k=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+k+k@k/(1+c)
POSE={
 'stand':dict(uaL=(.20,-1,.04),laL=(-.42,-.62,.62),uaR=(-.20,-1,.02),laR=(.40,-.66,.60)),
 'idle':dict(uaL=(.20,-1,-.04),laL=(.06,-1,.22),uaR=(-.34,-.92,-.10),laR=(.62,-.30,.40)),
 'walk':dict(uaL=(.16,-1,-.30),laL=(.04,-.95,.14),uaR=(-.16,-1,.26),laR=(-.02,-.78,.62),ulL=(.02,-1,.36),llL=(.0,-1,.02),ulR=(-.02,-1,-.26),llR=(0,-.88,-.52),ftR=(0,-.75,.55)),
 'carry':dict(uaL=(.26,-1,.12),laL=(-.16,-.10,1),uaR=(-.26,-1,.12),laR=(.16,-.10,1)),
 'point':dict(uaL=(.20,-1,.02),laL=(-.3,-.7,.5),uaR=(-.45,-.28,.85),laR=(-.25,.18,1)),
 'sack':dict(uaL=(.62,-.62,.10),laL=(.02,1,.05),uaR=(-.62,-.66,.06),laR=(-.02,1,.02)),
 'guard':dict(uaL=(.24,-1,.0),laL=(-.10,-.85,.45),uaR=(-.42,-.90,.16),laR=(-.10,.02,1)),
 'pray':dict(uaL=(.10,-1,.16),laL=(-.40,.42,.80),uaR=(-.10,-1,.16),laR=(.40,.42,.80),head=.22),
 'kneel':dict(uaL=(.10,-1,.18),laL=(-.40,.46,.76),uaR=(-.10,-1,.18),laR=(.40,.46,.76),ulL=(.02,-1,.06),llL=(0,-.10,-1),ulR=(-.02,-1,.06),llR=(0,-.10,-1),ftL=(0,-.7,-.7),ftR=(0,-.7,-.7),head=.26),
 'sit':dict(uaL=(.26,-.85,.40),laL=(-.30,.02,1),uaR=(-.30,-.70,.62),laR=(.22,.42,.85),ulL=(.10,-.10,1),llL=(.02,-1,.06),ulR=(-.10,-.10,1),llR=(-.02,-1,.10)),
}
def gait(q,rest=(0,-.42,.90)):
    """one instant of a walking cycle, q in 0..1 (0: left heel strikes)"""
    per=lambda x,K,V:float(np.interp(x%1,np.r_[np.array(K)-1,K,np.array(K)+1],np.tile(V,3))); sm=lambda x,K,V:sum(per(x+d,K,V)*w for d,w in((-.03,.25),(0,.5),(.03,.25)))
    P={}
    for s_,o in(('L',0.),('R',.5)):
        x=q+o; th=sm(x,(0,.12,.30,.50,.60,.72,.86),(.40,.32,.03,-.30,-.27,.08,.40)); kn=sm(x,(0,.12,.30,.48,.60,.72,.86,.95),(.06,.26,.12,.16,.62,1.02,.55,.10)); ft=sm(x,(0,.08,.36,.50,.60,.72,.90),(.26,.0,.0,-.42,-.62,-.18,.22)); e=1 if s_=='L' else -1; c,s=math.cos(ft),math.sin(ft)
        P['ul'+s_]=(.02*e,-math.cos(th),math.sin(th)); P['ll'+s_]=(0,-math.cos(th-kn),math.sin(th-kn)); P['ft'+s_]=(.10*e,rest[1]*c+rest[2]*s,rest[2]*c-rest[1]*s); a=-.36*math.cos(2*math.pi*x)-.02; b=a+.30+.10*math.cos(2*math.pi*(x+.5)); P['ua'+s_]=(.17*e,-math.cos(a),math.sin(a)); P['la'+s_]=(-.03*e,-math.cos(b),math.sin(b))
    return P
def person(seed,kind='man',pose='stand',phase=None):
    D=data(); m=Mesh(seed); r=m.r; m.sharp=1.35; m.zg=-30; bi=D['bi']; fem=kind=='woman'; old=r.random()*(.9 if kind=='monk' else .55); sx='female' if fem else 'male'
    VV=D['V']+D['T'][f'caucasian-{sx}-young']*(1-old)+D['T'][f'caucasian-{sx}-old']*old; P0=POSE.get(pose,POSE['stand']); jn=lambda n:VV[D['J']['joints'][n]].mean(0); V0=D['V']; H=lambda b:jn(b+'____head')
    j0=lambda n:V0[D['J']['joints'][n]].mean(0)[1]; LMK=['foot.L____tail','lowerleg01.L____head','upperleg01.L____head','spine01____head','neck01____head']; yb_=[-8.17]+[j0(n) for n in LMK]+[7.28,8.49]; ya_=[VV[:13380,1].min()]+[jn(n)[1] for n in LMK]+[VV[14598:14670,1].mean(),VV[:13380,1].max()]; Y=lambda y:np.interp(y,yb_,ya_)      # heights on the neutral body -> heights on this one
    if pose=='stand' and r.random()<.4 and kind!='monk': P0=POSE['idle']
    if kind=='guard': P0=dict(POSE['guard'])
    if phase is not None: P0=gait(phase) if phase>=0 else dict(uaL=(.17,-1,.02),laL=(-.03,-.96,.24),uaR=(-.17,-1,.02),laR=(.03,-.96,.24),ulL=(.06,-1,.03),llL=(.02,-1,-.03),ulR=(-.06,-1,-.02),llR=(-.02,-1,-.04))      # -1: the same person standing still
    # ---- forward kinematics
    M={}; aim={'upperarm01.L':('uaL','lowerarm01.L'),'lowerarm01.L':('laL','wrist.L'),'upperarm01.R':('uaR','lowerarm01.R'),'lowerarm01.R':('laR','wrist.R'),'upperleg01.L':('ulL','lowerleg01.L'),'lowerleg01.L':('llL','foot.L'),'upperleg01.R':('ulR','lowerleg01.R'),'lowerleg01.R':('llR','foot.R')}
    def h4(R,p): A=np.eye(4); A[:3,:3]=R; A[:3,3]=p-R@p; return A
    def mat(b):
        if b in M: return M[b]
        pa=D['J']['bones'][b]['parent']; Mp=mat(pa) if pa else np.eye(4); A=Mp; tr=lambda p:Mp[:3,:3]@p+Mp[:3,3]
        if b in aim and aim[b][0] in P0:
            a=tr(H(b)); e=tr(H(aim[b][1])); d=np.array(P0[aim[b][0]],float)+r.normal(0,.035,3); A=h4(quat(e-a,d),a)@Mp
        elif b.startswith('foot'):
            s=b[-1]; a=tr(H(b)); e=tr(jn(b+'____tail')); rest=jn(b+'____tail')-H(b); A=h4(quat(e-a,np.array(P0.get('ft'+s,rest),float)),a)@Mp
        elif b.startswith('toe') and False: pass
        elif b=='head' or b=='neck02': 
            t=P0.get('head',.0)*.5+r.normal(0,.03); y=r.normal(0,.16 if kind!='guard' else .04); a=tr(H(b)); c,s=math.cos(t),math.sin(t); Rx=np.array([[1,0,0],[0,c,-s],[0,s,c]]); c,s=math.cos(y),math.sin(y); A=h4(np.array([[c,0,s],[0,1,0],[-s,0,c]])@Rx,a)@Mp
        elif b.startswith('finger') and not b.startswith('finger1'):                     # relaxed, half closed hands
            k=.34 if pose not in('pray','kneel') else .04; k=1.0 if (kind=='guard' and b.endswith('R')) else k; a=tr(H(b)); ax=norm(np.cross(tr(jn(b+'____tail'))-a,(M['wrist.'+b[-1]][:3,:3]@np.array([1. if b[-1]=='L' else -1.,.3,-.5])))); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); A=h4(np.eye(3)+math.sin(k)*K+(1-math.cos(k))*K@K,a)@Mp
        M[b]=A; return A
    for b in D['B']: mat(b)
    T4=np.stack([M[b] for b in D['B']]); 
    def skin(P,W): A=np.einsum('vb,bij->vij',W,T4); return np.einsum('vij,vj->vi',A[:,:3,:3],P)+A[:,:3,3]
    X=skin(VV,D['W']); C=lambda p:np.stack([p[...,0]*.1,-p[...,2]*.1,p[...,1]*.1],-1)
    Fb=[f for f in D['F']['body']]; Ft=D['F']['helper-tights']; cen=lambda Fs:np.array([V0[f].mean(0) for f in Fs])
    out=[]                                                                         # (points, faces, material, wx)
    def shell(F,mt,inf=0.,wxf=None,nz=0.,smooth=0,sm=None,crease=None):
        idx=np.unique(np.concatenate([np.array(f) for f in F])); mp={v:i for i,v in enumerate(idx)}; P=X[idx].copy(); N=np.zeros_like(P); FF=[[mp[v] for v in f] for f in F]
        if smooth:                                                       # let the cloth span hollows instead of clinging
            from scipy.sparse import coo_matrix
            e=np.array([(f[i],f[(i+1)%len(f)]) for f in FF for i in range(len(f))]); e=np.concatenate([e,e[:,::-1]]); A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(P),)*2).tocsr(); A.data[:]=1; dg=np.asarray(A.sum(1)); wt=(np.ones(len(P)) if sm is None else sm(V0[idx]))[:,None]
            for _ in range(smooth): P=P+(A@P/dg-P)*wt*.6
        for f in FF: n=np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]]); N[f]+=n
        N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; q=P*1.; a=inf if np.isscalar(inf) else inf(V0[idx]); P=P+N*(np.asarray(a)[...,None] if not np.isscalar(a) else a)
        if crease is not None: P=P+N*crease(V0[idx],P)[:,None]
        if nz: P=P+N*(nz*np.sin(q[:,0]*3.1+q[:,1]*4.3+seed)*np.sin(q[:,1]*2.3-q[:,2]*3.7+seed*.7))[:,None]
        out.append((C(P),FF,mt,None if wxf is None else wxf(V0[idx],idx)))
    cb=cen(Fb); ct=cen(Ft)
    head=[f for f,c in zip(Fb,cb) if c[1]>5.75 and abs(c[0])<1.35]; hands=[f for f,c in zip(Fb,cb) if abs(c[0])>4.02 and c[1]<2.95 and c[2]>1.1]; feet=[f for f,c in zip(Fb,cb) if c[1]<-7.0]
    oris=[i for b,i in bi.items() if b.startswith('oris')]; jaw=bi.get('jaw'); eyeL=V0[14598:14670].mean(0); hairc=str(r.choice(['hair_dark','hair_brown','hair_fair'])) if old<.42 else 'hair_grey'
    W=D['W']
    def face(v,idx):
        w=np.zeros((len(v),3)); w[:,0]=np.clip((W[idx][:,oris].sum(1)-.55)*3.,0,1)*(np.abs(v[:,0])<.42); w[:,1]=np.exp(-((v[:,1]-eyeL[1]-.34)/.07)**2)*(np.abs(np.abs(v[:,0])-.36)<.30)*(v[:,2]>.8); w[:,2]=np.exp(-(((np.abs(v[:,0])-.55)/.25)**2+((v[:,1]-eyeL[1]+.62)/.28)**2))*(v[:,2]>.6); return w
    shell(head,'skin',lambda v:np.where(v[:,1]<6.25,-.10,0.),face); shell(hands,'skin'); shoes=str(r.choice(['leather','leather','wool_dark']))
    for s_ in(1,-1):                                                        # turnshoes with a pointed toe
        fi=np.array([i for i in range(13380) if V0[i,1]<-7.55 and V0[i,0]*s_>0]); fv=VV[fi]; z0_,z1_=fv[:,2].min()-.07,fv[:,2].max()+.42; gy=fv[:,1].min()-.05; S_=np.linspace(0,1,15); xc=np.interp(z0_+(z1_-z0_)*S_,*(lambda o:(fv[o,2],fv[o,0]))(np.argsort(fv[:,2]))) if 0 else np.interp(S_,(0,.25,.7,1),[fv[np.abs(fv[:,2]-(fv[:,2].min()+q*(fv[:,2].max()-fv[:,2].min())))<.18,0].mean() for q in(.08,.3,.72,.80)]); wd=np.interp(S_,(0,.06,.2,.42,.66,.80,.92,1),(.05,.30,.40,.38,.49,.40,.17,.02)); hh=np.interp(S_,(0,.06,.2,.32,.45,.66,.85,1),(.10,.75,1.18,1.20,.92,.60,.34,.10)); aa=np.linspace(0,2*math.pi,16,endpoint=False); Ps=np.concatenate([np.stack([xc[i]+wd[i]*np.sign(np.cos(aa))*np.abs(np.cos(aa))**.8,gy+hh[i]*np.clip(np.sin(aa),-.04,1)+.0,np.full(16,z0_+(z1_-z0_)*S_[i])],-1) for i in range(15)]); Wf=np.zeros((len(Ps),len(D['B'])),'f4'); Wf[:,bi['foot.L' if s_>0 else 'foot.R']]=1; out.append((C(skin(Ps,Wf)),[[i*16+j,(i+1)*16+j,(i+1)*16+(j+1)%16,i*16+(j+1)%16] for i in range(14) for j in range(16)],shoes,None))
    for g_,s in(('helper-l-eye',1),('helper-r-eye',-1)):
        F=D['F'][g_]; i=np.unique(np.concatenate([np.array(f) for f in F])); c=VV[i].mean(0); z=VV[i][:,2].max()-c[2]; iris=[f for f in F if (VV[f].mean(0)-c)[2]>z*.80]; wht=[f for f in F if (VV[f].mean(0)-c)[2]<=z*.80]
        if iris: shell(iris,'eyeiris')
        if wht: shell(wht,'eyewhite')
    # ---- clothes
    Cc=['wool_brown','cloth_linen','wool_grey','wool_red','wool_blue','wool_green','wool_ochre','wool_dark']; c1,c2,c3=[Cc[i] for i in r.choice(8,3,replace=False,p=[.2,.08,.17,.12,.14,.12,.09,.08])]; long_=kind in('woman','monk','cloak') or pose=='courtier'
    if c1=='cloth_linen': c1='wool_brown'
    if kind=='monk': c1=c3='wool_brown'
    if kind=='guard': c1='cloth_royal'; c2='wool_dark'
    if kind=='king': c1='cloth_royal'; c3='cloth_red'; long_=True
    if kind=='lord': c1=str(r.choice(['cloth_red','cloth_green','cloth_royal','wool_ochre','cloth_ochre'])); c3=str(r.choice(['cloth_red','cloth_royal','wool_dark'])); long_=r.random()<.6
    loose=.55 if kind=='monk' else .26 if fem else .20
    top=[f for f,c in zip(Ft,ct) if (c[1]>.2 or abs(c[0])>2.6) and c[1]<6.02]; hose=[f for f,c in zip(Ft,ct) if c[1]<=.9 and abs(c[0])<3.2]
    arm=lambda v:np.clip((np.abs(v[:,0])-2.4)/1.7,0,1)
    pf=r.uniform(0,6.28,3); tor=lambda v:np.clip((2.3-np.abs(v[:,0]))/.5,0,1)
    def folds(v,p):
        a=np.arctan2(v[:,2],v[:,0]); g=np.sin(a*17+pf[0]+v[:,1]*.5)*.050*np.clip((3.6-v[:,1])/2.4,0,1)*tor(v); s=np.linalg.norm(np.abs(v[:,:3])-np.array([1.7,5.2,.1]),axis=1); e=np.sin(s*7.5+pf[1]+np.sin(a*3+pf[2])*1.6)*.045*(1-tor(v))*(.35+np.exp(-((s-2.4)/.7)**2)+.7*np.exp(-((s-3.7)/.5)**2)); d=np.sin((v[:,0]*1.3+v[:,1]*2.1)*1.9+pf[1])*np.sin((v[:,0]*1.7-v[:,1]*1.2)*1.7+pf[2])*.030*tor(v); return g+e+d
    shell(top,c1,lambda v:.17+.10*tor(v)*np.clip((5.0-v[:,1])/3,0,1)*np.clip((v[:,1]-.9)/1.2,.25,1)+loose*arm(v)**1.4*(1 if kind in('monk','woman') else .30),smooth=26,sm=lambda v:.12+.88*tor(v)*np.clip((5.6-v[:,1])/1.2,0,1),crease=folds)
    if not long_: shell(hose,c2,.03,nz=.018,smooth=2)
    # skirt: lofted from waist to hem, hung in folds, following the legs
    wy=1.15; hem=-7.55 if long_ else r.uniform(-3.3,-2.3) if kind!='guard' else -2.6; tv0=V0[15328:18002]; n,k=(108,18); th=np.linspace(0,2*math.pi,n,endpoint=False); ts=np.linspace(0,1,k); tv=VV[15328:18002]; ring=tv[np.abs(tv0[:,1]-wy)<.35]; ring=ring[np.abs(ring[:,0])<2.2]; a0,b0=np.abs(ring[:,0]).max()+.10,(ring[:,2].max()-ring[:,2].min())/2+.12; cz=(ring[:,2].max()+ring[:,2].min())/2
    hip=tv[(np.abs(tv0[:,1]+.1)<.4)&(np.abs(tv0[:,0])<2.6)]; a1,b1=np.abs(hip[:,0]).max()+.40,(hip[:,2].max()-hip[:,2].min())/2+.42; cz1=(hip[:,2].max()+hip[:,2].min())/2; nf=int(r.integers(9,14)); ph=r.uniform(0,6.28,4); P=[];Wt=[]; wid=(1.62 if fem else 1.42) if long_ else 1.22
    iL,iR,iP,iS=bi['upperleg02.L'],bi['upperleg02.R'],bi['root'],bi['spine05']; jL,jR=bi['lowerleg01.L'],bi['lowerleg01.R']
    for t in ts:
        y=wy+(hem-wy)*t; q=np.clip((wy-y)/1.25,0,1); g_=np.clip((wy-1.25-y)/6.4,0,1); a=(a0+(a1-a0)*q**.8)*(1+(wid-1)*g_); b=(b0+(b1-b0)*q**.8)*(1+(wid-1)*1.35*g_); fold=(.02+.30*g_**.8)*(np.sin(nf*th+ph[0]+.8*np.sin(2*th+ph[1])+t*.6)*.62+.38*np.sin((nf*2-3)*th+ph[2]-t)); P.append(np.stack([(a+fold)*np.cos(th),np.full(n,Y(y))+.10*g_*np.sin(3*th+ph[3]),cz+(cz1-cz)*q+(b+fold)*np.sin(th)],-1))
        w=np.zeros((n,len(D['B'])),'f4'); lg=np.clip((.2-y)/2.2,0,1); L=ss_(-.9,.9,np.cos(th)); kn=np.clip((-3.4-y)/1.6,0,1)*(1. if pose in('kneel','sit') else .55); w[:,iL]=lg*L*(1-kn); w[:,iR]=lg*(1-L)*(1-kn); w[:,jL]=lg*L*kn; w[:,jR]=lg*(1-L)*kn; w[:,iP]=1-lg; Wt.append(w)
    P=np.concatenate(P); Wt=np.concatenate(Wt); Q=skin(P,Wt); FF=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j][::-1] for i in range(k-1) for j in range(n)]; out.append((C(Q),FF,c1,None)); 
    if long_ is False and kind!='guard' and r.random()<.35: pass
    bl_=[(a0+.04)*np.cos(th),np.full(n,0.),(b0+.04)*np.sin(th)]; Bp=[np.stack([bl_[0]*s,np.full(n,Y(wy)+dy),cz+bl_[2]*s],-1) for s,dy in((1.02,-.20),(1.05,-.16),(1.05,.16),(1.02,.20))]; Bq=skin(np.concatenate(Bp),np.tile(np.eye(len(D['B']),dtype='f4')[iS],(4*n,1))); out.append((C(Bq),[[i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n] for i in range(3) for j in range(n)],'leather' if kind!='monk' else 'cloth_linen',None))
    nb_=V0[:13380]; nk_=VV[:13380][(np.abs(nb_[:,1]-6.02)<.16)&(np.abs(nb_[:,0])<1.05)]; na_,nd_,nz_=np.abs(nk_[:,0]).max(),(nk_[:,2].max()-nk_[:,2].min())/2,(nk_[:,2].max()+nk_[:,2].min())/2; Np=[np.stack([(na_+e)*np.cos(th),np.full(n,Y(yy))+.10*np.sin(th)*-1,nz_+(nd_+e)*np.sin(th)],-1) for yy,e in((5.72,.42),(5.88,.22),(6.02,.13),(6.12,.12),(6.13,.05))]; Nq=skin(np.concatenate(Np),np.tile(np.eye(len(D['B']),dtype='f4')[bi['neck01']],(5*n,1))); out.append((C(Nq),[[i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n] for i in range(4) for j in range(n)],c1,None))      # collar
    # ---- hair, beard, headgear on the head bone
    hi=np.unique(np.concatenate([np.array(f) for f in head])); hv=VV[hi[V0[hi][:,1]>6.55]]; y675=float(Y(6.75)); hc=np.array([0,(hv[:,1].max()+y675)/2,(hv[:,2].max()+hv[:,2].min())/2-.12]); hr=np.array([np.abs(hv[:,0]).max(),(hv[:,1].max()-y675)/2,(hv[:,2].max()-hv[:,2].min())/2-.1]); Mh=M['head']; hd=lambda p:C((Mh[:3,:3]@np.asarray(p,float).T).T+Mh[:3,3])
    hat={'guard':'kettle','woman':str(r.choice(['veil','veil','wimple','hair'])),'monk':'hood' if r.random()<.6 else 'tonsure','cloak':'hood','king':'crown'}.get(kind) or str(r.choice(['hood','straw','cap','hair','coif','hair']))
    if hat=='straw' and (pose=='sit' or kind=='lord'): hat='cap'
    ha_=np.arctan2(hv[:,2]-hc[2],hv[:,0]); hd_=np.hypot(hv[:,2]-hc[2],hv[:,0]); hk=cKDTree(np.concatenate([np.stack([ha_+o,hv[:,1]*1.1],1) for o in(-2*math.pi,0,2*math.pi)])); hd3=np.tile(hd_,3); sk=lambda a,y:float(np.sort(hd3[hk.query((math.atan2(math.sin(a),math.cos(a)),y*1.1),k=7)[1]])[-3:].mean())      # skull radius by bearing and height
    def cap(mt,inf,y0,front,fold=0.,noise=.0,nn=40,kk=14,drop=None):
        """skull shell from the crown to y0 (dm), open over the face"""
        y0,front=float(Y(y0)),float(Y(front)); y735=float(Y(7.35))
        P=[]
        for i in range(kk):
            v=i/(kk-1); 
            for j in range(nn):
                a=2*math.pi*j/nn; fr=max(0.,math.sin(a)); yb=y0+(front-y0)*ss_(.30,.75,fr); y=(hc[1]+hr[1]+inf)-( (hc[1]+hr[1]+inf)-yb)*v**1.35; ph_=math.pi/2*min(1.,v*1.6); top_=hc[1]+hr[1]
                if y>top_-.55: q_=np.clip((y-(top_-.55))/(.55+inf),0,1); rad=(sk(a,top_-.55)+inf)*math.sqrt(max(0.,1-q_*q_))
                else: rad=max(sk(a,max(y,y675))+inf,(sk(a,y735)+inf)*(.97 if drop else .0))+(drop or 0.)*np.clip((hc[1]-.35-y)/1.4,0,1)*(1. if math.sin(a)<.55 else .35)
                w=1+noise*math.sin(a*17+v*9+seed)+fold*math.sin(a*7+seed)*np.clip((hc[1]-y)/1.2,0,1); P.append([hc[0]+rad*w*math.cos(a),y,hc[2]+rad*w*math.sin(a)])
        out.append((hd(np.array(P)),[[i*nn+j,i*nn+(j+1)%nn,(i+1)*nn+(j+1)%nn,(i+1)*nn+j][::-1] for i in range(kk-1) for j in range(nn)],mt,None))
    if hat=='crown':
        cap(hairc,.11,6.5,7.93,noise=.022,drop=.14); y=float(Y(7.98)); a_=np.linspace(0,2*math.pi,40,endpoint=False); R1=np.array([sk(a,y)+.17 for a in a_]); P=np.concatenate([np.stack([hc[0]+R1*(1+q)*np.cos(a_),y+dy+(up*(np.arange(40)%5==0)),hc[2]+R1*(1+q)*np.sin(a_)],-1) for q,dy,up in((0,-.10,0),(.01,.18,0),(.06,.30,.42))]); out.append((hd(P),[[i*40+j,(i+1)*40+j,(i+1)*40+(j+1)%40,i*40+(j+1)%40] for i in range(2) for j in range(40)],'gold',None))
    if hat in('hair','cap','straw','coif','tonsure'): cap(hairc,.11,6.75 if not fem else 5.6,7.93,noise=.022,drop=.12)
    if fem and hat!='hair': cap(hairc,.05,7.0,7.90,noise=.015)
    if hat=='hood': cap(hairc,.05,7.0,7.92); cap(c3,.17,5.6,7.98,fold=.05,drop=.85)
    if hat in('veil','wimple'): cap('cloth_linen' if r.random()<.6 else 'wool_grey',.13,5.1,7.99,fold=.06,drop=.62)
    if hat=='wimple':                                                           # linen wrapped under the chin
        rows=[(6.66,.05),(6.5,.10),(6.3,.09),(6.1,.12),(5.85,.30),(5.62,.62)]; nn=40; P=[]
        for yy,e in rows:
            for j in range(nn): a=2*math.pi*j/nn; y=float(Y(yy))-(.10*max(0,math.sin(a)) if yy>6.4 else 0); q=max(sk(a,max(y,y675-.0))*(.94 if yy<6.45 else 1.),na_)+e; P.append([q*math.cos(a),y,hc[2]*(1 if yy>6.2 else .6)+q*math.sin(a)])
        out.append((hd(np.array(P)),[[i*nn+j,(i+1)*nn+j,(i+1)*nn+(j+1)%nn,i*nn+(j+1)%nn] for i in range(5) for j in range(nn)],'cloth_linen',None))
    if hat=='coif': cap('cloth_linen',.10,7.0,7.88)
    if hat=='cap': cap(c3,.20,7.62,7.80,fold=.03); 
    if hat=='straw' or hat=='kettle':
        mt='hay' if hat=='straw' else 'steel'; y=hc[1]+hr[1]*.42; b0_,b1_=((2.25,.95) if hat=='straw' else (1.62,.98)); pr=[(b0_,y-.16),(b0_*.99,y-.10),(1.02,y+.10),(.97,y+.55),(.62,y+.92),(.02,y+1.02)]; a_=np.linspace(0,2*math.pi,32,endpoint=False); P=np.concatenate([np.stack([hc[0]+rr*np.cos(a_),np.full(32,yy),hc[2]+rr*1.12*np.sin(a_)],-1) for rr,yy in pr]); out.append((hd(P),[[i*32+j,i*32+(j+1)%32,(i+1)*32+(j+1)%32,(i+1)*32+j][::-1] for i in range(len(pr)-1) for j in range(32)],mt,None))
        if hat=='kettle': cap('steel',.12,5.6,7.90,drop=.70)
    if not fem and hat!='kettle' and (r.random()<.62 or kind=='king'):
        jw=[f for f,c in zip(Fb,cb) if c[1]>5.95 and c[1]<7.0 and c[2]>.35 and abs(c[0])<.90 and (c[1]<6.56 or abs(c[0])>.46)]
        if jw: shell(jw,hairc,lambda v:-.03+.17*np.clip((6.98-v[:,1])/.5,0,1)*np.clip((v[:,2]-.35)/.4,0,1)*np.where((np.abs(v[:,0])<.46)&(v[:,1]>6.45),.45,1.),nz=.02,smooth=2)
    # ---- cloak
    if kind in('cloak','king') or (kind=='lord' and r.random()<.4 and pose!='sit') or (kind=='man' and r.random()<.28) or (kind=='guard' and r.random()<.5):
        c=c3 if kind!='guard' else 'cloth_royal'; n2=46; an=np.linspace(-.42*math.pi+math.pi/2-.0,2.42*math.pi-math.pi/2,n2); an=np.linspace(math.radians(118),math.radians(422),n2); P=[];Wt=[]; ks=16; sh=bi['spine01']; hem2=-6.6 if kind!='man' else -4.2
        for i in range(ks):
            t=i/(ks-1); y=5.75+(hem2-5.75)*t; q=ss_(0,.13,t); a=(.92+(2.32-.92)*q)*(1+.34*t); b=(.80+(1.35-.80)*q)*(1+.50*t); f=(.03+.26*t)*np.sin(np.arange(n2)*.92+ph[0]+t); P.append(np.stack([(a+f)*np.cos(an),np.full(n2,Y(y)),-.05+(b+f)*np.sin(an)],-1)); w=np.zeros((n2,len(D['B'])),'f4'); l=np.clip((.5-y)/5,0,.35); w[:,sh]=1-l; w[:,iP]=l; Wt.append(w)
        Q=skin(np.concatenate(P),np.concatenate(Wt)); out.append((C(Q),[[i*n2+j,i*n2+j+1,(i+1)*n2+j+1,(i+1)*n2+j][::-1] for i in range(ks-1) for j in range(n2-1)],c,None))
    # ---- drop onto the ground and emit
    k=r.uniform(.98,1.06)*(1.02 if not fem else 1.0); mn=min(o[0][:,2].min() for o in out if o[2] in('leather','skin','wool_dark')); z0=mn
    if pose=='sit': z0=float(C(X[[i for i in range(13380) if abs(V0[i][1]+.55)<.12 and V0[i][2]<-.3]])[:,2].min())-.46
    for P,FF,mt,wx in out:
        P=(P-np.array([0,0,z0]))*k
        for f in FF: m.poly([P[i] for i in f],mt,wx=[(9.,9.,0.)]*len(f) if wx is None else [tuple(wx[i]) for i in f],smooth=True)
    hR=(C(M['wrist.R'][:3,:3]@jn('wrist.R____tail')+M['wrist.R'][:3,3])-np.array([0,0,z0]))*k; hL=(C(M['wrist.L'][:3,:3]@jn('wrist.L____tail')+M['wrist.L'][:3,3])-np.array([0,0,z0]))*k
    if kind=='guard':
        x,y=hR[0]-.02,hR[1]-.055; m.obox((x,y,.02),(x,y,2.28),.034,.034,'timber',up=(0,1,0)); m.poly([V(x,y-.012,2.66),V(x-.028,y-.012,2.28),V(x+.028,y-.012,2.28)],'iron'); m.poly([V(x+.028,y+.012,2.28),V(x-.028,y+.012,2.28),V(x,y+.012,2.66)],'iron'); q=[V(x,y,2.36),V(x,y-.20,2.42),V(x,y-.235,2.27),V(x,y-.20,2.12),V(x,y,2.16)]; m.poly(q,'iron'); m.poly([V(x,y,2.33),V(x,y+.15,2.24),V(x,y,2.20)],'iron')
        for s in(-1,1): m.poly([V(s*.0-.085+a,hL[1]*0-.215,z) for a,z in((0,1.16*k),(.17,1.16*k),(.17,1.05*k),(.085,.95*k),(0,1.05*k))][::s],'cloth_linen') if 0 else None
    if pose=='carry':
        c=(hR+hL)/2+V(0,-.06,.02)
        if r.random()<.5:
            with m.at(T((c[0],c[1]-.06,c[2]-.06))): m.lathe([(.10,0),(.16,.01),(.21,.13),(.20,.15),(.15,.04),(0,.03)],16,'hay'); [sph_(m,r.normal(0,.07),r.normal(0,.07),.12,.045,str(r.choice(['cloth_red','cloth_ochre','hay','cloth_green']))) for _ in range(9)]
        else: m.box((c[0]-.24,c[1]-.22,c[2]-.05),(c[0]+.24,c[1]+.08,c[2]+.17),'plank',grain=(1,0,0))
    if pose=='sack': nk=(C(M['spine01'][:3,:3]@H('neck01')+M['spine01'][:3,3])-np.array([0,0,z0]))*k; tubes=[(-.40,nk[1]+.13,nk[2]-.02),(0,nk[1]+.19,nk[2]+.05),(.40,nk[1]+.13,nk[2]-.04)]; from props import tube; tube(m,tubes,[.12,.18,.10],'cloth_linen',14)
    return m
def ss_(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def sph_(m,x,y,z,r,mat):
    with m.at(T((x,y,z),0,(r,r,r))): m.lathe([(math.cos(t),math.sin(t)) for t in np.linspace(-math.pi/2,math.pi/2,6)],8,mat)
