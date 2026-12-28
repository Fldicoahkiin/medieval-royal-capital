"""The long cut: opening flashes, the making of the city, the walk through it, one evening, credits.
longcut.py clipdir music.wav ambience.wav out_prefix [height]"""
import sys,os,subprocess,math,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,film; FPS=24; R_=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK=[('J_city',.80,1.35),('B_bridge',.30,1.05),('E_nave',.40,1.25),('C_market',.45,1.05),('F_chapel',.35,1.05),('X_night',.84,1.45)]; DISS=dict(V=.5,Z=.6,D=.6,R=.6,P=.8,X=1.0)      # seconds of dissolve out of a shot
def timeline():
    E=[]; f=0
    for k,(n,u,s) in enumerate(HOOK): N=round(s*FPS); T=round(film.CUT[n][0]*FPS); E.append(dict(shot=n,hook=True,k=k,f0=f,N=N,src=min(int(u*T),T-N))); f+=N
    for n,s,*_ in film.DEMO: N=int(round(s*FPS)); E.append(dict(shot=n,f0=f,N=N,src=0)); f+=N
    for e in E: e['t0'],e['t1']=e['f0']/FPS,(e['f0']+e['N'])/FPS
    return E
NAME=dict(a='西立面',b='飞扶壁',c='行业招牌',h='瓦顶与烟囱',i='王宫屋顶',d='城墙',g='礼拜堂拱顶',e='宴席',A='河湾远眺',B='石桥',N='桥下码头',K='西码头',S='鱼市',C='集市街',L='石阶巷',M='上城小巷',D='大教堂广场',E='大教堂中殿',Q='玫瑰窗',T='唱诗席',G='御道',H='王宫内庭',F='王家礼拜堂',I='王宫大厅',R='宴会',O='王后堡',P='河堡')
BIG={'V_build':[(2.5,4.55,'地形、街道与城墙','城墙内 820 × 570 米　24 段道路'),(4.8,8.2,'三座城堡，一座大教堂','高差 74 米'),(8.5,12.9,'#','96 种户型'),(13.1,15.2,'植被与人间烟火','2.5 万处植被　4700 件人物与道具'),(15.6,19.5,'材质与光','风化、雨痕、煤烟、修补')],
 'Y_houses':[(.4,4.6,'96 种民居户型','全部由参数生成')],'W_section':[(.5,6.6,'大教堂剖切','长约 110 米　拱顶高 30 米')],'Z_people':[(.2,2.8,'居民','骨骼、衣褶、步态')],'X_night':[(.4,3.2,'黄昏入夜','')]}
CREDIT=[f"建模、材质、灯光与动画　{os.environ.get('CREDIT_BY','Claude')} 编写的程序",'渲染　Blender Cycles，原生 4K','贴图与部分植物扫描　Poly Haven（CC0）','人体基础网格　MakeHuman（CC0）']
TITLE=('FLACIER','一座十四世纪王都，用代码从零建模'); ease=lambda t:(lambda q:q*q*(3-2*q))(min(1.,max(0.,t)))
def fonts():
    """subset the two open-licensed title faces to the characters used here"""
    zh=R_+'/assets/font/long_zh.ttf'; txt=''.join(sorted(set(json.dumps([NAME,BIG,CREDIT,TITLE],ensure_ascii=False)+'民居栋0123456789, 　·')))
    if not os.path.exists(zh) or open(zh+'.txt',encoding='utf8').read()!=txt:
        from fontTools.ttLib import TTFont; from fontTools import subset; import glob; f=TTFont(glob.glob(os.environ.get('FONTSRC','')+'/**/noto-serif-sc-chinese-simplified-500-normal.woff',recursive=True)[0]); f.flavor=None; s=subset.Subsetter(); s.populate(text=txt); s.subset(f); miss=[c for c in txt if ord(c) not in f.getBestCmap() and ord(c)>127]; print('font missing',miss); f.save(zh); open(zh+'.txt','w',encoding='utf8').write(txt)
    return R_+'/assets/font/title_la.ttf',zh
def main():
    from PIL import Image,ImageDraw,ImageFont; import cv2; src,mu,am,out=sys.argv[1:5]; H=int(sys.argv[5]) if len(sys.argv)>5 else 2160; W=H*16//9; k=H/1080.; la,zh=fonts(); f4=np.float32; F=lambda p,s:ImageFont.truetype(p,round(s*k)); INK=np.array((250,243,228),f4)*257; cache={}
    def layer(key,draws):
        """text as (alpha, soft shadow, box): draws = (string, font path, size, x, y, tracking, anchor c|l) in 1080p units"""
        if key in cache: return cache[key]
        t=Image.new('L',(W,H),0); d=ImageDraw.Draw(t)
        for s,p,sz,x,y,tr,an in draws:
            fo=F(p,sz); w=[fo.getlength(c)+tr*k for c in s]; X=x*k-((sum(w)-tr*k)/2 if an=='c' else 0)
            for c,q in zip(s,w): d.text((X,y*k),c,font=fo,fill=255,anchor='ls'); X+=q
        a=np.asarray(t,f4)/255; sh=np.clip(cv2.GaussianBlur(a,(0,0),13*k)*2.1,0,1); ys,xs=np.where(sh>.004); b=(ys.min(),ys.max()+1,xs.min(),xs.max()+1); L=(a[b[0]:b[1],b[2]:b[3],None],sh[b[0]:b[1],b[2]:b[3],None],b)
        if len(cache)>40: cache.clear()
        cache[key]=L; return L
    def lay(x,L,al):
        if al<=.002: return
        a,s,(y0,y1,x0,x1)=L; r=x[y0:y1,x0:x1]; r*=1-.50*al*s; r*=1-a*al; r+=INK*(a*al)
    class Clip:
        def __init__(s,n,start=0):
            p=f'{src}/{n}.mkv'; s.n=n; s.ok=os.path.exists(p); s.last=None
            if s.ok: s.p=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{start/FPS:.6f}','-i',p,'-f','rawvideo','-pix_fmt','rgb48le','-vf',f'scale={W}:{H}:flags=lanczos:in_color_matrix=bt709','-'],stdout=subprocess.PIPE,bufsize=W*H*6)
        def next(s):
            if s.ok:
                b=s.p.stdout.read(W*H*6)
                if len(b)==W*H*6: s.last=np.frombuffer(b,np.uint16).reshape(H,W,3).astype(f4)
            if s.last is None: s.last=np.zeros((H,W,3),f4); lay(s.last,layer('miss'+s.n,[(s.n,la,60,960,560,4,'c')]),1.)
            return s.last.copy()
        def close(s):
            if s.ok: s.p.stdout.close(); s.p.terminate(); s.p.wait()
    E=timeline(); tot=E[-1]['f0']+E[-1]['N']; c4=['-c:v','libx265','-preset','medium','-x265-params','log-level=error:aq-mode=3:psy-rd=2.0','-pix_fmt','yuv420p10le','-tag:v','hvc1','-b:v',os.environ.get('RATE','19000k'),'-maxrate','42000k','-bufsize','60000k'] if H>1080 else ['-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p']
    cs=['-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart']; cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb48le','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-filter_complex','[0:v]scale=out_color_matrix=bt709:out_range=tv,split=2[a][b];[b]scale=1920:1080:flags=lanczos[c]' if H>1080 else '[0:v]scale=out_color_matrix=bt709:out_range=tv[a]','-map','[a]',*c4,*cs,out+('_4K.mp4' if H>1080 else '.mp4')]+(['-map','[c]','-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p',*cs,out+'_1080p.mp4'] if H>1080 else []); P=subprocess.Popen(cmd,stdin=subprocess.PIPE); carry=None
    for j,e in enumerate(E):
        n=e['shot']; N=e['N']; T=N/FPS; C=carry or Clip(n,e['src']); carry=None; hook=e.get('hook'); D=0 if hook else DISS.get(n[0],0); nx=E[j+1] if j+1<len(E) else None; first=None
        for i in range(N):
            x=C.next(); t=i/FPS
            if D and nx and t>T-D:
                if first is None: carry=Clip(nx['shot'],nx['src']); first=carry.next()
                a=ease((t-T+D)/D); x=x*(1-a)+first*a
            if hook: x*=1+.55*math.exp(-t/.05)*(j>0)                        # a breath of flash on every cut
            if n=='V_build' and not hook:
                a=ease((t-.15)/.6)*ease((2.45-t)/.45); lay(x,layer('title',[(TITLE[0],la,170,960,500,46,'c'),(TITLE[1],zh,40,960,590,11,'c')]),a)
            for a0,a1,s,sub in (BIG.get(n,[]) if not hook else []):
                a=ease((t-a0)/.45)*ease((a1-t)/.4)
                if a<=0: continue
                if s=='#': c=round(2423*ease((t-8.6)/3.7)); s=f'民居 {c:,} 栋'
                dr=[(s,zh,62,96,H/k-(132 if sub else 104),5,'l')]+([(sub,zh,32,98,H/k-80,3,'l')] if sub else []); lay(x,layer(s+sub,dr),a)
            if n[0] in NAME and not hook: a=ease((t-.30)/.45)*ease((min(T-.15,3.4)-t)/.45); lay(x,layer('n'+n,[(NAME[n[0]],zh,46,96,H/k-92,9,'l')]),a)
            if n=='J_city' and not hook:
                a=ease((t-T+5.6)/1.0); lay(x,layer('end',[(TITLE[0],la,150,960,196,42,'c')]),a); b=ease((t-T+4.4)/1.0); x*=1-.42*b; lay(x,layer('cred',[(q,zh,30,960,H/k-250+i_*52,3,'c') for i_,q in enumerate(CREDIT)]),b); x*=ease((T-t)/1.1)
            P.stdin.write(np.clip(x,0,65535).astype(np.uint16).tobytes())
        C.close(); print(n,'cut',round(e['t0'],2),flush=True)
    P.stdin.close(); P.wait(); vids=[out+'_4K.mp4',out+'_1080p.mp4'] if H>1080 else [out+'.mp4']
    for v in vids:
        for a,t in ((mu,''),(am,'_无配乐')):
            if os.path.exists(a): o=v.replace('.mp4',f'{t}.tmp.mp4'); subprocess.run(['ffmpeg','-y','-v','error','-i',v,'-i',a,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',o],check=True)
        for t in ('','_无配乐'):
            o=v.replace('.mp4',f'{t}.tmp.mp4')
            if os.path.exists(o): os.replace(o,v.replace('.mp4',f'{t}.mp4'))
    print('total',tot/FPS,'s')
if __name__=='__main__': main()
