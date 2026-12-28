"""The walk: every camera stands on the real street surface at eye height, in the order a visitor meets the places."""
import bpy,math,os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import env,plan
def at(street,i,off=0.,h=1.66):
    p=plan.STREET[street]['p']; i=min(i,len(p)-2) if i>=0 else len(p)-1+i; t=p[min(i+1,len(p)-1),:2]-p[i-1,:2]; t/=np.hypot(*t); n=np.array([-t[1],t[0]]); q=p[i,:2]+n*off; return (float(q[0]),float(q[1]),float(p[i,2]+h))
def pier(x,out,h=1.62):
    R=plan.RIVER; t=np.gradient(R,axis=0); i=int(np.argmin(np.abs(R[:,0]-x)+(np.abs(R[:,1])>400)*999)); n=np.array([-t[i,1],t[i,0]]); n/=np.hypot(*n); q=R[i]+n*(plan.RHALF+5-out); return (float(q[0]),float(q[1]),1.49+h)
def wharf(x,d,h=1.62):
    q=pier(x,5-d); return (q[0],q[1],plan.QZ+h)
V_={ # name: (location, target, lens, exposure offset)
'01_vista':((14,-438,51.6),(-6,40,34),28,0.),
'02_bridge':((57.8,-305,12.5),(33,-190,25),24,0.),
'03_fishmarket':((52,-190,13.),(18,-40,42),20,0.),
'04_market':(at('market',60,-1.6),(*at('market',118,0)[:2],33),24,.95),
'05_vennel':(at('vennel',62,.6),(*at('vennel',150,0)[:2],56),24,2.7),
'06_square':((-1,66,47.9),(74,90,84),15,0.),
'07_highstreet':(at('high',34,1.2),(-88,115,76),24,1.65),
'08_innercourt':((-169,115.5,75.8),(-203,170,97),17,.7),
'09_kingsview':((-108.5,76.4,82.0),(90,6,42),22,0.),
'10_quay':(wharf(-150,8.),(30,-236,16),24,.15),
'11_aerial':((-430,-330,165),(-20,60,42),32,-.3),
'13_underbridge':(wharf(96,7.5),(40,-236,12),26,.15),
'14_nave':((72.5,86.,48.),(140,86.,56),20,1.35,.85),
'15_rose':((137.6,86.4,49.6),(62,86,65.5),22,1.4,.75),
'16_choir':((130.6,85.7,48.5),(151,86.2,58),17,1.7,.75),
'17_chapel':((-193.4,157.,75.8),(-172,157.,83.4),16,.7,.85),
'18_hall':((-172.6,98.6,76.4),(-200,100.7,79.6),18,1.2,.85),
'19_throne':((-187.4,99.0,75.9),(-199.5,100.6,77.6),30,1.3,.8),
'20_feast':((-196.3,97.4,77.4),(-176,101.6,77.6),20,1.2,.85),
'12_upperlane':(at('up_w',118,-.4),(*at('up_w',170,0)[:2],43.5),24,1.45)}
def cameras(col):
    for n,q in V_.items(): l,t,f,e=q[:4]; c=env.cam(n,l,t,f,col=col,level=q[4] if len(q)>4 else 0. if n[:2] in('01','09','11') else .85); c['ev']=float(e); c['haze']=0. if '14'<=n[:2]<='20' else 1.
SUN=(-.80,-.42,.40); SKYROT=101.8
def light(): return env.world('table_mountain_2_puresky',rot=math.radians(SKYROT),strength=2.3,sun_dir=SUN,sun_e=6.2,sun_col=(1.,.84,.66),sun_size=.6)

def sync():
    """bring the cameras of an open file up to date with V_"""
    import bpy; col=bpy.data.collections['Cameras']
    for n,q in V_.items():
        o=bpy.data.objects.get(n)
        if o: bpy.data.objects.remove(o)
        l,t,f,e=q[:4]; c=env.cam(n,l,t,f,col=col,level=q[4] if len(q)>4 else 0. if n[:2] in('01','09','11') else .85); c['ev']=float(e); c['haze']=0. if '14'<=n[:2]<='20' else 1.
