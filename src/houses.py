"""Parametric 14th-century town houses. Local frame: street front on y=0 facing -Y, depth +Y, x in [-w/2,w/2], z=0 = street level."""
import numpy as np, math
from geo import *
def sides(w,d,y0=0.,x=0.): 
    a,b=x-w/2,x+w/2; return flat((a,y0),(b,y0)),flat((b,y0),(b,y0+d)),flat((b,y0+d),(a,y0+d)),flat((a,y0+d),(a,y0))
def tframe(m,f,u0,u1,z0,z1,ops,style,w=.17,pr=.035,mat='timber',bay=1.25):
    """exposed oak frame laid over a panel, respecting the openings"""
    r=m.r; j=lambda s=.02:r.uniform(-s,s); ops=[o for o in ops if o['z']>=z0-.01 and o['z']<z1]
    b=lambda p,q,ww=w,p2=pr:beam(m,f,p,q,ww*r.uniform(.88,1.12),p2+r.uniform(-.006,.006),mat)
    b((u0,z0+w/2),(u1,z0+w/2),w*1.15,pr+.01); b((u0,z1-w/2),(u1,z1-w/2),w*1.1,pr+.008)
    if LOD[0]==2: bay=1.7; style='brace'
    P=sorted([u0+w/2,u1-w/2]+[e for o in ops for e in (o['u']-o['w']/2-w*.55,o['u']+o['w']/2+w*.55)]); Q=[P[0]]
    if style=='close': bay=.55
    for x in P[1:]:
        if x-Q[-1]<w*.8: 
            continue
        inside=any(o['u']-o['w']/2-w>Q[-1]-.01-w and abs((x+Q[-1])/2-o['u'])<.05 for o in ops)
        if not inside and x-Q[-1]>bay*1.45:
            k=int(round((x-Q[-1])/bay)); a=Q[-1]; Q+= [a+(x-a)*i/k for i in range(1,k)]
        Q.append(x)
    for x in Q: b((x+j(),z0+w),(x+j(),z1-w))
    for a,c in zip(Q[:-1],Q[1:]):
        o=next((o for o in ops if abs((a+c)/2-o['u'])<max(.06,o['w']*.4)),None); g=c-a
        if g<.5: continue
        if o:
            if o['fill']!='door':
                b((a,o['z']-w*.45),(c,o['z']-w*.45),w*.85); zz=o['z']-w
                if style in('cross','ornate') and zz-z0-w>.35: b((a+w*.3,z0+w),(c-w*.3,zz),w*.7,pr-.008); b((c-w*.3,z0+w),(a+w*.3,zz),w*.7,pr-.012)
            if o['z']+o['h']<z1-w*1.9: b((a,o['z']+o['h']+w*.45),(c,o['z']+o['h']+w*.45),w*.85)
        else:
            zm=z0+(z1-z0)*r.uniform(.42,.55)
            if style=='close':
                if r.random()<.0: b((a,zm),(c,zm),w*.7)
                continue
            b((a,zm),(c,zm),w*.8)
            if style=='brace':
                d=1 if r.random()<.5 else -1; p,q=((a+w*.4,z0+w),(c-w*.4,z1-w)) if d>0 else ((c-w*.4,z0+w),(a+w*.4,z1-w)); b(p,q,w*.8,pr-.01)
            elif style=='cross': b((a+w*.3,z0+w),(c-w*.3,zm-w*.3),w*.7,pr-.01); b((c-w*.3,z0+w),(a+w*.3,zm-w*.3),w*.7,pr-.014)
            elif style in('curved','ornate'):
                for s in (0,1):
                    x0,x1=(a+w*.4,(a+c)/2) if s==0 else (c-w*.4,(a+c)/2); pts=[(x0+(x1-x0)*(1-math.cos(t)),z0+w+(zm-z0-w*1.2)*math.sin(t)) for t in np.linspace(0,math.pi/2,4)]
                    for p,q in zip(pts[:-1],pts[1:]): b(p,q,w*.7,pr-.01)
def quoins(m,f,u0,u1,z0,z1,mat='ashlar',ends=(1,1)):
    if LOD[0]==2: return
    z=z0;i=0
    while z<z1-.1:
        h=min(m.r.uniform(.26,.38),z1-z); l=.42 if i%2 else .26
        if ends[0]: sb(m,f,u0,u0+l,z+.012,z+h-.012,.022,mat)
        if ends[1]: sb(m,f,u1-l,u1,z+.012,z+h-.012,.022,mat)
        z+=h;i+=1
def awning(m,x0,x1,z,cloth,dep=1.25):
    k=7 if not LOD[0] else 3; X=np.linspace(x0,x1,k+1); a=-dep; sg=lambda i:.05*math.sin(i*1.9)
    for i in range(k):
        q=[V(X[i],a,z-.55-sg(i)),V(X[i+1],a,z-.55-sg(i+1)),V(X[i+1],-.02,z),V(X[i],-.02,z)]; m.poly(q,cloth,smooth=True); m.poly([q[0]-V(0,0,.18+.03*(i%2)),q[1]-V(0,0,.18+.03*((i+1)%2)),q[1],q[0]],cloth)
    for x in (x0+.05,x1-.05): m.obox((x,-.03,z-.9),(x,a,z-.6),.05,.05,'timber')
def sign(m,x,z,cloth):
    m.obox((x,-.02,z),(x,-.95,z+.03),.03,.03,'iron',grain=False); m.obox((x,-.05,z-.38),(x,-.6,z),.02,.02,'iron',grain=False); m.box((x-.022,-.90,z-.68),(x+.022,-.26,z-.08),'door',grain=(0,0,1)); [m.box((x-.03,a,b),(x+.03,c,d),'timber') for a,b,c,d in((-.93,-.71+z,-.23,-.66+z),(-.93,-.11+z,-.23,-.06+z),(-.93,-.71+z,-.88,-.06+z),(-.28,-.71+z,-.23,-.06+z))]
    emblem(m,x,-.58,z-.385,{'cloth_red':0,'cloth_blue':1,'cloth_ochre':2,'gold':3}.get(cloth,0)+(4 if x>0 and cloth in('cloth_red','cloth_blue') else 0))
def emblem(m,x,y,z,k):
    """trade sign in gilt silhouette: boot, fish, pretzel, goblet, shears, key"""
    ring=lambda cy,cz,r,w,n=12:[[(cy+a*math.cos(t),cz+a*math.sin(t)) for a,t in((r,t0),(r,t1),(r-w,t1),(r-w,t0))] for t0,t1 in((2*math.pi*i/n,2*math.pi*(i+1)/n) for i in range(n))]; bar_=lambda a,b,w:(lambda d,l:[(a[0]-d[1]/l*w,a[1]+d[0]/l*w),(b[0]-d[1]/l*w,b[1]+d[0]/l*w),(b[0]+d[1]/l*w,b[1]-d[0]/l*w),(a[0]+d[1]/l*w,a[1]-d[0]/l*w)])((b[0]-a[0],b[1]-a[1]),math.dist(a,b))
    S={0:[[(-.10,.20),(.04,.20),(.05,-.06),(-.09,-.06)],[(-.09,-.06),(.05,-.06),(.20,-.13),(.20,-.19),(-.10,-.19)]],1:[[(-.20,0),(-.10,.08),(.03,.08),(.12,0),(.03,-.08),(-.10,-.08)],[(.10,0),(.21,.09),(.21,-.09)]],2:ring(-.09,.05,.10,.035)+ring(.09,.05,.10,.035)+[bar_((-.13,-.02),(.08,-.17),.018),bar_((.13,-.02),(-.08,-.17),.018)],3:[[(-.13,.19),(.13,.19),(.07,.02),(-.07,.02)],bar_((0,.03),(0,-.14),.018),[(-.10,-.14),(.10,-.14),(.10,-.18),(-.10,-.18)]],4:[bar_((-.13,-.18),(.08,.19),.02),bar_((.13,-.18),(-.08,.19),.02)]+ring(-.13,-.16,.06,.022)+ring(.13,-.16,.06,.022),5:ring(-.12,0,.085,.03)+[bar_((-.04,0),(.20,0),.017),bar_((.13,0),(.13,-.09),.017),bar_((.19,0),(.19,-.09),.017)]}[k%6]
    for q in S:
        for s in(-1,1): m.poly([V(x+s*.034,y+a,z+b) for a,b in(q if s>0 else q[::-1])],'gold')
def joists(m,x0,x1,y,z,out,every=.48,h=.18):
    if LOD[0]==2: return
    if LOD[0]: every=.8
    for x in np.arange(x0+.12,x1-.05,every): m.obox((x,y+.05,z),(x,y-out+.03,z),.13,h,'timber')
def dormer(m,x,y,z,w,h,dep,kind,mat='plaster',ax=-1):
    """gabled dormer facing -Y"""
    with m.at(T((x,y,z))):
        f,rr,_,l=sides(w,dep); o=[op(w/2,.15,w*.52,h-.45,'rect','glass' if m.r.random()<.6 else 'shut',.09,.14,fmat='timber',proud=.03,sill=False)]; zt=m.top; m.top=h; wall(m,f,0,w,-.1,h,mat,o,fmat='timber'); wall(m,rr,0,dep,-.1,h,mat,dz=9);wall(m,l,0,dep,-.1,h,mat,dz=9); tframe(m,f,0,w,-.05,h,o,'none',.11,.03); gable_wall(m,f,0,w,h,w/2*1.1,mat); gable_roof(m,-w/2,w/2,0,dep+.4,h,math.atan(1.1),kind,'y',.18,.2,0,.07,rafters=False); m.top=zt
def roofkind(r,cls): return str(r.choice(['tile','moss','slate','shingle','pan'],p={'rich':[.42,.13,.31,.05,.09],'mid':[.42,.2,.12,.16,.10],'poor':[.18,.17,.0,.55,.10]}[cls]))
def house(seed,kind,w,d,floors=2,cls='mid',shop=False,axis=None,detail=1,found=7.):
    m=Mesh(seed); r=m.r; m.info={}; hw=w/2; c=lambda a:str(r.choice(a)); soot=r.uniform(0,.12); m.soot=soot
    stone=c(['stoneA','stoneA','stoneB','stoneC','stoneD']); rk=roofkind(r,cls); axis=axis or ('y' if r.random()<(.66 if w<7 else .4) else 'x'); shut=c(['shutterwood','shutpaint','shutpaint']); lit=lambda:'lit' if r.random()<.13 else 'glass'
    if kind=='tower': axis='y'
    h0=r.uniform(3.0,3.5) if kind!='poor' else r.uniform(2.3,2.6); hf=r.uniform(2.5,2.8); pitch=math.radians(r.uniform(49,57) if axis=='y' else r.uniform(43,50))
    stoneup=kind in('stone','step','tower'); body='plaster' if kind in('timber','plaster') else (c(['roughwood','plaster','stoneD']) if kind=='poor' else stone); H=h0+hf*(floors-1); m.top=H; fr='ashlar' if kind!='poor' else 'timber'
    jet=[0.]; F=sides(w,d); f,sr,bk,sl=F
    # ---- ground floor
    gm=stone if kind!='poor' else body; dside=1 if r.random()<.5 else -1; dw=r.uniform(1.0,1.2); du=hw+dside*(hw-dw/2-.55); ops=[op(du,.12,dw,2.15 if h0>2.9 else 1.85,c(['point','round','seg']) if kind!='poor' else 'rect','door',.18 if kind!='poor' else .12,.3,sill=False)]
    rest=w-dw-1.3; cu=hw-dside*(hw-rest/2-.45)
    if shop and rest>1.5: 
        sw=min(rest-.3,2.6); k=c(['seg','round','rect']); hh=min(h0-1.15,1.75 if k!='round' else 1.0+sw/2); ops.append(op(cu,.85,sw,hh,k,'dark' if r.random()<.55 else 'lit',.17,.34,shutters=None,mull=1))
        m.box((-hw+cu-sw/2-.1,-.5,.78),(-hw+cu+sw/2+.1,.12,.86),'plank',grain=(1,0,0)); [m.obox((-hw+cu+s*sw*.42,-.42,.78),(-hw+cu+s*sw*.42,-.0,.35),.07,.07,'timber') for s in(-1,1)]
    elif rest>1.3:
        for k in range(1 if rest<2.6 else 2): ops.append(op(cu+(k-.5)*(1.3 if rest>=2.6 else 0)+(0 if rest>=2.6 else .0),1.15,.72,1.05,'rect',c(['grille','glass','shut']),.15,.26))
    m.zg=0; wall(m,f,0,w,-found,h0,gm,ops,top=h0+.4 if jet else H,fmat=fr)
    for g,L in((sr,d),(sl,d),(bk,w)):
        o=[] 
        if g is bk: o=[op(L*.3,.1,1.0,2.0,'rect','door',.14,.25,sill=False),op(L*.72,1.2,.7,.9,'rect','glass',.13,.25)]
        wall(m,g,0,L,-found,h0,gm,o,fmat=fr)
    if stoneup or kind=='plaster': quoins(m,f,0,w,-.3,h0 if kind=='timber' else H); 
    m.box((-hw+du-dw/2-.2,-.42,-.6),(-hw+du+dw/2+.2,.02,.12),'ashlar',skip='bd')
    # ---- upper floors
    y=0.; z=h0; sty=c(['brace','cross','curved','close','ornate','brace']); dd=d
    for i in range(1,floors):
        zt=z+hf
        if kind=='timber' or (kind=='poor' and r.random()<.3):
            j=r.uniform(.28,.5) if (kind=='timber' and i<4) else 0.; 
            if j: 
                joists(m,-hw,hw,y,z-.02,j); y-=j
                m.poly([V(-hw,y,z-.03),V(-hw,y+j+.02,z-.03),V(hw,y+j+.02,z-.03),V(hw,y,z-.03)],'plank',grain=(1,0,0),wx=[(5,.05,.5)]*4)
                m.box((-hw-.02,y-.03,z-.1),(hw+.02,y+.16,z+.12),'timber',grain=(1,0,0))
                if r.random()<.6:
                    for x in (-hw+.1,hw-.1): m.obox((x,y+j-.02,z-.75),(x,y+.06,z-.12),.13,.15,'timber')
        L=d-y; g=sides(w,L,y); n=max(1,int(w/2.3)) ; nn=n if r.random()<.75 else max(1,n-1); O=[]; band=kind=='timber' and r.random()<.3 and w>5.2
        ww=r.uniform(.85,1.15); wh=r.uniform(1.15,1.4)
        for k in range(nn):
            u=w*(k+.5)/nn+r.uniform(-.08,.08)
            if kind in('stone','step','tower'):
                if kind!='tower' and r.random()<.75: O.append(op(u,z+.75,min(1.25,w/nn-.7),1.75,'point','tracery',.17,.3,lights=2))
                else: O.append(op(u,z+.85,.62,1.3,c(['point','round','rect']),lit(),.15,.3))
            else: O.append(op(u,z+.88,(min(w/nn-.75,1.9) if band else ww),min(wh,hf-1.25),'rect',lit() if r.random()<.88 else 'shut',.10 if kind=='timber' else .14,.16 if kind=='timber' else .24,fmat='timber' if kind=='timber' else 'ashlar',shutters=shut if (not band and r.random()<.45) else None))
        wall(m,g[0],0,w,z,zt,body,O,fmat='timber' if kind in('timber',) else fr)
        if kind=='timber': tframe(m,g[0],0,w,z+.08,zt,O,sty,mat='timber')
        for q,Lq,sd in ((g[1],L,1),(g[3],L,1),(g[2],w,0)):
            Os=[]
            if r.random()<.6: 
                for k in range(1 if Lq<8 else 2): Os.append(op(Lq*(k+.5)/(1 if Lq<8 else 2)+r.uniform(-.6,.6),z+.9,.72,1.05,'rect','glass',.10,.18,fmat='timber' if kind=='timber' else 'ashlar'))
            wall(m,q,0,Lq,z,zt,body,Os,fmat='timber' if kind=='timber' else fr)
            if kind=='timber' and detail: tframe(m,q,0,Lq,z+.05,zt,Os,'brace' if sty!='cross' else 'cross',bay=1.7)
        if stoneup and i==1: 
            for q,Lq in zip(g,(w,L,w,L)): sb(m,q,0,Lq,z-.1,z+.06,.07,'ashlar')
        z=zt
    L=d-y; g=sides(w,L,y); tp=math.tan(pitch); rh=hw*tp if axis=='y' else L/2*tp
    # ---- top
    if kind=='tower':
        if r.random()<.45:
            zz=max(machicolation(m,q,0,Lq,z,1.0,.32,stone) for q,Lq in zip(g,(w,L,w,L))); 
            for q,Lq in zip(g,(w,L,w,L)): crenel(m,q,-.32,Lq+.32,zz,stone,over=.32,merlon=.9,gap=.6,slit=False)
            m.poly([V(-hw-.3,y-.3,zz),V(hw+.3,y-.3,zz),V(hw+.3,d+.3,zz),V(-hw-.3,d+.3,zz)],'lead'); pyramid_roof(m,-hw+.55,hw-.55,y+.55,d-.55,zz+1.3,w*.9,rk if rk!='shingle' else 'tile',.25); 
            for q,Lq in zip(sides(w-1.1,L-1.1,y+.55),(w-1.1,L-1.1,w-1.1,L-1.1)): wall(m,q,0,Lq,zz,zz+1.3,stone)
            top=zz+w
        else: 
            for q,Lq in zip(g,(w,L,w,L)): sb(m,q,-.1,Lq+.1,z-.12,z+.05,.1,'ashlar')
            top=z+w*1.25; pyramid_roof(m,-hw,hw,y,d,z,w*1.25,rk,.45,ridge_len=max(0,L-w)*.8)
    elif axis=='y':
        step=kind=='step'; hipf=(r.uniform(.25,.42) if (not step and r.random()<.22) else 0); hh=rh
        for q,front in ((g[0],1),(g[2],0)):
            O=[]; gw=hw*2*(1-.42)
            if front: 
                fw=min(.95,w*.16+.1); O=[op(hw,z+.55,fw,min(1.35,rh*.36),'rect',c(['shut','glass','shut','lit']) if kind!='step' else 'glass',.1,.16,fmat='timber' if kind=='timber' else 'ashlar',sill=False)]
            if hipf: # clipped triangle
                zc=z+rh*(1-hipf); u=[0,w,hw+hw*hipf,hw-hw*hipf]; oo=O[0] if O else None
                if oo: 
                    a,b=oo['u']-oo['w']/2,oo['u']+oo['w']/2; e=lambda uu:min(zc,z+rh*(1-abs(uu-hw)/hw))
                    for p in ([(0,z),(a,z),(a,e(a)),(hw-hw*hipf,zc)],[(b,z),(w,z),(hw+hw*hipf,zc),(b,e(b))],[(a,z),(b,z),(b,oo['z']),(a,oo['z'])],[(a,oo['z']+oo['h']),(b,oo['z']+oo['h']),(b,zc),(a,zc)]): m.poly([q(*k) for k in p],body,uv=p)
                    opening(m,q,oo,body,oo['fmat'] if 'fmat' in oo else 'timber',lambda zz:(zz,1,0),5)
                else: p=list(zip(u,[z,z,zc,zc])); m.poly([q(*k) for k in p],body,uv=p)
            else: gable_wall(m,q,0,w,z,rh,body,O)
            if kind=='timber':
                ks=[.0,.36,.68]; b=lambda p,s,ww=.15:beam(m,q,p,s,ww,.034); xe=lambda t:hw*(t)
                b((.05,z+.09),(w-.05,z+.09),.18)
                for t in ks[1:]:
                    if t<1-hipf: b((xe(t)+.05,z+rh*t),(w-xe(t)-.05,z+rh*t))
                if not O: b((hw,z+.1),(hw,z+rh*(1-hipf)-.1))
                else: 
                    o=O[0]; [b((o['u']+s*(o['w']/2+.09),z+.1),(o['u']+s*(o['w']/2+.09),z+rh*.68 if .68<1-hipf else z+rh*.36)) for s in(-1,1)]; b((o['u']-o['w']/2-.1,o['z']-.08),(o['u']+o['w']/2+.1,o['z']-.08),.12); b((o['u']-o['w']/2-.1,o['z']+o['h']+.08),(o['u']+o['w']/2+.1,o['z']+o['h']+.08),.12)
                for s in(-1,1): b((hw+s*hw*.66,z+.15),(hw+s*hw*.36,z+rh*.36),.13); b((hw+s*hw*.36,z+rh*.40),(hw+s*hw*.08,z+rh*.66),.12) if .68<1-hipf else None
        if step:                                                     # crow-stepped parapet gables
            n=max(4,int(rh/.85)); 
            for yy,t in ((y-.02,.42),(d-.40,.42)):
                for i in range(n):
                    zb=z+rh*i/n; zt=z+rh*(i+1)/n+.42; xa=hw*(1-i/n)+.12
                    if i==n-1: m.box((-xa,yy,zb),(xa,yy+t,zt+.25),stone,skip='d'); m.box((-xa-.05,yy-.05,zt+.25),(xa+.05,yy+t+.05,zt+.33),'ashlar')
                    else:
                        xb=hw*(1-(i+1)/n)+.12
                        for s in(-1,1): 
                            a,b=sorted((s*xa,s*(xb-.02))); m.box((a,yy,zb),(b,yy+t,zt),stone,skip='d'); m.box((a-.04,yy-.05,zt),(b+.04,yy+t+.05,zt+.09),'ashlar')
        gable_roof(m,-hw,hw,y+(.38 if step else 0),d-(.38 if step else 0),z,pitch,rk,'y',.42 if not step else .25,.0 if step else r.uniform(.3,.55),r.uniform(.05,.14),barge=not step,hip=(hipf,hipf*.0),rafters=bool(detail)); top=z+rh
        if kind=='timber' and r.random()<.35 and not hipf: m.obox((0,y+.6,z+rh*.80),(0,y-1.0,z+rh*.80+.05),.16,.18,'timber'); m.obox((0,y-.85,z+rh*.8-.35),(0,y-.85,z+rh*.8),.12,.05,'iron',up=(0,1,0),grain=False)
        if w>6 and r.random()<.55:
            for s in ((1,) if r.random()<.6 else (-1,1)):
                yy=y+L*r.uniform(.4,.65); 
                with m.at(T((0,yy,0),-s*math.pi/2 if s<0 else math.pi/2)): dormer(m,0,-hw*.62,z+hw*.38*tp-.2,1.25,1.25,1.6,rk,'plaster')
    else:
        for q in (g[1],g[3]):
            gable_wall(m,q,0,L,z,rh,body,[op(L/2,z+.7,.7,.95,'rect','shut',.1,.16,fmat='timber',sill=False)] if r.random()<.6 else [])
            if kind=='timber':
                b=lambda p,s,ww=.15:beam(m,q,p,s,ww,.03)
                for t in (.4,.7): b((L/2*t,z+rh*t),(L-L/2*t,z+rh*t))
                b((L/2,z+rh*.7),(L/2,z+rh-.2))
        gable_roof(m,-hw,hw,y,d,z,pitch,rk,'x',r.uniform(.4,.6),.12,r.uniform(.04,.1),rafters=bool(detail)); top=z+rh
        if w>5 and r.random()<.7:
            n=1 if w<7.4 else 2
            for k in range(n): dormer(m,-hw+w*(k+.5)/n,y+L*.17,z+L*.17*tp-.15,1.3,1.3,1.8,rk,'plaster')
    if kind!='poor' or r.random()<.5:
        for k in range(1 if r.random()<.65 else 2):
            cx=r.choice([-1,1])*hw*r.uniform(.25,.62) if axis=='y' else r.uniform(-.7,.7)*hw; cy=y+L*(r.uniform(.35,.8) if axis=='y' else r.uniform(.42,.7)); chimney(m,cx,cy,z-.2,top+r.uniform(.5,1.3),r.uniform(.7,1.),.62,c(['stoneB','stoneA','stoneD']),int(r.integers(0,3))); m.info.setdefault('chim',[]).append((cx,cy,top+1.2))
    if shop and rest>1.5 and r.random()<.7: m.info['awn']=1; awning(m,-hw+cu-sw/2-.25,-hw+cu+sw/2+.25,h0-.25,c(['cloth_linen','cloth_ochre','cloth_red','cloth_blue','cloth_green']))
    if shop and r.random()<.6: sign(m,-hw+(.35 if dside>0 else w-.35),h0-.25,c(['cloth_red','cloth_blue','cloth_ochre','gold']))
    # ---- three centuries of settlement: lean, bow and twist
    P=np.asarray(m.P,float); a,b,p1,p2=r.normal(0,.010 if stoneup else .016),r.normal(0,.008),r.uniform(0,6),r.uniform(0,6); zz=np.clip(P[:,2],0,None); k=.02 if stoneup else .045
    P[:,0]+=zz*a+k*np.sin(zz*.55+p1)*np.minimum(zz/3,1); P[:,1]+=zz*b*.6+k*.7*np.sin(P[:,0]*.6+p2)*np.minimum(zz/3,1); P[:,2]+=k*.9*np.sin(P[:,0]*.45+p2+P[:,1]*.3)*np.minimum(zz/3,1)
    m.P=list(P); m.info.update(w=w,d=d,h=top,kind=kind,cls=cls,floors=floors); return m
def catalogue(lite=False):
    """the building stock: list of (class, width, mesh)"""
    out=[]; s=100; W=[4.8,5.4,6.0,6.6,7.4,8.4]
    def add(cls,kind,w,fl,shop=False,**k):
        nonlocal s; s+=1; out.append((cls,w,house(s,kind,w*k.pop('sw',1.),k.pop('d',12.),fl,k.pop('c','mid'),shop,**k)))
    for i,w in enumerate(W):
        for rep in range(3): add('rich','timber',w,[4,3,4][rep],rep!=1,c='rich')
        add('rich','step' if w>5 else 'stone',w,3+(i%2),True,c='rich'); add('rich','stone',w,3,i%2==0,c='rich')
        for rep in range(3): add('mid','timber',w,[3,2,3][rep],rep==0)
        add('mid','plaster',w,3,i%2==0); add('mid','plaster',w,2); add('mid','stone',w,2+(i%2)); 
        add('back','plaster',w,2,d=8.,found=6.); add('back','timber',w,2,d=8.,found=6.); add('back','poor',w,1,d=8.,c='poor',found=6.)
        if i%2==0: add('out','poor',w,1,c='poor',d=9.); add('out','timber',w,2,c='poor',d=9.); add('out','plaster',w,1,c='poor',d=9.)
    for w,fl in((5.4,6),(6.0,5),(6.6,6)): add('tower','tower',w,fl,c='rich',d=w)
    return out
if __name__=='__main__':
    import time; t=time.time(); C=catalogue(); print(len(C),'variants',round(time.time()-t,1),'s; polys',sum(len(m.n) for *_,m in C),'max',max(len(m.n) for *_,m in C)); 
    from collections import Counter; print(Counter((c,m.info['kind']) for c,w,m in C))
