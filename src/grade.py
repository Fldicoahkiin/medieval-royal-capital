"""Photographic finishing in scene-linear light: depth/height haze lit by the sun, bloom, AgX, vignette and grain."""
import numpy as np,json,os,sys,math
def read(p):
    import OpenEXR; f=OpenEXR.File(p+'.exr'); C={}
    for part in f.parts: C.update(part.channels)
    k=[n for n in C if n.endswith('Combined')] or [n for n in C if 'Combined' in n]; k=[n for n in k if 'Composite' not in n] or k      # the render itself, not a composited copy
    z=[n for n in C if 'Depth' in n or n.endswith('.Z')]
    def px(n): return np.asarray(C[n].pixels,np.float32)
    if len(k)==1 and px(k[0]).ndim==3: rgb=px(k[0])[...,:3]
    else: b=k[0].rsplit('.',1)[0]; rgb=np.stack([px(f'{b}.{c}') for c in 'RGB'],-1)
    d=px(z[0]); return rgb,(d[...,0] if d.ndim==3 else d)
def grade(p,haze=1.,sun=(-.80,-.42,.40),out=None,view='AgX',look='AgX - Medium High Contrast'):
    import bpy; from scipy.ndimage import gaussian_filter as G
    c,d=read(p); J=json.load(open(p+'.json')); haze=haze*J.get('haze',1.); M=np.array(J['M']); H,W=d.shape; f=J['lens']/36.
    u=(np.arange(W)+.5)/W-.5+J['sx']; v=(.5-(np.arange(H)+.5)/H)*H/W+J['sy']; U,V_=np.meshgrid(u,v); D=np.stack([U/f,V_/f,-np.ones_like(U)],-1); L=np.linalg.norm(D,axis=-1); R=(D/L[...,None])@M[:3,:3].T; dist=np.minimum(d*L,2.5e4); sky=d>1e6; z0=M[2,3]
    # exponential height fog, integrated along the ray
    s=np.array(sun)/np.linalg.norm(sun); mu=R@s; b=.00042*haze; Hs=95.; dz=R[...,2]*dist; k=np.where(np.abs(dz)<1e-2,1.,(1-np.exp(-np.clip(dz/Hs,-20,50)))/np.where(np.abs(dz)<1e-2,1.,dz/Hs)); tau=b*dist*math.exp(-max(z0,0)/Hs)*k+3.2e-5*haze*dist
    tau=np.where(sky,np.clip(1.15*np.exp(-np.clip(R[...,2],0,1)/.045),0,3)*max(haze,.6),tau); T=np.exp(-tau)[...,None]
    amb=np.array([.52,.60,.72])*1.05; warm=np.array([1.,.74,.47]); ph=np.clip(mu,0,1)[...,None]; air=amb*(.80+.2*ph)+warm*(1.5*ph**8+.55*ph**2)
    c=c*T+air*(1-T)
    e=2.**J['ev']; q=np.clip(c*e,0,60); lum=q.max(-1,keepdims=True); hi=q*np.clip((lum-1.1)/lum.clip(1e-4),0,1); sg=W/1920.; bl=sum(w*np.stack([G(hi[...,i],r*sg) for i in range(3)],-1) for w,r in((.10,6),(.06,24),(.035,80))); q=q+bl
    im=bpy.data.images.new('g',W,H,float_buffer=True,alpha=False); im.colorspace_settings.name='Linear Rec.709'; a=np.ones((H,W,4),np.float32); a[...,:3]=q[::-1]; im.pixels.foreach_set(a.ravel()); im.update()
    s_=bpy.data.scenes.new('grade'); s_.view_settings.view_transform=view
    try: s_.view_settings.look=look
    except TypeError: pass
    s_.render.image_settings.file_format='PNG'; o=(out or p)+'.png'; im.save_render(o,scene=s_); bpy.data.images.remove(im); bpy.data.scenes.remove(s_)
    from PIL import Image; x=np.asarray(Image.open(o).convert('RGB')).astype(np.float32)/255; rr=np.hypot(U-J['sx'],(V_-J['sy']))/.57; x*=(1-.20*np.clip(rr,0,1)[...,None]**2.6); l=x.mean(-1,keepdims=True); x=x+np.array([.012,.004,-.014])*np.clip(l*2-.5,0,1)+np.array([-.008,.0,.012])*np.clip(.6-l*2,0,1)
    g=np.random.default_rng(1).normal(0,1,(H,W)); g=G(g,.55*max(1,sg)); g/=g.std(); x+=(g*.0055*(1-np.abs(l[...,0]-.45)))[...,None]; Image.fromarray((np.clip(x,0,1)*255+.5).astype('uint8')).save(o)
if __name__=='__main__':
    for p in sys.argv[1:]: grade(p.replace('.exr',''))
