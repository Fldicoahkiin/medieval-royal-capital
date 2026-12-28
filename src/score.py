"""Music and sound for the long cut, synthesised and laid to its cuts.  score.py out_music.wav out_ambience.wav"""
import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,film; import film_audio as A; from film_audio import SR,bp,lp,env,pan,reverb,wet,NOTE,bell,sing,pluck,murmur,steps,chirps,wind,river; from scipy.io import wavfile
import longcut; EV=longcut.timeline(); DUR=EV[-1]['t1']; NT=int(DUR*SR); R=np.random.default_rng(1348); at={}
for e in EV: at.setdefault(e['shot'][0] if not e.get('hook') else 'hook'+str(e['k']),(e['t0'],e['t1']))
mus,amb=np.zeros((NT+SR*8,2)),np.zeros((NT+SR*8,2))
def put(o,x,t,g=1.): x=x if x.ndim==2 else np.repeat(x[:,None],2,1); i=int(max(t,0)*SR); n=min(len(x),len(o)-i); o[i:i+n]+=x[:n]*g
hall=reverb(3.2,4200,21); big=reverb(4.6,3000,22); room=reverb(1.2,4000,23)
def drum(f=58,sec=1.6,hard=1.): n=int(sec*SR); t=np.arange(n)/SR; x=np.sin(2*math.pi*np.cumsum(f*(1+1.1*np.exp(-t/.030)))/SR)*np.exp(-t/.38)+.35*np.sin(2*math.pi*f*1.59*t)*np.exp(-t/.16)+hard*.5*bp(R.normal(0,1,n),180,2400,1)*np.exp(-t/.022); return np.tanh(x*1.4)
def tick(sec=.12): n=int(sec*SR); return bp(R.normal(0,1,n),1800,7000,1)*np.exp(-np.arange(n)/SR/.018)
def strings(chord,sec,bright=1.,att=1.2,rel=1.6,trem=0.):
    n=int(sec*SR); y=np.zeros((n,2)); t=np.arange(n)/SR
    for m in chord:
        for v in range(6): f=NOTE(m)*(1+R.normal(0,.0019)); vb=1+.0022*np.sin(2*math.pi*R.uniform(4.8,5.8)*t+R.uniform(0,6)); x=lp(2*((np.cumsum(f*vb)/SR+R.random())%1)-1,min(NOTE(m)*(2.4+3.2*bright),9000),2); x*=1-trem*(.5+.5*np.sin(2*math.pi*(BEAT_*4)*t)); y+=pan(x,R.uniform(-.8,.8))/6
    return y/max(1,len(chord))**.75*env(n,min(att,sec*.45),min(rel,sec*.45))[:,None]
def riser(sec): n=int(sec*SR); t=np.arange(n)/n; x=np.zeros(n); w=R.normal(0,1,n); a=bp(w,300,1200,1); b=bp(w,1500,7000,1); return (a*(1-t)+b*t)*t**2.6
BPM=88.; B=60/BPM; BEAT_=1/B
P={'Dm':(50,57,62,65),'Bb':(46,53,58,62,65),'F':(41,53,57,60,65),'C':(48,55,60,64),'Gm':(43,55,58,62),'Am':(45,52,57,60),'D5':(38,45,50,57)}
def march(t0,t1,seq,g=1.,dr=1.,arp=0.,bright=1.):
    """four-beat bars from t0 to t1: strings on the chords, a frame drum, and an optional lute figure"""
    t=t0; k=0
    while t<t1-.2:
        c=P[seq[k%len(seq)]]; L=min(4*B,t1-t); put(mus,wet(strings(c,L+1.3,bright,.35,1.3),hall,.3),t,.50*g); put(mus,wet(strings((c[0]-12,),L+.9,.35,.15,.9),room,.1),t,.62*g)
        for b,v in ((0,1.),(1.5,.45),(2,.75),(3,.40),(3.5,.5)):
            if dr and t+b*B<t1-.1: put(mus,wet(pan(drum(56 if b in(0,2) else 74,1.2),.0 if b in(0,2) else .25),hall,.28),t+b*B,v*.62*dr*g)
        if arp:
            q=[c[1],c[2],c[-1],c[2]+0,c[-1]+0,c[2],c[1]+12 if len(c)<5 else c[3],c[2]]
            for i,m in enumerate(q):
                if t+i*B/2<t1-.1: put(mus,wet(pan(pluck(m+12,1.8),(-1)**i*.35),hall,.35),t+i*B/2,.34*arp*g)
        t+=4*B; k+=1
if __name__=='__main__':
    T=lambda q:at[q]; v0,v1=T('V'); y0,_=T('Y'); w0,w1=T('W'); d0=T('a')[0]; z1=T('Z')[1]; a0=T('A')[0]; e0,e1=T('E'); g0=T('G')[0]; f0,f1=T('F'); i0=T('I')[0]; r1=T('R')[1]; o0=T('O')[0]; x0,x1=T('X'); j0,j1=T('J')
    # opening cuts: one hit each, then a breath into the dark
    for k in range(9):
        if f'hook{k}' in at: put(mus,wet(drum(50,2.2)[:,None]*np.ones(2),big,.4),at[f'hook{k}'][0],.95); put(mus,wet(strings(P[('Dm','Bb','F','C','Dm','Gm')[k%6]],1.9,1.4,.03,1.1),hall,.35),at[f'hook{k}'][0],.55)
    put(mus,wet(drum(41,3.)[:,None]*np.ones(2),big,.5),v0,.9); put(mus,wet(bell(146.8,8.)[:,None]*np.ones(2),big,.5),v0+.05,.16)
    # the city builds itself: a pulse that gains a voice with every layer
    B0=film_t=v0; marks=[0,2.2,4.6,8.3,12.9,15.3]; n=int((v1-v0)*SR); t=v0
    k=0
    while t<v0+15.2:
        s=t-v0; put(mus,wet(pan(tick(),(-1)**k*.5),room,.3),t,.05+.010*s); 
        if s>2.2 and k%2==0: put(mus,wet(pan(pluck((50,57,62,57)[k//2%4]+(12 if s>8.3 else 0),1.6),-.3),hall,.4),t,.26)
        if s>4.6 and k%4==0: put(mus,wet(pan(drum(60,1.1),.1),hall,.25),t,.38+.02*s)
        t+=B/2; k+=1
    put(mus,wet(strings((38,45),15.6,.3,3.,1.),hall,.2),v0,.55); put(mus,wet(strings((50,57,62),11.2,.6,3.,1.),hall,.3),v0+4.4,.40); put(mus,wet(strings((62,65,69),7.4,1.,3.2,.6,.35),hall,.3),v0+8.3,.42); put(mus,riser(2.6),v0+12.75,.30)
    for m in marks[1:5]: put(mus,wet(drum(46,2.)[:,None]*np.ones(2),big,.4),v0+m,.60)
    put(mus,wet(drum(40,3.5)[:,None]*np.ones(2),big,.5),v0+15.3,1.15); put(mus,wet(sing([(62,2.3),(65,2.4)],10),big,.6),v0+15.3,1.5); put(mus,wet(strings(P['F'],2.6,1.5,.05,.8),hall,.35),v0+15.3,.8); put(mus,wet(strings(P['C'],2.9,1.5,.2,1.2),hall,.35),v0+17.8,.8)
    march(y0,w0,('Dm','C'),.80,.8,.9); march(w0,w1,('Bb','F','C','Dm'),.72,.35,.7,.8); put(mus,wet(sing([(57,1.6),(60,1.6),(62,1.6),(65,2.2)],8),big,.65),w0+1.6,.9); march(d0,z1,('Gm','Dm','Bb','C'),.85,1.,1.)
    march(a0,e0,('Dm','Bb','F','C','Dm','Gm','Bb','C'),1.,1.,.6,1.2)
    # inside the cathedral the drums stop
    A_=[(50,.9),(53,.6),(52,.6),(50,.7),(57,.9),(58,.6),(57,.6),(55,.6),(53,.7),(55,.6),(57,1.4),(60,.8),(58,.6),(57,.6),(55,.7),(53,.7),(52,.7),(50,2.2)]; nave=reverb(5.2,3600,7); put(mus,wet(sing(A_,11),nave,.62),e0-.2,1.9); put(mus,wet(sing([(38,14.6)],6),nave,.7),e0-.2,.85); put(mus,wet(strings((38,45,50),g0-e0+.6,.35,1.5,1.5),nave,.3),e0,.40)
    march(g0,f0,('Dm','C'),.9,.9,.3); put(mus,wet(sing([(62,.9),(64,.7),(65,.8),(67,.7),(69,2.0)],8),big,.6),f0-.1,1.4); put(mus,wet(strings(P['F'],f1-f0+.8,.9,.4,1.),hall,.35),f0,.55)
    x=i0; tune=((62,.36),(65,.18),(69,.36),(67,.18),(65,.36),(64,.18),(62,.54),(57,.36),(60,.18),(62,.36),(64,.18),(65,.36),(64,.18),(62,.54),(65,.36),(67,.18),(69,.36),(72,.18),(70,.36),(69,.18),(67,.36),(65,.18),(64,.54),(62,.9))
    while x<r1-.3:
        for m,d in tune:
            if x>r1-.3: break
            put(mus,wet(pan(pluck(m),-.2),hall,.3),x,.42)
            if d>.5: put(mus,wet(pan(pluck(50 if m%12 in(2,9,5) else 48,3.),-.2),hall,.3),x,.36); put(mus,wet(pan(drum(80,.6,.6),.2),room,.2),x,.22)
            x+=d
    march(o0,x0,('Bb','F','C','Dm'),.95,1.,.4,1.2)
    # evening, then the last climb
    put(mus,wet(strings((50,57,62,65),(x1-x0)*.55,.7,1.,1.4),hall,.35),x0,.60); put(mus,wet(strings((46,53,58,62),(x1-x0)*.62,.5,1.4,1.4),hall,.35),x0+(x1-x0)*.45,.60)
    for i in range(int((x1-x0)/(B))): put(mus,wet(pan(pluck((62,69,74,69,65,70,74,70)[i%8],2.6),(-1)**i*.3),big,.5),x0+.4+i*B,.24)
    for t in (x0+.62*(x1-x0),x0+.62*(x1-x0)+3.3): put(mus,wet(bell(174.6),big,.55) if False else wet(pan(bell(174.6),.1),big,.55),t,.30)
    put(mus,riser(1.8),j0-1.8,.30); march(j0,j0+4*B*2,('Bb','F'),1.1,1.2,.5,1.5); q=j0+8*B; put(mus,wet(drum(40,3.5)[:,None]*np.ones(2),big,.5),q,1.1); put(mus,wet(strings(P['Dm'],max(2.,j1-q+1.5),1.3,.1,3.),big,.4),q,.95); put(mus,wet(sing([(50,1.3),(53,1.2),(57,max(2.,j1-q-1.))],12),big,.62),j0+.2,1.6); put(mus,wet(pan(bell(146.8),0),big,.5),q,.30)
    # ---- what the places sound like
    def span(q,f,g,a=.35,r=.45): s,e=T(q); n=int((e-s+a)*SR); put(amb,f(n)*env(n,a,r)[:,None],max(0,s-a*.4),g)
    st=reverb(.7,3800,2)
    for q in 'ABNKSDGHOPJ': span(q,wind,.34 if q in 'AOPJ' else .18)
    for q,g in (('A',.04),('B',.09),('N',.11),('K',.09),('P',.05)): span(q,river,g)
    for q in 'ABNKSDOJ': span(q,chirps,.055)
    for q,g,v in (('C',.9,30),('S',.6,20),('D',.42,18),('G',.45,14),('L',.22,8),('M',.18,6)): span(q,lambda n:wet(murmur(n,v),st,.45)[:n],g)
    for q,g in (('C',.24),('G',.24),('L',.24),('M',.26),('B',.16),('D',.12),('K',.14),('N',.14),('H',.14)): span(q,lambda n:wet(steps(n,5),st,.35)[:n],g)
    for q in 'EQT': span(q,lambda n:wet(steps(n,2,.4),nave,.75)[:n],.26)
    for q in 'IR': span(q,lambda n:wet(murmur(n,44),reverb(1.5,2600,11),.5)[:n],.75)
    for q,t,g in (('D',.5,.30),('X',4.4,.22)): put(amb,wet(pan(bell(174.6),.1),reverb(3.,2600,10),.45),T(q)[0]+t,g)
    def master(y,peak,name,tgt):
        y=y[:NT]; y=np.stack([y[:,i]-lp(y[:,i],28,1) for i in(0,1)],1); w=int(.4*SR); rms=np.sqrt(np.convolve((y**2).mean(1),np.ones(w)/w,'same')+1e-9); ref=np.percentile(rms,80); y=y/ref*10**(tgt/20); y=np.tanh(y*1.1)/1.1*peak; y*=env(NT,.05,2.2)[:,None]; wavfile.write(name,SR,(np.clip(y,-1,1)*32767).astype(np.int16)); print(name,'peak %.2f rms %.1f dB'%(np.abs(y).max(),20*math.log10(np.sqrt((y**2).mean()))))
    a=amb[:NT]/np.sqrt((amb[:NT]**2).mean()+1e-9); m=mus[:NT]/np.sqrt((mus[:NT]**2).mean()+1e-9); master(np.r_[m+a*.30,np.zeros((1,2))],.92,sys.argv[1],-14.5); master(np.r_[a,np.zeros((1,2))],.9,sys.argv[2],-20)
