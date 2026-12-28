"""Painted surfaces made for this project: gilded altarpiece and three heraldic tapestries."""
from PIL import Image,ImageDraw,ImageFilter
import numpy as np,math,os
O=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/assets/made'; os.makedirs(O,exist_ok=True); R=np.random.default_rng(12)
def age(im,g=7,crack=False,weave=False):
    a=np.asarray(im).astype(float); h,w=a.shape[:2]; n=np.asarray(Image.fromarray((R.random((h//24+2,w//24+2))*255).astype('uint8')).resize((w,h),Image.BICUBIC)).astype(float)/255; a*=(.80+.32*n)[...,None]; a+=R.normal(0,g,(h,w,1))
    if weave: y,x=np.mgrid[:h,:w]; a*=(1+.07*np.sin(x*math.pi/1.5)*np.sin(y*math.pi/2))[...,None]
    return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def saint(d,cx,by,h,robe,mantle,att,crown=False):
    """standing figure, International Gothic: S-curve robe with long folds"""
    s=h/10.; P=lambda x,y:(cx+x*s,by-y*s); sw=lambda y:.35*math.sin(y*.55)
    L=[(-1.5-.25*(1-y/8)+sw(y),y) for y in np.linspace(0,7.6,14)]; Rr=[(1.5+.25*(1-y/8)+sw(y),y) for y in np.linspace(0,7.6,14)]; body=[P(*q) for q in L]+[P(*q) for q in Rr[::-1]]; d.polygon(body,fill=robe,outline=(30,20,18))
    for k in range(7): x=-1.25+k*.42; d.line([P(x*(1+.12*(1-y/8))+sw(y)+.06*math.sin(y*2+k),y) for y in np.linspace(.1,5.5+.3*(k%3),16)],fill=tuple(int(c*.55) for c in robe),width=max(2,int(s*.07)))
    ml=[P(-1.6+sw(7),7.4),P(-2.1,4.2),P(-1.9,.2),P(-1.1,.1),P(-.9+sw(4),4.),P(-.3+sw(7),7.2)]; mr=[P(1.6+sw(7),7.4),P(2.15,4.),P(2.0,.2),P(1.15,.1),P(.5+sw(3),3.),P(.35+sw(7),7.2)]
    for q in(ml,mr): d.polygon(q,fill=mantle,outline=(30,20,18)); d.line(q[-3:],fill=(214,168,70),width=max(2,int(s*.12)))
    c=P(sw(8.6),8.75); r=.78*s; H=1.35*s; 
    for k in range(3): d.ellipse([c[0]-H*(1-.12*k),c[1]-H*(1-.12*k),c[0]+H*(1-.12*k),c[1]+H*(1-.12*k)],outline=(120,78,20),width=2)
    d.ellipse([c[0]-r*1.15,c[1]-r*1.22,c[0]+r*1.15,c[1]+r*1.35],fill=(96,58,30)); d.ellipse([c[0]-r*.78,c[1]-r,c[0]+r*.78,c[1]+r*1.05],fill=(226,186,150),outline=(90,60,40))
    for q in(-.3,.3): d.arc([c[0]+(q-.17)*s*1.0,c[1]-.18*s,c[0]+(q+.17)*s*1.0,c[1]+.1*s],180,360,fill=(60,35,25),width=max(1,int(s*.05))); d.ellipse([c[0]+q*s-.06*s,c[1]-.08*s,c[0]+q*s+.06*s,c[1]+.04*s],fill=(40,25,20))
    d.line([(c[0],c[1]-.05*s),(c[0]+.07*s,c[1]+.28*s),(c[0]-.02*s,c[1]+.30*s)],fill=(150,100,80),width=max(1,int(s*.04))); d.line([(c[0]-.15*s,c[1]+.5*s),(c[0]+.15*s,c[1]+.5*s)],fill=(170,70,60),width=max(1,int(s*.06)))
    if crown: d.polygon([(c[0]+x*s,c[1]+y*s) for x,y in((-.75,-.55),(-.85,-1.35),(-.45,-.95),(0,-1.5),(.45,-.95),(.85,-1.35),(.75,-.55))],fill=(224,176,64),outline=(90,55,15))
    a=P(-.9+sw(5),5.3); b=P(.3+sw(5),5.7); [d.ellipse([q[0]-.26*s,q[1]-.2*s,q[0]+.26*s,q[1]+.2*s],fill=(226,186,150),outline=(90,60,40)) for q in(a,b)]
    if att=='book': d.rectangle([a[0]-.55*s,a[1]-.75*s,a[0]+.35*s,a[1]+.35*s],fill=(120,28,24),outline=(214,168,70),width=2)
    if att=='key': d.line([a,(a[0],a[1]-2.2*s)],fill=(214,168,70),width=int(s*.18)); d.ellipse([a[0]-.35*s,a[1]-.1*s,a[0]+.35*s,a[1]+.6*s],outline=(214,168,70),width=int(s*.16)); d.rectangle([a[0],a[1]-2.2*s,a[0]+.6*s,a[1]-1.6*s],fill=(214,168,70))
    if att=='sword': d.line([(a[0],a[1]-1.2*s),(a[0]-.1*s,by-.2*s)],fill=(190,196,204),width=int(s*.2)); d.line([(a[0]-.7*s,a[1]-.35*s),(a[0]+.7*s,a[1]-.35*s)],fill=(214,168,70),width=int(s*.18))
    if att=='child':
        q=P(.75+sw(6),6.2); d.ellipse([q[0]-.8*s,q[1]-.3*s,q[0]+.8*s,q[1]+1.7*s],fill=(196,150,60),outline=(60,35,20)); d.ellipse([q[0]-.75*s,q[1]-1.55*s,q[0]+.75*s,q[1]-.05*s],outline=(120,78,20),width=2); d.ellipse([q[0]-.42*s,q[1]-1.25*s,q[0]+.42*s,q[1]-.3*s],fill=(232,194,160),outline=(90,60,40))
def altarpiece():
    W,H=2000,800; im=Image.new('RGB',(W,H),(196,142,48)); d=ImageDraw.Draw(im); w=W//5
    for k in range(5):
        x0=k*w; 
        for i in range(0,w+1,20):                                             # diapered, punched gold ground
            for j in range(0,H,20): c=(170,116,34) if (i//20+j//20)%2 else (214,162,62); d.regular_polygon((x0+i,j,9),4,rotation=45,outline=c); d.ellipse([x0+i-1,j-1,x0+i+1,j+1],fill=(120,78,20))
        for t in range(6): y=H-8-t*13; d.polygon([(x0,y),(x0+w,y),(x0+w,y-13),(x0,y-13)],fill=((58,84,44),(150,120,80))[t%2])
        saint(d,x0+w/2,H-46,H*.80 if k==0 else H*.74,*[((150,28,30),(24,44,112),'child',True),((40,84,60),(168,40,36),'book',False),((170,120,60),(40,66,120),'key',False),((60,50,110),(176,58,40),'sword',False),((150,60,40),(48,96,70),'book',False)][k])
        d.rectangle([x0+2,2,x0+w-3,H-3],outline=(110,70,18),width=5)
    age(im,5).save(O+'/altar.jpg',quality=92)
def flower(d,x,y,s,c):
    a0=R.uniform(0,6); d.line([(x,y),(x+R.uniform(-1,1)*s,y+s*2.6)],fill=(70,98,52),width=2)
    for q in(-1,1): d.ellipse([x+q*s*.9-s*.6,y+s*1.4,x+q*s*.9+s*.6,y+s*1.9],fill=(84,116,60))
    for k in range(5): a=a0+k*1.2566; d.ellipse([x+s*.8*math.cos(a)-s*.52,y+s*.8*math.sin(a)-s*.52,x+s*.8*math.cos(a)+s*.52,y+s*.8*math.sin(a)+s*.52],fill=c)
    d.ellipse([x-s*.38,y-s*.38,x+s*.38,y+s*.38],fill=(226,186,70))
def tree(d,x,by,h,fruit):
    d.line([(x,by),(x+3,by-h*.5)],fill=(92,62,40),width=int(h*.05)); 
    for i in range(130): a=R.uniform(0,6.28);r=h*.27*math.sqrt(R.random()); px,py=x+r*math.cos(a),by-h*.72+r*math.sin(a)*1.05; q=h*.045; d.ellipse([px-q,py-q*.55,px+q,py+q*.55],fill=[(58,92,50),(84,120,62),(44,74,46),(110,136,72)][R.integers(4)],outline=(34,52,32))
    for i in range(12): a=R.uniform(0,6.28);r=h*.23*math.sqrt(R.random()); px,py=x+r*math.cos(a),by-h*.72+r*math.sin(a); d.ellipse([px-5,py-5,px+5,py+5],fill=fruit)
def stag(d,x,by,s,c=(214,196,164),flip=1,horn=True):
    P=lambda a,b:(x+flip*a*s,by-b*s); o=(70,50,40); d.polygon([P(*q) for q in((-3.2,3.),(-2.8,4.3),(-.5,4.5),(1.6,4.4),(2.6,5.6),(3.0,6.6),(3.9,6.7),(4.7,6.),(4.5,5.6),(3.7,5.6),(3.0,4.2),(2.4,3.0),(1.2,2.5),(-1.6,2.5))],fill=c,outline=o)
    for lx,k in((-2.7,.3),(-2.0,-.2),(1.4,.2),(2.0,.9)): d.polygon([P(lx-.35,3.),P(lx+.35,3.),P(lx+k+.16,1.4),P(lx+k*.5+.22,0),P(lx+k*.5-.2,0),P(lx+k-.2,1.4)],fill=c,outline=o)
    d.ellipse([*P(3.65,6.35)[:1],P(3.65,6.35)[1],P(3.65,6.35)[0]+4,P(3.65,6.35)[1]+4],fill=(30,20,18)); d.polygon([P(-3.1,4.1),P(-3.8,3.4),P(-3.2,3.5)],fill=c,outline=o)
    if horn:
        for q in(0,.5): d.line([P(3.2+q*.3,6.6),P(2.8+q,8.),P(3.4+q*1.3,9.5)],fill=(120,88,56),width=int(s*.24)); [d.line([P(2.85+q+.18*i,7.6+.7*i),P(2.0+q+.2*i,8.3+.7*i)],fill=(120,88,56),width=int(s*.17)) for i in range(3)]
def arms(d,x,y,s):
    d.polygon([(x-s,y-s*1.1),(x+s,y-s*1.1),(x+s,y+s*.2),(x+s*.6,y+s*.9),(x,y+s*1.3),(x-s*.6,y+s*.9),(x-s,y+s*.2)],fill=(22,46,110),outline=(214,168,70),width=int(s*.08)); d.polygon([(x-s*.75,y+s*.45),(x-.25*s,y-s*.45),(x+s*.15,y+s*.45)],fill=(232,226,208)); d.polygon([(x-s*.2,y+s*.45),(x+.35*s,y-s*.75),(x+s*.85,y+s*.45)],fill=(244,240,226)); d.rectangle([x-s*.7,y+s*.55,x+s*.7,y+s*.66],fill=(214,168,70))
    d.polygon([(x+a*s,y+b*s) for a,b in((-.8,-1.2),(-.95,-2.1),(-.5,-1.65),(0,-2.3),(.5,-1.65),(.95,-2.1),(.8,-1.2))],fill=(222,176,66),outline=(110,72,24),width=3)
def tapestry(k):
    W,H=1100,1000; g=[(118,28,30),(26,44,86),(38,66,48)][k]; im=Image.new('RGB',(W,H),g); d=ImageDraw.Draw(im); cs=[(228,206,178),(206,120,110),(222,176,84),(120,150,190),(236,226,214),(190,80,60)]
    for i in range(900): flower(d,R.uniform(60,W-60),R.uniform(60,H-60),R.uniform(4,9),cs[R.integers(6)])
    by=H*.80; d.ellipse([W*.10,by-90,W*.90,by+150],fill=(52,82,50)); [flower(d,R.uniform(W*.18,W*.82),R.uniform(by-60,by+110),R.uniform(4,8),cs[R.integers(6)]) for i in range(170)]
    tree(d,W*.20,by+30,H*.66,(200,60,40)); tree(d,W*.80,by+30,H*.66,(226,170,60))
    if k==0: stag(d,W*.36,by+40,30); stag(d,W*.64,by+40,30,flip=-1); arms(d,W/2,H*.36,92)
    elif k==1: stag(d,W*.47,by+50,40,(232,222,204)); [stag(d,W*(.24+.52*i),by+90,17,(206,190,170),1-2*i,False) for i in(0,1)]; arms(d,W*.5,H*.22,56)
    else:
        for q,fx in((.33,1),(.67,-1)): stag(d,W*q,by+30,27,(196,150,96),fx,q<.5)
        d.rectangle([W*.42,H*.32,W*.58,by],fill=(196,176,140),outline=(80,60,44),width=4); [d.rectangle([W*.42+i*W*.032,H*.29,W*.42+i*W*.032+W*.018,H*.33],fill=(196,176,140),outline=(80,60,44)) for i in range(5)]; d.pieslice([W*.465,by-120,W*.535,by-20],180,360,fill=(60,40,34)); d.rectangle([W*.465,by-72,W*.535,by],fill=(60,40,34)); arms(d,W*.5,H*.16,44)
    b=52; [d.rectangle(q,fill=(188,146,74)) for q in((0,0,W,b),(0,H-b,W,H),(0,0,b,H),(W-b,0,W,H))]; 
    for t in range(0,2*(W+H),44):
        x,y=(t,b//2) if t<W else (W-b//2,t-W) if t<W+H else (2*W+H-t,H-b//2) if t<2*W+H else (b//2,2*W+2*H-t); d.regular_polygon((x,y,15),4,rotation=45,fill=g,outline=(90,60,30)); d.ellipse([x-5,y-5,x+5,y+5],fill=(230,214,184))
    d.rectangle([b,b,W-b,H-b],outline=(70,40,26),width=5); a=np.asarray(age(im,6,weave=True)).astype(float); m=a.mean(-1,keepdims=True); Image.fromarray(np.clip((m+(a-m)*.86)*.92,0,255).astype('uint8')).save(f'{O}/tapestry{k}.jpg',quality=92)
altarpiece(); [tapestry(k) for k in range(3)]; print(os.listdir(O))
