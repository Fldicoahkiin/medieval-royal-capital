"""The film's sound, synthesised from scratch: wind, river, birds, market murmur, footsteps, bells, plainchant, a lute in the hall."""
import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from scipy.signal import butter,sosfilt,fftconvolve; from scipy.io import wavfile
import film; SR=48000; R=np.random.default_rng(1348); ORDER=film.ORDER
T0={}; t=0.
for n in ORDER: k=next(q for q in film.SHOTS if q[0]==n); T0[n]=(t,t+film.SHOTS[k][0]); t+=film.SHOTS[k][0]
DUR=t; NT=int(DUR*SR); out=np.zeros((NT+SR*8,2))
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def env(n,a,r): e=np.ones(n); a,r=min(int(a*SR),n//2),min(int(r*SR),n//2); e[:a]=np.sin(np.linspace(0,math.pi/2,a))**2; e[n-r:]=np.cos(np.linspace(0,math.pi/2,r))**2; return e
def pan(x,p): a=(p+1)*math.pi/4; return np.stack([x*math.cos(a),x*math.sin(a)],1)
def reverb(sec,bright=5000,seed=0): r=np.random.default_rng(seed); n=int(sec*SR); t=np.arange(n)/SR; w=r.normal(0,1,(n,2))*np.exp(-6.9*t/sec)[:,None]; w[:int(.012*SR)]*=.2; w=np.stack([lp(w[:,i],bright,1) for i in(0,1)],1); return w/np.sqrt((w**2).sum(0))
def wet(x,ir,m): y=np.stack([fftconvolve(x[:,i],ir[:,i])[:len(x)+len(ir)//2] for i in(0,1)],1); d=np.zeros_like(y); d[:len(x)]=x; return d*(1-m)+y*m
def put(x,t,g=1.): i=int(t*SR); n=min(len(x),len(out)-i); out[i:i+n]+=x[:n]*g if x.ndim==2 else np.repeat(x[:n,None],2,1)*g
def span(shots,f,g,a=.5,r=.6):
    for n in shots: s,e=T0[n]; m=int((e-s+a)*SR); x=f(m); put(x*env(len(x),a,r)[:,None],max(0,s-a*.5),g)
def slow(n,k,lo,hi): p=np.interp(np.linspace(0,k,n),np.arange(k+2),R.uniform(lo,hi,k+2)); return lp(p,1.5,1)
def wind(n): return np.stack([bp(R.normal(0,1,n),110,620,1)*slow(n,7,.3,1.)+.25*bp(R.normal(0,1,n),700,1900,1)*slow(n,9,.0,1.) for _ in(0,1)],1)
def river(n): return np.stack([bp(R.normal(0,1,n),350,2600,1)*(.7+.3*slow(n,60,0,1.)) for _ in(0,1)],1)
def murmur(n,voices=34):
    y=np.zeros((n,2)); t=np.arange(n)/SR
    for v in range(voices):
        f=R.uniform(95,230); ph=np.cumsum(f*(1+.05*slow(n,int(n/SR*3)+2,-1,1)))/SR; src=2*(ph%1)-1; g=np.clip(slow(n,int(n/SR*R.uniform(3.5,5.5))+2,-.6,1.),0,1)*np.clip(slow(n,int(n/SR/1.4)+2,-.5,1.3),0,1); x=sum(bp(src,fc*.86,fc*1.14,1)*a for fc,a in((R.uniform(380,700),1.),(R.uniform(1000,1700),.42),(R.uniform(2300,2900),.12))); y+=pan(x*g*R.uniform(.3,1),R.uniform(-.9,.9))
    return y/math.sqrt(voices)
def steps(n,k=5,hard=1.):
    y=np.zeros((n,2))
    for w in range(k):
        t=R.uniform(0,.5); per=R.uniform(.49,.56); p=R.uniform(-.7,.7); g=R.uniform(.25,1.)
        while t<n/SR-.2: m=int(.09*SR); e=np.exp(-np.arange(m)/SR/.016); x=(bp(R.normal(0,1,m),260,1500,1)+.5*bp(R.normal(0,1,m),1800,4200,1)*hard)*e; i=int(t*SR); y[i:i+m]+=pan(x*g*R.uniform(.7,1.1),p); t+=per*R.uniform(.96,1.04)
    return y
def chirps(n,rate=1.6):
    y=np.zeros((n,2)); t=0
    while t<n/SR-.6:
        t+=R.exponential(1/rate); f=R.uniform(2300,4600); p=R.uniform(-1,1); g=R.uniform(.1,1)**1.6
        for j in range(int(R.integers(1,5))):
            m=int(R.uniform(.05,.12)*SR); q=np.linspace(0,1,m); x=np.sin(2*math.pi*np.cumsum(f*(1+.22*np.sin(q*math.pi*R.uniform(.7,1.6))-.12*q))/SR)*np.sin(q*math.pi)**1.5; i=int((t+j*.13)*SR)
            if i+m<n: y[i:i+m]+=pan(x*g,p)
    return wet(y,reverb(1.1,4500,5),.45)[:n]
def bell(f=196.,sec=9.):
    n=int(sec*SR); t=np.arange(n)/SR; x=np.zeros(n)
    for r,a,d in((.5,.55,7.5),(1.,.75,5.),(1.19,.62,4.2),(1.5,.28,3.),(2.,.80,3.2),(2.51,.26,1.7),(2.66,.22,1.6),(3.01,.24,1.3),(4.1,.18,.9),(5.4,.12,.6),(6.8,.07,.4)): x+=a*np.exp(-t/d)*(np.sin(2*math.pi*f*r*t+R.uniform(0,6))+.5*np.sin(2*math.pi*f*r*1.0018*t))
    x+=bp(R.normal(0,1,n),900,4000,1)*np.exp(-t/.02)*.5; x*=1-np.exp(-t/.0025); return x/np.abs(x).max()
NOTE=lambda s:440*2**((s-69)/12)
def sing(notes,voices=9,low=0):
    """unison plainchant on an open vowel; notes: (midi, seconds)"""
    n=int(sum(d for _,d in notes)*SR)+SR; y=np.zeros((n,2))
    for v in range(voices):
        f=np.zeros(n); a=np.zeros(n); i=int(R.uniform(0,.05)*SR)
        for m,d in notes: k=int(d*SR); f[i:i+k]=NOTE(m-low); a[i:i+k]=1. if m else 0.; i+=k
        f[i:]=f[max(0,i-1)]; f[f==0]=f[f>0][0]; f=lp(np.r_[np.full(SR,f[0]),f],7,1)[SR:]; a=lp(a,4,1); tt=np.arange(n)/SR; vb=1+.0045*np.sin(2*math.pi*R.uniform(4.6,5.6)*tt+R.uniform(0,6))*np.clip(tt*2,0,1)+R.normal(0,.0022)+.0025*slow(n,int(n/SR*4)+2,-1,1); ph=np.cumsum(f*vb)/SR+R.random(); src=(2*(ph%1)-1)+.12*R.normal(0,1,n); x=sum(bp(src,fc*.9,fc*1.1,1)*g for fc,g in((R.uniform(560,660),1.),(R.uniform(950,1080),.55),(R.uniform(2450,2700),.16),(3300,.06)))+.25*lp(src,320,1); y+=pan(x*a,R.uniform(-.7,.7))
    return y/voices
def pluck(m,sec=2.6,b=.996):
    f=NOTE(m); N=int(SR/f); n=int(sec*SR); buf=lp(R.uniform(-1,1,N),5200,1); y=np.zeros(n); 
    for i in range(0,n,N): k=min(N,n-i); y[i:i+k]=buf[:k]; buf=b*.5*(buf+np.roll(buf,1))
    return y*np.exp(-np.arange(n)/SR/1.2)
def pad(n,chord):
    y=np.zeros((n,2)); t=np.arange(n)/SR
    for m in chord:
        for v in range(5): f=NOTE(m)*(1+R.normal(0,.0016)); x=lp(2*((f*t+R.random())%1)-1,NOTE(m)*3.2,2); y+=pan(x*(.8+.2*np.sin(2*math.pi*R.uniform(.1,.3)*t+R.uniform(0,6))),R.uniform(-.9,.9))/5
    return y/len(chord)
if __name__=='__main__':
    span('ABJ',wind,.50,1.2,1.2); span('DGH',wind,.22); span('A',river,.10); span('B',river,.30); span('ABDJ',chirps,.055); span('GHC',lambda n:chirps(n,.8),.030); street=reverb(.7,3800,2)
    span('C',lambda n:wet(murmur(n),street,.35)[:n],.62); span('G',lambda n:wet(murmur(n,14),street,.5)[:n],.32); span('D',lambda n:wet(murmur(n,20),reverb(1.4,3000,3),.6)[:n],.32); span('B',lambda n:steps(n,3),.16); span('CG',lambda n:wet(steps(n,7),street,.3)[:n],.22); span('DH',lambda n:wet(steps(n,4),reverb(1.3,3000,4),.4)[:n],.13)
    nave=reverb(5.2,3600,7); span('E',lambda n:wet(steps(n,2,.4),nave,.75)[:n],.30); chapel=reverb(3.,4200,8)
    far=reverb(3.5,1500,9)
    for t,g in((2.2,.16),(5.4,.13)): put(wet(pan(bell(174.6),.35),far,.62),T0['A'][0]+t,g)
    for t,g in((.6,.34),(3.9,.30)): put(wet(pan(bell(174.6),.0),reverb(2.4,3200,10),.3),T0['D'][0]+t,g)
    for t,g in((1.2,.20),(4.6,.22),(8.0,.20)): put(wet(pan(bell(174.6),.1),far,.5),T0['J'][0]+t,g)
    A_=[(50,.9),(50,.6),(53,.6),(52,.6),(50,.6),(48,.6),(50,1.1),(57,.8),(57,.6),(58,.5),(57,.6),(55,.6),(53,.6),(55,.6),(57,1.5)]; put(wet(sing(A_,10),nave,.62),T0['E'][0]-.5,2.2); put(wet(sing([(38,9.6)],5),nave,.7),T0['E'][0]-.3,.9)
    B_=[(62,.8),(64,.6),(65,.7),(67,.6),(65,.6),(64,.6),(62,.7),(60,.6),(62,1.7)]; put(wet(sing(B_,7),chapel,.6),T0['F'][0]-.3,1.7); put(wet(sing([(50,3.),(48,1.6),(50,2.2)],5),chapel,.6),T0['F'][0]-.3,1.2)
    span('I',lambda n:wet(murmur(n,46),reverb(1.5,2600,11),.5)[:n],.60)
    x=T0['I'][0]+.1; hall=reverb(1.5,4000,12)
    for m,d in((62,.36),(65,.18),(69,.36),(67,.18),(65,.36),(64,.18),(62,.54),(57,.36),(60,.18),(62,.36),(64,.18),(65,.36),(64,.18),(62,.54),(65,.36),(67,.18),(69,.36),(72,.18),(70,.36),(69,.18),(67,.36),(65,.18),(64,.54),(62,.9)):
        put(wet(pan(pluck(m),-.25),hall,.3),x,.42)
        if d>.5: put(wet(pan(pluck(50 if m%12 in(2,9,5) else 48,3.2),-.25),hall,.3),x,.36)
        x+=d
        if x>T0['I'][1]-.2: break
    s=T0['I'][0]
    for _ in range(46): m=int(.03*SR); put(pan(bp(R.normal(0,1,m),1500,7000,1)*np.exp(-np.arange(m)/SR/.004)*R.uniform(.1,1),.5),s+R.uniform(0,7.6),.16)
    n=int(9.6*SR); p=pad(n,(38,45,50)); put(p*env(n,3.,3.)[:,None],0,.62); n=int(12*SR); p=pad(n,(38,45,50,53,57)); put(wet(p*env(n,3.,4.5)[:,None],nave,.3),T0['J'][0]-1.4,.95); put(wet(sing([(50,2.2),(53,1.4),(55,1.4),(57,4.2)],10),nave,.65),T0['J'][0]+.3,1.3)
    y=out[:NT]; y=np.stack([y[:,i]-lp(y[:,i],32,1) for i in(0,1)],1); 
    AIM=dict(A=-21,B=-23,C=-20.5,D=-20,E=-18,F=-18,G=-22,H=-25,I=-19,J=-17); xs,gs=[],[]                      # ride the level shot by shot
    for q in ORDER: a,b=T0[q]; seg=y[int(a*SR):int(b*SR)]; g=AIM[q]-20*math.log10(np.sqrt((seg**2).mean())+1e-9); xs+=[a+.35,b-.35]; gs+=[g,g]
    y*=10**(np.interp(np.arange(NT)/SR,xs,gs)/20)[:,None]; y*=env(NT,.8,2.4)[:,None]; y=np.tanh(y*1.25)/1.25; wavfile.write(sys.argv[1],SR,(y*32767).astype(np.int16)); 
    for n in ORDER: a,b=(int(q*SR) for q in T0[n]); seg=y[a:b]; print(n,'rms %.1f dB peak %.2f'%(20*math.log10(np.sqrt((seg**2).mean())+1e-9),np.abs(seg).max()))
