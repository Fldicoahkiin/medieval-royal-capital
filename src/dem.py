"""Real alpine-foreland relief (Fuessen area, AWS Terrain Tiles) used as the distant landscape; mirrored so the range stands north of the city."""
import urllib.request,math,io,os,numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
F=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/assets/dem.npz'
def fetch(la=47.635,lo=10.745,z=11,n=3):
    N=2**z; x=(lo+180)/360*N; y=(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*N; xi,yi=int(x),int(y)
    def t(a): 
        b=np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{xi+a[0]}/{yi+a[1]}.png',timeout=30).read())).convert('RGB')).astype(float); return a,b[:,:,0]*256+b[:,:,1]+b[:,:,2]/256-32768
    G=np.zeros(((2*n+1)*256,)*2)
    with ThreadPoolExecutor(12) as ex:
        for (i,j),b in ex.map(t,[(i,j) for i in range(-n,n+1) for j in range(-n,n+1)]): G[(j+n)*256:(j+n+1)*256,(i+n)*256:(i+n+1)*256]=b
    m=40075016*math.cos(math.radians(la))/N/256; np.savez_compressed(F,h=G.astype('f4'),m=m,cx=(x-xi+n)*256,cy=(y-yi+n)*256)
_d=None
def rel(x,y):
    """relative relief at world (x,y); y mirrored: +y (north) looks into the mountains"""
    global _d
    if _d is None:
        if not os.path.exists(F): fetch()
        q=np.load(F); _d=(q['h'],float(q['m']),float(q['cx']),float(q['cy']))
    from scipy.ndimage import map_coordinates
    h,m,cx,cy=_d; r=map_coordinates(h,[cy+np.asarray(y)/m,cx+np.asarray(x)/m],order=1,mode='nearest'); h0=float(h[int(cy)-20:int(cy)+20,int(cx)-20:int(cx)+20].mean()); return r-h0
if __name__=='__main__':
    fetch(); y=np.arange(-14000,15001,2000.); print([int(v) for v in rel(np.zeros_like(y),y)]); print([int(v) for v in rel(np.full_like(y,-5000),y)])
