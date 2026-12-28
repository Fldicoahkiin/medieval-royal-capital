"""Life of the town: people, market, carts, boats, cranes, wells, laundry, ivy, smoke, birds and vegetation."""
import bpy,os,math,numpy as np
from geo import *
import bl,plan
from landmarks import statue,pinnacle,banner_pole,treadcrane
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def loft(m,rings,mat,n=14,fold=0.,freq=6,ph=0.,smooth=True,close=True):
    Q=[]
    if LOD[0]: n=min(n,9); fold=0.; rings=rings[::3]+[rings[-1]] if len(rings)>12 else rings
    for (cx,cy,z,rx,ry) in rings: Q.append([V(cx+rx*math.cos(a)*(1+fold*(max(0,1.25-z))*math.sin(a*freq+ph+z*1.5)),cy+ry*math.sin(a)*(1+fold*(max(0,1.25-z))*math.sin(a*freq+ph+z*1.5)),z) for a in np.linspace(0,2*math.pi,n,endpoint=False)])
    for a,b in zip(Q[:-1],Q[1:]):
        for i in range(n): j=(i+1)%n; m.poly([a[i],a[j],b[j],b[i]],mat,smooth=smooth)
    if close: m.poly(Q[-1],mat)
def tube(m,P,R,mat,n=12):
    if LOD[0]: n=5
    P=[np.asarray(p,float) for p in P]
    for p,q,r0,r1 in zip(P[:-1],P[1:],R[:-1],R[1:]):
        d=norm(q-p); x=norm(np.cross(d,V(.31,.9,.1))); y=np.cross(d,x); c=[(math.cos(a),math.sin(a)) for a in np.linspace(0,2*math.pi,n,endpoint=False)]
        for i in range(n): (a,b),(e,f)=c[i],c[(i+1)%n]; m.poly([p+(x*a+y*b)*r0,p+(x*e+y*f)*r0,q+(x*e+y*f)*r1,q+(x*a+y*b)*r1],mat,smooth=True)
def ell(m,c,r,mat,n=12,k=8,z0=-1.):
    if LOD[0]: k=4; n=min(n,10)
    with m.at(T(c,0,r)): m.lathe([(math.sqrt(max(0,1-z*z)),z) for z in np.sin(np.linspace(math.asin(z0),math.pi/2,k))],n,mat)
def person(seed,kind='man',pose='stand'):
    """standing/walking figure, faces -Y, feet at z=0"""
    m=Mesh(seed); r=m.r; m.zg=-3; C=['wool_brown','cloth_linen','wool_grey','wool_red','wool_blue','wool_green','wool_ochre','wool_dark']; c1,c2,c3=[C[i] for i in r.choice(8,3,replace=False,p=[.2,.12,.17,.1,.12,.11,.09,.09])]; m.sharp=1.25; st=.24 if pose=='walk' else .05; ph=r.uniform(0,6)
    long_=kind in('woman','monk','cloak'); c1='wool_grey' if (c1=='cloth_linen' and kind in('woman','cloak')) else c1; body='wool_brown' if kind=='monk' else 'cloth_royal' if kind=='guard' else c1; hem=.06 if long_ else r.uniform(.50,.68)
    if long_: R_=[(0,.02,hem,.30,.29),(0,.01,.4,.25,.23),(0,0,.8,.20,.17),(0,0,1.02,.155,.125),(0,0,1.22,.195,.135),(0,.01,1.37,.195,.105),(0,.01,1.45,.075,.07)]
    else: R_=[(0,0,hem,.245,.20),(0,0,.85,.195,.15),(0,0,1.0,.165,.125),(0,0,1.22,.205,.14),(0,.01,1.38,.205,.105),(0,.01,1.46,.075,.07)]
    R2=[]
    for a,b in zip(R_[:-1],R_[1:]): R2+=[tuple(np.asarray(a)*(1-t)+np.asarray(b)*t) for t in(0,.34,.67)]
    loft(m,R2+[R_[-1]],body,40,.11 if long_ else .08,int(r.integers(8,12)),ph); loft(m,[(0,0,.97,.176,.136),(0,0,1.02,.174,.134)],'leather',14)
    for s in(-1,1):
        y=-s*st; hip=V(s*.085,0,.82); kn=V(s*.095,y*.45-.03,.47); an=V(s*.10,y+(.05 if y>0 else 0),.09+(.05 if y>0 else 0))
        if not long_: tube(m,[hip,kn,an],[.085,.058,.042],c2 if kind!='guard' else 'wool_dark')
        loft(m,[(an[0],an[1]-.06,an[2]-.09,.048,.125),(an[0],an[1]-.05,an[2]-.04,.046,.11),(an[0],an[1]-.0,an[2]+.03,.042,.05)],'leather',8)
        sh=V(s*.20,.01,1.36)
        if pose=='carry': el,ha=V(s*.27,-.06,1.12),V(s*.13,-.28,1.08)
        elif pose=='point' and s>0: el,ha=V(.36,-.18,1.34),V(.44,-.42,1.42)
        elif kind=='guard' and s>0: el,ha=V(.30,-.08,1.13),V(.30,-.24,1.22)
        else: el,ha=V(s*(.27+r.uniform(-.02,.04)),.03-s*st*.25*-1,1.11),V(s*.24,-.10+s*st*.5,.90)
        tube(m,[sh,el,ha],[.066,.054,.040],body if kind!='woman' else c3); ell(m,ha+norm(ha-el)*.05,(.036,.036,.045),'skin',8,5)
    ell(m,(0,-.015,1.585),(.072,.088,.108),'skin',12,8); ell(m,(0,-.103,1.575),(.012,.02,.02),'skin',6,4)
    hat={'guard':'kettle','woman':'veil','monk':'hood','cloak':'hood'}.get(kind) or str(r.choice(['hood','straw','cap','hair','coif']))
    if hat=='hood': loft(m,[(0,.01,1.30,.245,.165),(0,.015,1.40,.18,.13),(0,.025,1.49,.10,.105),(0,.032,1.60,.094,.103),(0,.045,1.69,.075,.085),(0,.07,1.75,.03,.04)],'wool_brown' if kind=='monk' else c3,20)
    elif hat=='veil': loft(m,[(0,.03,1.36,.15,.13),(0,.03,1.5,.105,.10),(0,.022,1.62,.093,.100),(0,.02,1.70,.06,.07),(0,.02,1.725,.01,.01)],'cloth_linen' if r.random()<.45 else 'wool_grey' if r.random()<.5 else 'wool_brown',20)
    elif hat=='kettle':
        with m.at(T((0,0,0))): m.lathe([(.17,1.60),(.172,1.612),(.095,1.65),(.088,1.70),(.05,1.755),(0,1.77)],14,'iron'); m.lathe([(.155,1.34),(.10,1.44),(.092,1.52)],14,'iron')
    else:
        ell(m,(0,.018,1.61),(.080,.090,.105),{'coif':'cloth_linen','cap':c3}.get(hat,'leather'),12,6,-.25)
        if hat=='straw':
            with m.at(T((0,0,0))): m.lathe([(.22,1.655),(.225,1.665),(.09,1.69),(.075,1.76),(0,1.78)],14,'hay')
    if kind=='cloak' or (kind=='man' and r.random()<.25) or (kind=='guard' and r.random()<.4):
        c=c3 if kind!='guard' else 'cloth_royal'; n=26 if not LOD[0] else 7; q=lambda i,z,rx,ry:V(rx*math.cos(-.35+3.85*i/n)*(1+.07*(1.45-z)*math.sin(i*1.35+ph)),.03+ry*math.sin(-.35+3.85*i/n)*(1+.07*(1.45-z)*math.sin(i*1.35+ph)),z); L=[(.22,.33,.34),(.7,.29,.29),(1.1,.26,.22),(1.38,.225,.15),(1.45,.12,.10)]
        for (z0,a0,b0),(z1,a1,b1) in zip(L[:-1],L[1:]):
            for i in range(n): m.poly([q(i,z0,a0,b0),q(i+1,z0,a0,b0),q(i+1,z1,a1,b1),q(i,z1,a1,b1)],c,smooth=True)
    if kind=='guard':
        m.obox((.30,-.27,.02),(.30,-.27,2.25),.032,.032,'timber'); m.poly([V(.30,-.27,2.6),V(.27,-.27,2.25),V(.33,-.27,2.25)],'iron'); m.poly([V(.30,-.27,2.35),V(.30,-.46,2.38),V(.30,-.44,2.1),V(.30,-.27,2.15)],'iron'); m.poly([V(-.12,-.147,1.30),V(.12,-.147,1.30),V(0,-.15,1.08)][::-1],'cloth_linen')
    if pose=='carry':
        if r.random()<.5: loft(m,[(0,-.34,1.0,.16,.12),(0,-.34,1.10,.21,.15),(0,-.34,1.19,.19,.14)],'hay',12)
        else: m.box((-.2,-.48,1.0),(.2,-.2,1.24),'plank')
    if pose=='sack': tube(m,[(-.28,.12,1.5),(0,.14,1.52),(.3,.12,1.48)],[.12,.18,.10],'cloth_linen',10)
    P=np.asarray(m.P); k=r.uniform(.93,1.05); m.P=list(P*k); return m
def cart(seed=1,load='hay'):
    m=Mesh(seed); r=m.r; m.zg=-2
    for s in(-1,1):
        with m.at(T((s*.82,0,.68),math.pi/2,(1,1,1),math.pi/2)):
            q=[(.68*math.cos(a),.68*math.sin(a)) for a in np.linspace(0,2*math.pi,21)]
            for a,b in zip(q[:-1],q[1:]): m.obox((a[0],a[1],0),(b[0],b[1],0),.09,.08,'timber',up=(a[0],a[1],0)); m.obox((a[0]*1.07,a[1]*1.07,0),(b[0]*1.07,b[1]*1.07,0),.09,.015,'iron',up=(a[0],a[1],0),grain=False)
            for k in range(5): a=math.pi*k/5; m.obox((-.66*math.cos(a),-.66*math.sin(a),0),(.66*math.cos(a),.66*math.sin(a),0),.05,.05,'timber')
            m.lathe([(.0,-.16),(.10,-.16),(.12,0),(.10,.16),(0,.16)],10,'timber')
    m.obox((-.95,0,.68),(.95,0,.68),.09,.09,'timber'); m.box((-.66,-1.35,.80),(.66,1.35,.88),'plank',grain=(0,1,0))
    for s in(-1,1):
        m.obox((s*.55,-1.35,.76),(s*.42,-3.3,.62),.08,.08,'timber'); m.obox((s*.68,-1.35,1.32),(s*.74,1.35,1.32),.06,.06,'timber'); m.obox((s*.66,-1.35,1.05),(s*.70,1.35,1.05),.03,.13,'plank')
        for y in np.linspace(-1.3,1.3,6): m.obox((s*.64,y,.85),(s*.73,y,1.40),.05,.05,'timber')
    if load=='hay':
        haystack(m,r)
    elif load=='sacks':
        for i in range(7): x,y=(-.32 if i%2 else .32),-1.+.5*(i//2)+.1; sackat(m,x,y,.88,r)
    return m
def haystack(m,r):
    """pitched load of hay: a lumpy mound skinned with straw, bristling with loose stalks"""
    n,k=(30,9) if not LOD[0] else (12,5); ph=r.uniform(0,6,6); f=lambda a,t:1+.10*math.sin(3*a+ph[0]+t*4)+.07*math.sin(7*a+ph[1]-t*6)+.05*math.sin(13*a+ph[2]+t*9); P=lambda a,t:V(.92*math.cos(a)*f(a,t)*math.cos(t*1.45)**.62*(.78+.35*math.sin(t*2.6)),1.62*math.sin(a)*f(a,t)*math.cos(t*1.45)**.62*(.80+.30*math.sin(t*2.6)),.86+1.12*math.sin(t*1.5)**.9+.06*math.sin(5*a+ph[3]))
    for i in range(n):
        for q in range(k): a,b=2*math.pi*i/n,2*math.pi*(i+1)/n; t,u=q/k,(q+1)/k; m.poly([P(a,t),P(b,t),P(b,u),P(a,u)],'roof_thatch',smooth=True,uv=[(a*1.2,t*1.8),(b*1.2,t*1.8),(b*1.2,u*1.8),(a*1.2,u*1.8)])
    for i in range(2600 if not LOD[0] else 90):
        a,t=r.uniform(0,6.283),r.uniform(0,1.)**1.2; p=P(a,t); o=norm(p-V(0,0,1.1)); d=norm(o*r.uniform(.05,.5)+norm(np.cross(o,r.normal(0,1,3)))*1.+V(0,0,-.35)); l=r.uniform(.12,.34); w=norm(np.cross(d,o))*(.0045 if not LOD[0] else .014); b=p+o*r.uniform(-.01,.05); m.poly([b-w,b+w,b+d*l+w*.4,b+d*l-w*.4],'hay')
def crate(k):
    """plain nailed plank box (0), slatted poultry crate (1)"""
    m=Mesh(700+k); r=m.r; m.zg=-2; X,Y,Z=.40,.24,.36
    if k==0:
        for s in(-1,1):
            for i in range(3): z=.02+i*.115; m.box((-X,s*Y-.011,z),(X,s*Y+.011,z+.108),'roughwood',grain=(1,0,0),j=.003); m.box((s*X-.011,-Y,z),(s*X+.011,Y,z+.108),'roughwood',grain=(0,1,0),j=.003)
            for x in(-.30,.30): m.box((x-.035,s*(Y+.011)-.010,0),(x+.035,s*(Y+.011)+.012,Z),'plank',grain=(0,0,1))
        for i in range(4): y=-Y+i*.122; m.box((-X-.015,y,Z),(X+.015,y+.114,Z+.022),'roughwood',grain=(1,0,0),j=.004)
        for x in(-.30,.30): m.box((x-.035,-Y,Z+.022),(x+.035,Y,Z+.042),'plank',grain=(0,1,0))
    else:
        for x in(-X,X):
            for y in(-Y,Y): m.box((x-.018,y-.018,0),(x+.018,y+.018,Z),'timber')
        for z in(0,.16,Z-.03):
            for s in(-1,1): m.box((-X,s*Y-.012,z),(X,s*Y+.012,z+.035),'roughwood',grain=(1,0,0)); m.box((s*X-.012,-Y,z),(s*X+.012,Y,z+.035),'roughwood',grain=(0,1,0))
        for i in range(9): x=-X+.04+i*.09; [m.obox((x,s*Y,.02),(x,s*Y,Z-.02),.016,.016,'timber') for s in(-1,1)]; m.box((x-.03,-Y,Z),(x+.03,Y,Z+.014),'roughwood',grain=(0,1,0))
        m.box((-X+.03,-Y+.03,.03),(X-.03,Y-.03,.13),'hay')
    return m
def sackat(m,x,y,z,r):
    a=r.uniform(0,6)
    with m.at(T((x,y,z),a)): loft(m,[(0,0,0,.20,.17),(0,0,.12,.27,.23),(.01,0,.38,.25,.21),(.02,.01,.58,.15,.12),(.02,.01,.64,.06,.05),(.02,.01,.72,.11,.08)],'cloth_linen',12,.05,7,a)
def sacks(seed):
    m=Mesh(seed); m.zg=-2
    for i in range(int(m.r.integers(2,6))): sackat(m,m.r.normal(0,.35),m.r.normal(0,.22),0,m.r)
    return m
def stall(seed,w=2.6,cl='cloth_ochre'):
    m=Mesh(seed); r=m.r; m.zg=-2; d=1.7; c2='cloth_linen'
    for x in(-w/2,w/2):
        for y,h in((-d/2,2.15),(d/2,2.5)): m.obox((x,y,0),(x+r.uniform(-.03,.03),y,h),.08,.08,'timber')
    n=8; X=np.linspace(-w/2-.2,w/2+.2,n+1); sg=lambda i,t:.10*math.sin(math.pi*t)*(1 if i%2 else .6)
    for i in range(n):
        cc=cl if i%2 else c2
        for k in range(4):
            t0,t1=k/4,(k+1)/4; f=lambda ii,t:V(X[ii],-d/2-.35+(d+.5)*t,2.05+.55*t-sg(ii,t)); m.poly([f(i,t0),f(i+1,t0),f(i+1,t1),f(i,t1)],cc,smooth=True)
        q0,q1=V(X[i],-d/2-.35,2.05),V(X[i+1],-d/2-.35,2.05); m.poly([q0-V(0,0,.16),(q0+q1)/2-V(0,0,.30),q1-V(0,0,.16),q1,q0],cc)
    m.box((-w/2,-d/2+.05,.80),(w/2,d/2-.6,.87),'plank',grain=(1,0,0)); [m.box((x-.05,y-.05,0),(x+.05,y+.05,.8),'timber') for x in(-w/2+.15,w/2-.15) for y in(-d/2+.12,d/2-.68)]
    q=[V(x,-d/2+.03,z) for x,z in((-w/2,.06),(w/2,.06),(w/2,.82),(-w/2,.82))]; m.poly(q,cl if r.random()<.5 else c2)
    for i in range(int(w/.62)):
        x=-w/2+.33+i*.6; m.box((x-.26,-d/2+.12,.87),(x+.26,-d/2+.55,.89),'plank'); [m.box(a,b,'plank') for a,b in(((x-.27,-d/2+.10,.87),(x+.27,-d/2+.12,1.03)),((x-.27,-d/2+.55,.87),(x+.27,-d/2+.57,1.07)),((x-.27,-d/2+.12,.87),(x-.25,-d/2+.55,1.05)),((x+.25,-d/2+.12,.87),(x+.27,-d/2+.55,1.05)))]
    m.info=dict(crates=[(-w/2+.33+i*.6,-d/2+.335,.9) for i in range(int(w/.62))]); return m
def boat(seed,L=10.,B=2.5,mast=True,cargo=True):
    m=Mesh(seed); r=m.r; m.zg=-9; n=16; pr=[(0.,-.55),(.55,-.5),(.88,-.1),(1.,.45),(1.02,.85)]
    def q(i,k,s,ins=0.): t=i/n*2-1; w=B/2*(1-abs(t)**2.6)**.75; sh=.55*abs(t)**2.4; y,z=pr[k]; return V(t*L/2*(1+.05*k/4),s*max(0,(w*y-ins)),z*(.9 if k else 1)+sh*(.3+.7*k/4))
    for s in(-1,1):
        for i in range(n):
            for k in range(4):
                for ins in(0,.07):
                    p=[q(i,k,s,ins),q(i+1,k,s,ins),q(i+1,k+1,s,ins),q(i,k+1,s,ins)]
                    if np.linalg.norm(p[0]-p[1])>1e-4: m.poly(p if (s<0)==(ins==0) else p[::-1],'roughwood',grain=(1,0,0))
            a,b=q(i,4,s),q(i+1,4,s); m.obox(a,b,.13,.09,'timber')
    for x in np.linspace(-L*.32,L*.32,4): m.box((x-.12,-B*.42,.38),(x+.12,B*.42,.44),'plank',grain=(0,1,0))
    if mast:
        m.obox((L*.06,0,-.3),(L*.06,0,L*.72),.17,.17,'timber',taper=.5); y0=L*.62; m.obox((L*.06,-L*.24,y0),(L*.06,L*.24,y0+.3),.1,.1,'timber'); tube(m,[(L*.06-.1,-L*.23,y0-.12),(L*.06-.12,0,y0-.05),(L*.06-.1,L*.23,y0+.15)],[.10,.17,.10],'cloth_linen',8)
        for e in((-L*.48,0,.9),(L*.5,0,.95),(L*.0,B*.45,.8),(L*.0,-B*.45,.8)): m.obox((L*.06,0,L*.68),e,.02,.02,'cloth_linen',grain=False)
    if cargo:
        for i in range(5): sackat(m,-L*.12+r.normal(0,.7),r.normal(0,.35),.42,r)
    return m
def fountain():
    m=Mesh(3); m.zg=0; m.top=1.; a0=math.pi/8
    with m.at(T((0,0,0),a0)):
        m.lathe([(3.9,0),(3.9,.16),(3.5,.16),(3.5,.32),(3.15,.32)],8,'stairstone',smooth=False); m.lathe([(2.6,.3),(2.6,.42),(2.45,.5),(2.4,1.05),(2.6,1.15),(2.6,1.3),(2.3,1.3),(2.25,.7),(.5,.7)],8,'ashlar',smooth=False); m.lathe([(2.3,1.1),(0,1.1)],8,'water',smooth=False); m.top=9; m.lathe([(.62,.6),(.62,1.6),(.75,1.7),(.75,1.85),(.48,2.),(.48,3.4),(.7,3.6),(.7,3.8)],8,'ashlar',smooth=False)
        for k in range(8): a=k*math.pi/4; pinnacle(m,.62*math.cos(a),.62*math.sin(a),3.8,.2,1.1,gab=False); 
        for k in range(4): 
            a=k*math.pi/2+a0; b=V(.5*math.cos(a),.5*math.sin(a),2.35); m.obox(b,b+V(.55*math.cos(a),.55*math.sin(a),-.02),.05,.05,'iron',grain=False)
    for k in range(4): a=k*math.pi/2; statue(m,.62*math.cos(a),.62*math.sin(a),2.05,1.35)
    pinnacle(m,0,0,3.8,1.0,3.4,shaft=1.2); return m
def well(roof=True):
    m=Mesh(4); m.zg=0; m.top=1; m.lathe([(1.15,0),(1.15,.86),(1.25,.88),(1.25,1.02),(.85,1.02),(.85,.2)],16,'stoneA',smooth=False); m.lathe([(.86,.35),(0,.35)],12,'dark',smooth=False)
    for s in(-1,1): m.obox((s*1.05,0,0),(s*1.05,0,2.5),.16,.16,'timber'); m.obox((s*1.05,0,1.7),(s*.5,0,2.4),.09,.09,'timber')
    m.obox((-1.2,0,1.75),(1.35,0,1.75),.18,.18,'timber'); m.obox((0,0,1.7),(0,0,.95),.025,.025,'cloth_linen',up=(0,1,0)); gable_roof(m,-1.3,1.3,-.95,.95,2.45,math.radians(44),'shingle','x',.25,.2,.03); return m
def portcrane():
    m=Mesh(6); m.zg=0; m.top=11; w=3.2
    for f in(flat((-w,-w),(w,-w)),flat((w,-w),(w,w)),flat((w,w),(-w,w)),flat((-w,w),(-w,-w))): wall(m,f,0,2*w,-3,3.6,'stoneB',[op(w,0,2.2,2.7,'round','dark',.2,.4,sill=False)] if f(0,0)[1]<-w+.01 and f(1,0)[1]<-w+.01 else ()); wall(m,f,0,2*w,3.6,11,'roughwood'); [bar(m,f,(u,3.6),(u,11),.2,-.08,.02,'timber') for u in np.linspace(.1,2*w-.1,5)]; [bar(m,f,(0,z),(2*w,z),.2,-.07,.02,'timber') for z in(3.7,7.3,10.9)]; bar(m,f,(.2,3.8),(w,7.2),.16,-.06,.02,'timber'); bar(m,f,(2*w-.2,3.8),(w,7.2),.16,-.06,.02,'timber')
    m.box((-1.5,-w-3.4,8.),(1.5,-w+.2,11.),'roughwood',grain=(0,0,1)); m.obox((0,-w,7.8),(0,-w-5.6,11.6),.36,.4,'timber'); [m.obox((s*1.2,-w,5.2),(s*1.2,-w-3.1,8.),.2,.22,'timber') for s in(-1,1)]; m.obox((0,-w-5.4,11.4),(0,-w-5.4,2.4),.05,.05,'cloth_linen',up=(0,1,0)); m.lathe([(0,0)],4,'iron') if 0 else None
    with m.at(T((0,-w-5.4,1.4))): sackat(m,0,0,0,m.r)
    gable_roof(m,-w,w,-w-3.4,w,11,math.radians(52),'shingle','y',.35,.3,.05); return m
def ivy(seed,w,h):
    m=Mesh(seed); r=m.r; n=int(w*h*(85 if not LOD[0] else 26)); pts=[]; roots=r.uniform(-w*.4,w*.4,4)
    for i in range(n):
        k=r.integers(4); t=r.beta(1.2,1.9); x=roots[k]+math.sin(t*4+k)*.25*w+r.normal(0,.10*w*(.4+t)); z=t*h*(.75+.25*math.sin(x*3+k)); pts.append((x,z))
    for x,z in pts:
        s=r.uniform(.045,.085)*(1. if not LOD[0] else 1.7); a=r.uniform(-.9,.9)-math.pi/2; tl=r.uniform(.1,.7); d=-r.uniform(.02,.12); c,k=math.cos(a),math.sin(a); L=[(0,-.2),(.75,-.55),(.62,.1),(1.05,.35),(.3,.55),(0,1.3),(-.3,.55),(-1.05,.35),(-.62,.1),(-.75,-.55)]
        if LOD[0]: L=[(0,-.3),(.9,.2),(0,1.3),(-.9,.2)]
        m.poly([V(x+s*(p*k+q*c),d-abs(p)*s*.35-tl*s*q*.5,z+s*(-p*c+q*k)) for p,q in L],'ivy')
    return m
def rope(m,a,b,items,seed=0):
    r=np.random.default_rng(seed); a=np.asarray(a,float);b=np.asarray(b,float); L=np.linalg.norm(b-a); sag=L*.05; P=lambda t:a+(b-a)*t-V(0,0,sag*4*t*(1-t)); n=10
    for i in range(n): m.obox(P(i/n),P((i+1)/n),.015,.015,'cloth_linen',grain=False)
    d=norm(b-a); y=norm(np.cross(d,V(0,0,1)))
    if items=='laundry':
        t=.12
        while t<.88:
            w=r.uniform(.45,1.1)/L; h=r.uniform(.5,1.25); c=str(r.choice(['cloth_linen','cloth_linen','cloth_grey','cloth_ochre','cloth_blue','cloth_brown'])); k=4; f=lambda s,v:P(t+w*s)-V(0,0,h*v)+y*(.06*math.sin(s*9+v*3)*v)
            for i in range(k):
                for j in range(2): m.poly([f(i/k,(j+1)/2),f((i+1)/k,(j+1)/2),f((i+1)/k,j/2),f(i/k,j/2)],c,smooth=True)
            t+=w+r.uniform(.05,.4)/L
    else:
        k=int(L/.55)
        for i in range(k): t=(i+.5)/k; p=P(t); q=d*.19; m.poly([p-q,p+q,p-V(0,0,.42)+y*r.normal(0,.06)],['cloth_blue','cloth_linen','gold'][i%3])
def smoke(seed,h=16.):
    m=Mesh(seed); r=m.r; n=9; dr=r.uniform(.55,1.); 
    for th in(0.,math.pi/2):
        for i in range(n):
            q=[]
            for t,u in((i/n,0),(i/n,1),((i+1)/n,1),((i+1)/n,0)): w=.35+3.1*t**.8; x=h*dr*t**1.5; q.append((V(x+(u-.5)*2*w*math.cos(th)*.9,(u-.5)*2*w*math.sin(th)+.5*math.sin(t*5+seed),h*t),(u,t)))
            m.poly([a for a,_ in q],'smoke',uv=[b for _,b in q],smooth=True)
    return m
def bird(seed,flap):
    m=Mesh(seed); [m.poly([V(0,-.08,0),V(s*.20,-.02,flap*.16),V(s*.42,.10,flap*.10),V(s*.18,.10,flap*.12),V(0,.10,0)],'dark') for s in(-1,1)]; loft(m,[(0,0,-.03,.03,.16),(0,0,.0,.045,.19),(0,0,.03,.02,.12)],'dark',6); return m
def lamp():
    m=Mesh(8); m.obox((0,0,0),(0,-.62,.05),.035,.035,'iron',grain=False); m.obox((0,0,-.4),(0,-.45,.03),.025,.025,'iron',grain=False); m.box((-.11,-.73,-.42),(.11,-.51,-.38),'iron'); m.box((-.13,-.75,-.10),(.13,-.49,-.07),'iron'); [m.box((x-.01,y-.01,-.4),(x+.01,y+.01,-.08),'iron') for x in(-.1,.1) for y in(-.72,-.52)]; m.lathe([(0,0)],3,'iron') if 0 else None
    with m.at(T((0,-.62,-.36))): m.lathe([(.02,0),(.035,.06),(.0,.17)],6,'flame')
    return m
# ================================================================== placement
def lib():
    out={}
    for p in('trees','firs','small'):
        f=f'{ROOT}/build/lib_{p}.blend'
        with bpy.data.libraries.load(f,link=False) as (a,b): b.meshes=[n for n in a.meshes]
        for me in b.meshes: out[me.name]=me
    for i in bpy.data.images:
        if '//' in i.filepath: i.filepath=bpy.path.abspath(i.filepath)
    for mt in bpy.data.materials:                              # leaves: a little translucency and greener tone
        n=mt.name.lower()
        if mt.node_tree and any(k in n for k in('leaves','twig','shrub','grass','fern','weed','nettle','periwinkle','searsia')):
            for q in mt.node_tree.nodes:
                if q.type=='BSDF_PRINCIPLED': 
                    i=q.inputs['Base Color']
                    if i.links: 
                        h=mt.node_tree.nodes.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value=.515; h.inputs['Saturation'].default_value=.82; h.inputs['Value'].default_value=1.15; src=i.links[0].from_socket; mt.node_tree.links.new(src,h.inputs['Color']); mt.node_tree.links.new(h.outputs[0],i)
                    if 'leav' in n or 'twig' in n: q.inputs['Transmission Weight'].default_value=0.
    return out
def populate(M,C,rec,lots):
    r=np.random.default_rng(99); cp,cn=C['Props'],C['Nature']; L=lib(); O=[]; H=lambda x,y:float(plan.height(np.array([x]),np.array([y]),street=False)[0]); mk=lambda m,n:bl.to_mesh(m,n,M); cnt=[0]
    def put(me,x,y,z=None,a=0.,s=1.,col=cp,name=None): cnt[0]+=1; s=(s,s,s) if np.isscalar(s) else s; return bl.obj(me,name or f'{me.name}_{cnt[0]}',col,T((x,y,H(x,y)+.03 if z is None else z),a,s))
    from people import person as human
    P={k:[mk(human(1000+i*10+j,k,p),f'Person_{k}_{p}_{j}') for j in range(n) for p in ps] for i,(k,n,ps) in enumerate((('man',4,('stand','walk','carry','sack')),('woman',4,('stand','walk','carry')),('cloak',3,('stand','walk')),('monk',2,('stand','walk')),('guard',3,('stand',)),))}
    folk=P['man']*2+P['woman']*2+P['cloak']+P['monk']; pick=lambda q:q[int(r.integers(len(q)))]
    ST_=[(s:=stall(40+i,w,c),mk(s,f'Stall_{i}')) for i,(w,c) in enumerate(((2.6,'cloth_ochre'),(3.2,'cloth_red'),(2.6,'cloth_blue'),(3.2,'cloth_green'),(2.6,'cloth_grey')))]
    K=[mk(cart(1,'hay'),'Cart_hay'),mk(cart(2,'sacks'),'Cart_sacks'),mk(cart(3,'empty'),'Cart_empty')]; SK=[mk(sacks(i),f'Sacks_{i}') for i in range(4)]; barrels=[L['wine_barrel_01'],L['wooden_barrels_01_barrel01'],L['wooden_barrels_01_barrel02']]; crates=[mk(crate(0),'Crate_0'),mk(crate(1),'Crate_1')]; bask=[L['wicker_basket_01'],L['wicker_basket_02']]; food=[L['food_apple_01'],L['food_pears_asian_01_a'],L['yellow_onion']]
    bsc={'wine_barrel_01':1.}
    def cluster(x,y,a,rich=.5):
        """goods stacked against a house front; a = direction pointing away from the wall"""
        t=r.random(); u=V(-math.sin(a),math.cos(a)); n=int(r.integers(1,4)); z=H(x,y)+.03
        for i in range(n):
            q=np.array([x,y])+u*(i-(n-1)/2)*.82; me=pick(barrels if t<.45 else crates if t<.7 else SK if t<.85 else bask); put(me,q[0],q[1],z,r.uniform(0,6) if t<.45 or t>.85 else a+math.pi/2+r.normal(0,.15),1.35 if me in crates else 1.6 if me in bask else 1.)
    ring=[]                                                                  # ---- street furniture
    lam=mk(lamp(),'Lamp'); IV=[mk(ivy(60+i,w,h),f'Ivy_{i}') for i,(w,h) in enumerate(((2.6,5.5),(3.6,7.),(2.,4.),(5.,8.)))]
    for l in lots:
        if l['street']=='back': continue
        nv=np.array([math.sin(l['rot']),-math.cos(l['rot'])]); tv=np.array([math.cos(l['rot']),math.sin(l['rot'])]); f=np.array([l['x'],l['y']])
        if r.random()<.34: q=f+nv*r.uniform(.42,.6)+tv*r.choice([-1,1])*l['w']*r.uniform(.28,.40); cluster(q[0],q[1],math.atan2(nv[1],nv[0]))
        if r.random()<.22 and l['street'] in('market','high','vennel','steps_m','up_w','choir','sqA','sqB','sqC','sqD','quay_w','fmA'): q=f+nv*.10+tv*l['w']*r.choice([-.46,.46]); put(lam,q[0],q[1],l['z']+2.75,l['rot'],1.15)
        if r.random()<.05: q=f+nv*.03+tv*l['w']*r.uniform(-.3,.3); put(pick(IV),q[0],q[1],l['z']-.1,l['rot'],r.uniform(.7,1.),cn)
    dens={'market':.34,'high':.30,'bridge':.20,'gate_s':.3,'vennel':.14,'quay_w':.12,'quay_e':.10,'north':.14,'gate_n':.13,'choir':.13,'up_w':.10,'up_e':.09,'mid_w':.09,'mid_e':.08,'n_w':.07,'n_e':.07,'road_s':.07,'suburb':.05,'suburb_e':.04,'steps_m':.08,'steps_e':.07,'steps_w':.07}
    import views; eyes=np.array([v[0] for v in views.V_.values()])
    def clear(x,y,d=12.): return np.min(np.hypot(eyes[:,0]-x,eyes[:,1]-y))>d
    def walker(x,y,z,a,g=None): 
        if clear(x,y): put(pick(g or folk),x,y,z,a+math.pi/2)
    for k,dn in dens.items():
        s=plan.STREET[k]; p=s['p']; t=np.gradient(p[:,:2],axis=0); n=int(len(p)*dn)
        for i in r.integers(2,len(p)-2,n):
            a=math.atan2(t[i,1],t[i,0])+(math.pi if r.random()<.5 else 0); o=r.uniform(-.36,.36)*s['w']; nn=V(-t[i,1],t[i,0])/np.hypot(*t[i]); q=p[i,:2]+nn*o; walker(q[0],q[1],p[i,2]+(.02 if not s['stairs'] else .06),a+r.normal(0,.25))
            if r.random()<.35 and not s['stairs']: q=q+r.normal(0,.35,2)+norm(r.normal(0,1,2))*.55; walker(q[0],q[1],p[i,2]+.02,a+r.normal(0,.6))
    for k,i,o,j in(('market',52,1.9,0),('market',118,-2.,1),('quay_w',70,-1.2,1),('quay_e',60,1.2,0),('north',60,1.2,2),('road_s',70,.6,0),('bridge',78,-2.2,1),('gate_n',90,1.,0),('high',22,2.3,2),('road_s',128,-.4,2)):
        p=plan.STREET[k]['p']; i=min(i,len(p)-3); t=norm(p[i+1,:2]-p[i,:2]); q=p[i,:2]+V(-t[1],t[0])*o; put(K[j],q[0],q[1],p[i,2],math.atan2(t[1],t[0])+math.pi/2)
    def market(cx,cy,n,rad,poly,avoid):                                       # ---- open-air market
        spots=[]; tries=0
        while len(spots)<n and tries<900:
            tries+=1; a=r.uniform(0,2*math.pi); q=np.array([cx,cy])+np.array([math.cos(a),math.sin(a)])*rad*math.sqrt(r.random())
            if not poly.contains(plan.Point(*q)) or any(np.hypot(*(q-np.array(s[:2])))<4.4 for s in spots) or not clear(q[0],q[1],6) or avoid(q): continue
            th=round(r.random()*4)*math.pi/2+r.normal(0,.12)+.1; spots.append((q[0],q[1])); sm,me=ST_[int(r.integers(len(ST_)))]; z=H(*q)+.02; put(me,q[0],q[1],z,th); F=lambda v:np.array([q[0]+v[0]*math.cos(th)-v[1]*math.sin(th),q[1]+v[0]*math.sin(th)+v[1]*math.cos(th)])
            for c in sm.info['crates']:
                fd=pick(food)
                for i in range(16): e=F((c[0]+r.uniform(-.20,.20),c[1]+r.uniform(-.16,.16))); put(fd,e[0],e[1],z+c[2]+(.0 if i<11 else .07),r.uniform(0,6),r.uniform(.9,1.15)*(1.1 if fd is not food[2] else 1.3))
            e=F((r.uniform(-.6,.6),.55)); put(pick(P['man']+P['woman']),e[0],e[1],z,th)
            for i in range(int(r.integers(1,4))): e=F((r.uniform(-1.2,1.2),-1.55-r.uniform(0,.5))); walker(e[0],e[1],z,th+math.pi/2+r.normal(0,.4))
            e=F((sm.info['crates'][-1][0]+.9,.2)); cluster(e[0],e[1],th)
    mk_=plan.LineString(plan.STREET['market']['p'][:,:2]); gs=plan.LineString(plan.STREET['gate_s']['p'][:,:2]); av=lambda q:min(mk_.distance(plan.Point(*q)),gs.distance(plan.Point(*q)))<4.6
    market(42,-172,11,40,plan.FISH.buffer(-3.),av); fo=mk(fountain(),'Fountain'); put(fo,30,96); market(34,86,13,30,plan.SQUARE.buffer(-3.5),lambda q:np.hypot(q[0]-30,q[1]-96)<8 or abs(q[1]-86)<4.5 or mk_.distance(plan.Point(*q))<5)
    for i in range(46): q=np.array([r.uniform(2,58),r.uniform(54,124)]); (walker(q[0],q[1],None,r.uniform(0,6)) if plan.SQUARE.buffer(-2).contains(plan.Point(*q)) and np.hypot(q[0]-30,q[1]-96)>4.6 else None)
    G=P['guard']                                                              # ---- garrison
    for x,y,z,a in((36,-227,9.72,-math.pi/2),(43,-227.4,9.7,-math.pi/2),(-83,112.6,62.4,0),(-83,119.4,62.4,0),(-155,133.,67.1,0),(-155,139,67.1,0),(25.2,346,None,math.pi/2),(31.5,346,None,math.pi/2),(-172,118,74.1,.4),(-186,112,74.1,-.4),(-118,98,67.1,.6),(60.4,-309,None,2.),(46,-233,None,-1.4)): put(pick(G),x,y,z,a+math.pi/2)
    we=mk(well(),'Well'); put(we,-120,150,67.06,.4); put(we,-182,122,74.06,.2); put(we,284,244,48.06); put(we,-196+0,-60,None)
    for x,y in((-112,98),(-122,86),(-150,88),(-128,168),(-104,150)): put(pick(K),x,y,67.08,r.uniform(0,6)); cluster(x+2.4,y+1,r.uniform(0,6)); cluster(x-2,y-1.6,r.uniform(0,6))
    for i in range(26): x,y=r.uniform(-150,-98),r.uniform(80,176); (put(pick(folk+G*2),x,y,67.08,r.uniform(0,6)) if plan.Polygon(plan.CASTLE_OUT).buffer(-9).contains(plan.Point(x,y)) and not(-150<x<-136 and 128<y<144) else None)
    for i in range(16): x,y=r.uniform(-204,-166),r.uniform(112,148); put(pick(P['man']+P['cloak']+P['monk']+G),x,y,74.08,r.uniform(0,6))
    m=Mesh(501); m.zg=-9                                                       # ---- lines across the lanes, processional bunting
    OPEN=plan.unary_union([plan.SQUARE.buffer(2.),plan.FISH.buffer(2.)]); FR=[((l['x'],l['y']),l['w']*.5+1.3) for l in lots if l['street']!='back']
    def across(k,every,items,h):
        s=plan.STREET[k]; p=s['p']; t=np.gradient(p[:,:2],axis=0)
        for i in range(14,len(p)-10,every):
            i=int(i+r.integers(-3,4)); q=V(-t[i,1],t[i,0])/np.hypot(*t[i])*(s['w']/2+.3); z=p[i,2]+h+r.uniform(-.4,.6); z2=z+r.uniform(-.4,.4); sd_=int(r.integers(1e6)); ends=[p[i,:2]-q,p[i,:2]+q]
            if any(OPEN.contains(plan.Point(*e)) for e in ends) or not all(any(np.hypot(e[0]-f_[0],e[1]-f_[1])<w_ for f_,w_ in FR) for e in ends): continue      # a line needs a house at both ends
            rope(m,(*ends[0],z),(*ends[1],z2),items,sd_)
    [across(k,e,'laundry',5.4) for k,e in(('vennel',17),('steps_m',19),('up_w',26),('mid_w',24),('steps_e',22),('up_e',28),('n_w',33),('mid_e',30),('steps_w',19))]; [across(k,e,'flags',7.2) for k,e in(('high',9),('market',21))]; bl.obj(mk(m,'StreetLines'),'StreetLines',cp)
    # ---- river front
    BT=[mk(boat(70+i,l,b,ms),f'Boat_{i}') for i,(l,b,ms) in enumerate(((11,2.8,True),(8,2.1,False),(13.5,3.3,True),(6,1.6,False)))]; RV=plan.RIVER; tt=np.gradient(RV,axis=0); nn=np.stack([-tt[:,1],tt[:,0]],1); nn/=np.linalg.norm(nn,axis=1)[:,None]
    pm=Mesh(502); pm.zg=-1
    for x in(-262,-205,-168,-128,-92,-60,-18,92,128,176,232,284,330):
        i=int(np.argmin(np.abs(RV[:,0]-x)+(np.abs(RV[:,1])>400)*999)); o,n_=RV[i],nn[i]; th=math.atan2(n_[1],n_[0])-math.pi/2; Lp=r.uniform(9,13); a=o+n_*(plan.RHALF+.9); w=1.5
        with pm.at(T((a[0],a[1],0),th)):
            for y in np.arange(-Lp,.3,.27): j=r.normal(0,.012,2); pm.box((-w+j[0],y,2.12+j[1]),(w+j[0],y+.25,2.19+j[1]),'roughwood',grain=(1,0,0),skip='d')
            for y in np.arange(-Lp+.4,0.,2.7):
                for s in(-1,1): pm.obox((s*w*.93,y,-3.5),(s*w*.93+r.normal(0,.05),y,3.1 if r.random()<.6 else 2.1),.24,.24,'timber')
                pm.obox((-w,y,2.),(w,y,2.),.2,.2,'timber')
        for s in(-1,1):
            if r.random()<.8: b=a-n_*Lp*r.uniform(.45,.8)+V(-n_[1],n_[0])*s*-r.uniform(3.,3.6); put(BT[int(r.integers(4))],b[0],b[1],.02,th+math.pi/2+r.normal(0,.05)+(math.pi if r.random()<.5 else 0))
        q=a+n_*3.
        if r.random()<.8: walker(a[0]-n_[0]*5,a[1]-n_[1]*5,2.2,r.uniform(0,6))
        for k in(-2,-1,1,2): cluster(q[0]+n_[0]*r.uniform(0,2)+k*n_[1]*2.3,q[1]+n_[1]*r.uniform(0,2)-k*n_[0]*2.3,th)
    bl.obj(mk(pm,'Piers'),'Piers',cp); cr=mk(portcrane(),'TreadwheelCrane')
    for x in(-86,152): i=int(np.argmin(np.abs(RV[:,0]-x)+(np.abs(RV[:,1])>400)*999)); q=RV[i]+nn[i]*(plan.RHALF+5.6); put(cr,q[0],q[1],plan.QZ,math.atan2(nn[i][1],nn[i][0])-math.pi/2)
    for x,y,a in((-40,-296,.1),(150,-262,-.25),(205,-238,-.4),(-250,-172,2.4)): put(BT[int(r.integers(3))],x,y,.0,a)
    for x in np.arange(-335,340,5.2):                                          # dockers, porters and goods along the embankment
        i=int(np.argmin(np.abs(RV[:,0]-x)+(np.abs(RV[:,1])>400)*999)); 
        if abs(x-45)<9: continue
        d=r.uniform(3,11.5); q=RV[i]+nn[i]*(plan.RHALF+d); a=math.atan2(tt[i][1],tt[i][0])
        if r.random()<.62: walker(q[0],q[1],plan.QZ+.03,a+(math.pi if r.random()<.5 else 0)+r.normal(0,.5),P['man']*3+P['woman']+P['cloak'])
        if r.random()<.45: q=RV[i]+nn[i]*(plan.RHALF+r.choice([2.6,12.])); (cluster(q[0],q[1],a+math.pi/2) if clear(q[0],q[1],5) else None)
        if r.random()<.07: q=RV[i]+nn[i]*(plan.RHALF+7); (put(pick(K),q[0],q[1],plan.QZ+.02,a+r.normal(0,.4)+math.pi/2) if clear(q[0],q[1],9) else None)
    # ---- smoke and birds
    SM=[mk(smoke(80+i,h),f'Smoke_{i}') for i,h in enumerate((14.,19.,24.))]; ch=[(i,mt,c) for i,mt,inf in rec for c in inf.get('chim',[])[:1]]
    for j in r.permutation(len(ch))[:70]: i,mt,c=ch[j]; q=mt@np.array([c[0],c[1],c[2]+.2,1.]); s=put(pick(SM),q[0],q[1],q[2],r.normal(.45,.10),r.uniform(.7,1.1),name=f'Smoke_{j}'); s.visible_shadow=False; s.visible_diffuse=False
    BD=[mk(bird(i,f),f'Bird_{i}') for i,f in enumerate((1.,.35,-.5))]
    for cx,cy,cz,n in((-190,120,140,38),(110,60,112,30),(-20,-60,85,16),(20,-300,38,14)):
        for i in range(n): put(pick(BD),cx+r.normal(0,24),cy+r.normal(0,24),cz+r.normal(0,9),r.uniform(0,6),r.uniform(.9,1.5))
    vegetation(r,L,cn,put,H,lots,IV); indoors(mk,put,P,human)
def indoors(mk,put,P,human):
    """congregation, court and feast (its own random stream, so the streets stay as they are)"""
    r=np.random.default_rng(777); pick=lambda q:q[int(r.integers(len(q)))]; A=lambda k,p,n,s0:[mk(human(s0+i,k,p),f'Person_{k}_{p}_{s0+i}') for i in range(n)]
    kn=A('man','kneel',2,3000)+A('woman','kneel',3,3010); mk_=P['monk']; st=P['man'][:0]+[m for m in P['man']+P['woman']+P['cloak'] if '_stand' in m.name or '_walk' in m.name]; pr=A('monk','pray',2,3020)
    X,Y_,Z=62.,86.,46.                                                          # cathedral
    for i in range(10): put(pick(kn),X+66.2+r.uniform(0,2.2)-(i%3)*1.1,Y_+(i-4.5)*.95+r.normal(0,.12),Z+.02,-math.pi/2+math.pi+r.normal(0,.12))
    for i in range(9): s=(-1)**i; put(pick(mk_+pr),X+72.4+i*.95,Y_+s*(5.95-1.45),Z+.34,(0 if s>0 else math.pi)+r.normal(0,.1))
    for i in range(22):
        x,y=X+r.uniform(17,60),Y_+(r.uniform(-3.8,3.8) if r.random()<.55 else r.choice([-1,1])*r.uniform(8.6,11.6)); 
        if math.hypot(x-(X+13+6.8*1.3),y-(Y_+3.6))<2.2 or abs((x-X-13+3.4)%6.8-3.4)<1.6 and 4.4<abs(y-Y_)<8.4: continue
        put(pick(st),x,y,Z+.02,r.choice([math.pi/2,math.pi/2,-math.pi/2])+r.normal(0,.5))
    put(pick(pr),X+87.2,Y_+.3,Z+.82,math.pi/2)
    for s in(-1,1): put(pick(P['guard']),X+4.2,Y_+s*2.9,Z+.02,-math.pi/2+r.normal(0,.05))
    hx,hy,hz=-207.,93.,74.; ym=7.25; x0=7.2; x1=40.8                               # great hall
    seat=A('man','sit',3,3100)+A('woman','sit',3,3110)+A('lord','sit',5,3120)
    for s in(-1,1):
        for q in(-1,1):
            x=x0+9.6
            while x<x1-8.7:
                if r.random()<.74: put(pick(seat),hx+x,hy+ym+s*2.55+q*.98,hz+.07,(0 if q>0 else math.pi)+r.normal(0,.12))
                x+=r.uniform(.68,.92)
    put(mk(human(3201,'king','sit'),'Person_king'),hx+x0+1.72,hy+ym,hz+.56+.26,math.pi/2)
    for s in(-1,1): put(pick(P['guard']),hx+x0+6.9,hy+ym+s*3.6,hz+.07,math.pi/2); put(pick(P['guard']),hx+x0+.9,hy+ym+s*3.3,hz+.56,math.pi/2); put(pick(P['guard']),hx+x1-6.4,hy+ym+s*1.7,hz+.07,math.pi/2)
    sv=[m for m in P['man']+P['woman'] if '_carry' in m.name]; lo=A('lord','stand',3,3130)
    for x,y,a in((19.,ym+4.6,-math.pi/2),(24.5,ym-4.7,math.pi/2),(29.,ym+4.7,math.pi/2),(33.6,ym+.2,-math.pi/2)): put(pick(sv),hx+x,hy+y,hz+.07,a+r.normal(0,.2))
    for x,y,a in((14.6,ym-1.1,-math.pi/2),(14.9,ym+1.15,-math.pi/2),(11.4,ym-4.5,2.2),(12.2,ym+4.9,.5)): put(pick(lo),hx+x,hy+y,hz+.07,a+r.normal(0,.25))
    cx,cy=-196.,157.                                                             # royal chapel
    for x,y in((19.6,-.9),(19.8,.8),(18.2,2.0)): put(pick(kn),cx+x,cy+y,74.06,math.pi/2+r.normal(0,.1))
    put(pick(pr),cx+24.2,cy+1.2,74.22,math.pi/2)
def vegetation(r,L,cn,put,H,lots,IV):
    from scipy.spatial import cKDTree; near=[L[k] for k in('tree_small_02_near','island_tree_01_near','island_tree_02_near')]; far=[L[k] for k in('tree_small_02_far','island_tree_01_far','island_tree_02_far')]; firs=[L['fir_tree_01_near'],L['fir_tree_01_far']]; sh=[L[k] for k in L if k.startswith('shrub_02')]; tall=[L[k] for k in('searsia_lucida_c','searsia_lucida_d','searsia_lucida_b')]; gr=[L[k] for k in L if k.startswith('grass_medium_02')]; fern=[L[k] for k in L if k.startswith('fern_02')]; rock=[L['boulder_01'],L['rock_moss_set_01_rock03']]
    pick=lambda q:q[int(r.integers(len(q)))]; hp=np.array([(l['x']-math.sin(l['rot'])*-0+(-math.sin(l['rot']))*l['d']/2,l['y']+math.cos(l['rot'])*l['d']/2) for l in lots]); kd=cKDTree(hp); land=plan.unary_union(plan.LAND) if hasattr(plan,'unary_union') else None; P=plan.Point
    # gardens and courts inside the walls
    n=0
    for _ in range(6000):
        x,y=r.uniform(-385,425),r.uniform(-235,335)
        if not plan.CITY.buffer(-5).contains(P(x,y)) or plan.street_near(x,y)[0]<2.6 or kd.query((x,y))[0]<5.6 or any(q.contains(P(x,y)) for q in plan.LAND): continue
        t=r.random(); me,s=(pick(near),r.uniform(1.1,1.9)) if t<.45 else (pick(sh),r.uniform(1.,1.6)) if t<.75 else (pick(tall),r.uniform(1.,1.5)); put(me,x,y,H(x,y)-.1,r.uniform(0,6),s,cn); n+=1
        if n>420: break
    # crag: shrubs and ferns clinging to ledges
    ring=plan.Polygon(plan.CASTLE_OUT).buffer(30).difference(plan.Polygon(plan.CASTLE_OUT).buffer(4)); b=ring.bounds; n=0
    for _ in range(5000):
        x,y=r.uniform(b[0],b[2]),r.uniform(b[1],b[3])
        if ring.contains(P(x,y)) and plan.street_near(x,y)[0]>1.5 and kd.query((x,y))[0]>6: me=pick(sh+tall); put(me,x,y,H(x,y)-.25,r.uniform(0,6),r.uniform(.7,1.6),cn); n+=1
        if n>330: break
    # river banks, orchards, hedgerows and woods beyond the walls
    eye=np.array([14.,-440.]); tgt=np.array([-10.,60.]); d=(tgt-eye)/np.linalg.norm(tgt-eye)
    def blocks(x,y): v=np.array([x,y])-eye; a=v@d; c=abs(v[0]*d[1]-v[1]*d[0]); return -4<a<175 and c<18+a*.75
    cand=np.stack([r.uniform(-620,620,9000),r.uniform(-620,620,9000)],1); sd=plan.river_sd(cand[:,0],cand[:,1]); ns=plan.street_near(cand[:,0],cand[:,1]); hd=kd.query(cand)[0]; cl=plan._fbm(cand[:,0],cand[:,1],33,3,1/170.); n=0
    for (x,y),s,q,h_,c in zip(cand,sd,ns,hd,cl):
        if plan.CITY.buffer(9).contains(P(x,y)) or abs(s)<plan.RHALF+3 or q<3 or h_<7: continue
        bank=abs(s)<plan.RHALF+16
        if blocks(x,y) or not(bank and r.random()<.55 or c>.42): continue
        if bank and s>0 and abs(x)<390: continue
        g=near if math.hypot(x,y+100)<430 else far; me=pick(g) if r.random()<.86 else firs[0 if g is near else 1]; put(me,x,y,H(x,y)-.15,r.uniform(0,6),r.uniform(1.6,3.) if me not in firs else r.uniform(.7,1.15),cn); n+=1
        if n>900: break
    from build import wide_height; q=r.uniform(-2600,2600,(60000,2)); q=q[np.max(np.abs(q),axis=1)>610]; c=plan._fbm(q[:,0],q[:,1],33,4,1/420.); sd=np.abs(plan.river_sd(q[:,0],q[:,1])); k=(c>.30)&(sd>60)|(c>-.2)&(r.random(len(q))<.05)&(sd>40); q=q[k][:15000]; z=wide_height(q[:,0],q[:,1])
    for (x,y),zz in zip(q,z): me=pick(far) if r.random()<.6 else firs[1]; put(me,x,y,zz-.4,r.uniform(0,6),r.uniform(2.1,3.6) if me is not firs[1] else r.uniform(.8,1.4),cn)
    # villages and wayside chapels on the plain
    vs=[me for me in bpy.data.meshes if me.name.startswith('House_out')]
    if vs:
        for cx,cy,n_ in((-560,520,16),(620,520,20),(-900,-420,18),(820,-520,16),(300,1050,22),(-420,1250,18),(1500,900,18),(-1500,800,16),(-300,-900,14),(520,-880,14)):
            a0=r.uniform(0,3.1)
            for i in range(n_):
                t=(i//2-n_/4)*13.5+r.normal(0,2); s_=(-1)**i*r.uniform(9,13); x,y=cx+t*math.cos(a0)-s_*math.sin(a0),cy+t*math.sin(a0)+s_*math.cos(a0)
                if abs(plan.river_sd(np.array([x]),np.array([y]))[0])<48: continue
                z=float(wide_height(np.array([x]),np.array([y]))[0]); o=bl.obj(vs[int(r.integers(len(vs)))],f'Village_{cx}_{i}',cn,T((x,y,z+.2),a0+(0 if s_<0 else math.pi)+r.normal(0,.1),(1.1,1.1,1.1)),(.75,.68,.55))
    # grass, ferns and stones where the walker actually passes
    def turf(seed):                                                          # one metre of dense, uneven sward
        q=np.random.default_rng(seed); src=[gr[i] for i in range(len(gr))]; import bmesh; bm=bmesh.new(); from mathutils import Matrix
        for _ in range(58): me=src[int(q.integers(len(src)))].copy(); k=q.uniform(.55,1.35); me.transform(Matrix.Translation((q.uniform(-.62,.62),q.uniform(-.62,.62),-.015))@Matrix.Rotation(q.uniform(0,6.28),4,'Z')@Matrix.Diagonal((k,k,k*q.uniform(.6,1.),1))); bm.from_mesh(me); bpy.data.meshes.remove(me)
        o=bpy.data.meshes.new(f'Turf_{seed}'); bm.to_mesh(o); bm.free(); o.materials.append(gr[0].materials[0]); return o
    TF=[turf(i) for i in range(4)]
    def sward(cx,cy,R,step=.86):
        g=np.arange(-R,R,step); X,Y=np.meshgrid(g,g); X=X.ravel()+r.normal(0,.2,X.size)+cx; Y=Y.ravel()+r.normal(0,.2,Y.size)+cy; k=(np.hypot(X-cx,Y-cy)<R); X,Y=X[k],Y[k]; z=plan.height(X,Y); ns=plan.street_near(X,Y)
        for a_,b_,c_,s in zip(X,Y,z,ns):
            if s>.5: put(TF[int(r.integers(4))],a_,b_,c_-.02,r.uniform(0,6),(1,1,r.uniform(.6,1.25)),cn)
    sward(14,-436,17.); put(near[0],22.5,-428.2,H(22.5,-428.2)-.1,1.2,1.75,cn); put(sh[2],8.4,-430.5,H(8.4,-430.5)-.1,2.,1.1,cn)
    for x_,y_,s_ in((-70,-334,2.2),(-104,-322,1.8),(-22,-326,1.5),(104,-326,1.7),(128,-318,2.1),(-150,-300,2.3),(-176,-286,1.9)): put(pick(near),x_,y_,H(x_,y_)-.1,r.uniform(0,6),s_,cn)
    def meadow(cx,cy,R,n,rule):
        x=cx+R*np.sqrt(r.random(n))*np.cos(a:=r.uniform(0,6.283,n)); y=cy+np.hypot(x-cx,0)*0+R*np.sqrt(r.random(n))*np.sin(a); z=plan.height(x,y); ns=plan.street_near(x,y); hd=kd.query(np.stack([x,y],1))[0]
        for a_,b_,c_,s,h_ in zip(x,y,z,ns,hd):
            if s>rule and h_>6.5 and c_>1.2 and not plan.SQUARE.contains(P(a_,b_)): t=r.random(); me,sc=(pick(gr),r.uniform(1.3,2.6)) if t<.955 else (pick(fern),r.uniform(.7,1.3)) if t<.985 else (rock[0],r.uniform(.25,.7)); put(me,a_,b_,c_-.03,r.uniform(0,6),sc,cn)
    meadow(14,-436,34,5200,.2); meadow(40,-345,34,1500,.4); meadow(20,-216,40,900,.8); meadow(-160,40,60,1100,1.); meadow(-300,-90,50,700,1.)
    # ivy on old walls
    ring=np.array(plan.CITY.exterior.coords); ls=plan.LineString(ring if plan.CITY.exterior.is_ccw else ring[::-1])
    for t in r.uniform(0,ls.length,44):
        a,b=np.array(ls.interpolate(t).coords[0]),np.array(ls.interpolate((t+1.)%ls.length).coords[0]); e=norm(b-a); o=V(e[1],-e[0]); q=a+o*.12
        if np.hypot(*(q-np.array(plan.SGATE)))<16: continue
        put(pick(IV),q[0],q[1],H(q[0]+o[0]*2,q[1]+o[1]*2)-.2,math.atan2(e[1],e[0]),r.uniform(.9,1.5),cn)
