"""Cut the film: frames + dissolves + titles -> mp4.  film_edit.py framedir wav out.mp4 [shots]"""
import sys,os,subprocess,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,film; from PIL import Image,ImageDraw,ImageFont,ImageFilter
A=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'assets/font/'); FPS=24; src,wav,dst=sys.argv[1:4]; order=sys.argv[4] if len(sys.argv)>4 else film.ORDER; W,H=1920,1080
CAP=dict(B='石桥',C='集市街',D='大教堂广场',E='大教堂中殿',G='御道',H='王宫内庭',F='王家礼拜堂',I='王宫大厅'); DIS=dict(D=.7,I=.9)        # seconds of dissolve out of a shot
def text(draws,blur=14):
    t=Image.new('L',(W,H),0); d=ImageDraw.Draw(t)
    for s,f,size,cx,y,track,anchor in draws:
        F=ImageFont.truetype(A+f,size); w=[F.getlength(c)+track for c in s]; x=cx-(sum(w)-track)/2 if anchor=='c' else cx
        for c,k in zip(s,w): d.text((x,y),c,font=F,fill=255,anchor='ls'); x+=k
    a=np.asarray(t,np.float32)/255; sh=np.asarray(t.filter(ImageFilter.GaussianBlur(blur)),np.float32)/255; return a[...,None],np.clip(sh*1.6,0,1)[...,None]
TITLE=text([('FLACIER','title_la.ttf',150,W/2,196,42,'c'),('王都 · 一三四八年','title_zh.ttf',44,W/2,282,16,'c')],24); END=text([('FLACIER','title_la.ttf',132,W/2,190,38,'c')],24); CAPS={k:text([(v,'title_zh.ttf',44,96,H-92,9,'l')],14) for k,v in CAP.items()}
INK=np.array((250,243,228),np.float32); ease=lambda t:(lambda q:q*q*(3-2*q))(min(1,max(0,t)))
def lay(x,T,a):
    if a<=0: return x
    t,s=T; x=x*(1-.45*a*s); return x*(1-a*t)+INK*a*t
S=[]; g=0
for q in order: n=next(k for k in film.SHOTS if k[0]==q); N=int(round(film.SHOTS[n][0]*FPS)); S.append((n,g,N)); g+=N
TOT=g; get=lambda n,i:np.asarray(Image.open(f'{src}/{n}/{i:04d}.png').convert('RGB'),np.float32)
cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-']+(['-i',wav] if os.path.exists(wav) else [])+['-c:v','libx264','-preset','slow','-crf','19','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',dst]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for j,(n,g0,N) in enumerate(S):
    for i in range(N):
        x=get(n,i); t=i/FPS; T=N/FPS; d=DIS.get(n[0],0)
        if j and DIS.get(S[j-1][0][0],0): pass
        if d and j+1<len(S) and t>T-d: x=x*(1-ease((t-T+d)/d))+get(S[j+1][0],0)*ease((t-T+d)/d)       # dissolves into the next shot's first frame
        if n[0]=='A': x=lay(x,TITLE,ease((t-1.6)/1.4)*ease((6.6-t)/1.2)); x=x*ease(t/1.6)
        elif n[0]=='J': x=lay(x,END,ease((t-T+4.4)/1.3)); x=x*ease((T-t)/1.9)
        elif n[0] in CAPS: x=lay(x,CAPS[n[0]],ease((t-.55)/.6)*ease((3.6-t)/.7))
        p.stdin.write(np.clip(x+.5,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print('film',TOT/FPS,'s',os.path.getsize(dst)/1e6,'MB')
