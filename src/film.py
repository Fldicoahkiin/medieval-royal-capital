"""Key frames for the approach film. film.py blend outdir w h spp shots"""
import sys,os,time,json,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,plan,views
from scipy.interpolate import CubicSpline
at=views.at
def st(name,i0,i1,n,h,off=0.): return [at(name,int(i),off,h) for i in np.linspace(i0,i1,n)]
def up(p,dz): return [(a[0],a[1],a[2]+dz) for a in p]
hp=plan.STREET['high']['p']; mp=plan.STREET['market']['p']
# name: seconds, keys, lens, exposure, haze, level, camera path, look-at path
SHOTS={
 'A_approach':(9.,20,30,.0,1.,0.,[(-150,-560,128),(-70,-505,98),(-4,-440,66),(30,-385,38),(44,-352,25)],[(-10,60,48),(4,50,46),(18,-20,40),(34,-140,24),(40,-205,20)]),
 'B_bridge':(6.5,22,24,.05,1.,.8,[(58.6,-309,12.9),(54.6,-290,13.9),(50.2,-268,14.6),(46.6,-251,14.2)],[(38,-222,20.5),(37,-216,21.),(35,-205,23.),(30,-190,27.)]),
 'C_market':(6.5,20,24,.95,1.,.8,st('market',56,88,4,2.0,-.9),[(*mp[96,:2],mp[96,2]+4.),(*mp[106,:2],mp[106,2]+4.5),(*mp[118,:2],mp[118,2]+5.),(*mp[130,:2],mp[130,2]+6.)]),
 'D_square':(7.,20,18,.0,1.,.75,[(0,70,48.2),(12,74,48.4),(26,79,48.9),(38,83.2,49.6)],[(62,84,58),(66,85,64),(70,86,70),(76,86,74)]),
 'E_nave':(9.,19,20,1.05,0.,.6,[(70.5,86,48.3),(84,86.2,48.9),(100,85.9,50.2),(117,86,52.4)],[(140,86,52),(142,86,54),(146,86,58),(151,86,62)]),
 'F_chapel':(6.,10,17,.7,0.,.6,[(-194.2,157.2,75.9),(-189.5,157.0,76.6),(-184.,157,77.6)],[(-172,157,81.),(-170,157,84.),(-168,157,87.)]),
 'G_high':(6.,18,26,1.5,1.,.8,st('high',36,66,4,2.1,.3),[(-88,115.5,76),(-88,115.5,77),(-88,115.5,78),(-88,115.5,80)]),
 'H_court':(6.,16,18,.5,1.,.7,[(-161.2,136.4,76.1),(-164.6,136.45,76.2),(-168.2,135.9,76.4),(-172.2,132.6,76.9),(-175.4,126.4,77.9),(-176.6,119.,79.2)],[(-196,137.5,82),(-199,141,85),(-203,150,89),(-206,160,92),(-206,164,95)]),
 'I_hall':(8.,17,21,1.2,0.,.75,[(-172.9,100.25,76.6),(-178,100.25,77.3),(-184.5,100.25,77.2),(-190.2,100.25,76.5)],[(-196,100.25,79.6),(-198,100.25,79.8),(-199,100.25,79.2),(-199.5,100.25,78.)]),
 'J_city':(10.,20,26,-.05,1.,0.,[(-112,73.5,83.5),(-150,30,98),(-228,-50,128),(-330,-160,168),(-430,-290,205)],[(60,20,52),(50,20,50),(20,30,48),(-20,45,46),(-50,55,46)])}
# ---- places the first film did not reach, and close-ups of the work, for the long demonstration
w_=views.wharf
SHOTS.update({
 'K_quay':(5.,12,24,.15,1.,.8,[w_(-186,8.,1.9),w_(-168,7.6,2.1),w_(-150,7.2,2.6)],[(-60,-226,13),(-20,-232,15),(30,-236,17)]),
 'L_vennel':(5.,16,24,2.7,1.,.85,st('vennel',52,76,4,1.8,.5),[(-72,-50,46),(-68,-42,50),(-66,-37,54),(-66,-37,56)]),
 'M_lane':(4.5,14,24,1.45,1.,.85,st('up_w',108,132,4,1.8,-.4),[(-34,-51,41),(-38,-52,42.5),(-41,-52.6,43.5),(-44,-53.5,44)]),
 'N_under':(4.5,13,24,.15,1.,.8,[w_(108,7.5,1.8),w_(97,7.5,1.8),w_(86,7.2,2.0)],[(40,-236,11),(38,-237,11.5),(34,-238,12.5)]),
 'O_queens':(6.,13,30,-.1,1.,0.,[(150,92,118),(188,104,103),(226,122,90)],[(262,225,60),(276,232,60),(286,238,62)]),
 'P_fort':(5.5,12,22,-.05,1.,0.,[(-452,-6,62),(-440,22,50),(-424,50,38)],[(-318,92,34),(-306,100,38),(-292,108,46)]),
 'Q_rose':(6.,14,22,1.4,0.,.6,[(129.6,84.4,48.6),(128.4,83.8,53),(127,83.4,58.5)],[(62,86,60),(62,86,63),(62,86,66)]),
 'R_feast':(5.,12,20,1.2,0.,.8,[(-196.6,97.2,77.6),(-194,97.9,77.3),(-191,98.6,77.)],[(-176,101.6,77.4),(-174,101.8,77.4),(-172,102,77.6)]),
 'S_fish':(5.,12,20,0.,1.,.8,[(56,-197,13.),(51,-188,13.2),(45,-178,13.6)],[(22,-60,38),(18,-40,42),(14,-30,44)]),
 'T_choir':(5.5,13,18,1.6,0.,.7,[(129.4,85.8,48.3),(133.5,85.8,48.6),(138.5,85.9,49.4)],[(151,86.2,57),(151,86.2,56),(151,86.2,53)]),
 'a_facade':(3.,7,20,.05,1.,0.,[(47.5,79.6,48.0),(48.6,80.4,48.4)],[(63,86.,62),(63,86.,78)]),
 'b_buttress':(2.6,6,40,-.1,1.,0.,[(94,44,79),(101,47,76)],[(112,74,70),(114,75,70)]),
 'c_sign':(2.6,6,50,.7,1.,0.,[(85.6,-128.6,18.6),(86.7,-127.7,18.9)],[(90.1,-125.4,19.3),(90.1,-125.4,19.3)]),
 'd_wall':(2.6,5,38,.2,1.,0.,[(-128,-211.6,4.0),(-125.4,-210.4,4.4)],[(-113,-201,6.2),(-112.6,-200.6,6.8)]),
 'e_table':(2.6,5,42,1.35,0.,0.,[(-185.6,98.75,75.32),(-186.5,98.6,75.22)],[(-188.6,97.6,74.92),(-189.2,97.6,74.92)]),
 'g_vault':(2.6,5,22,.7,0.,0.,[(-187.6,156.6,76.),(-186.2,157.2,76.4)],[(-181,157.3,88),(-180,157.2,88)]),
 'h_roofs':(2.6,6,58,-.05,1.,0.,[(-104,34,88),(-98,30,86)],[(-62,58,62),(-58,58,61)]),
 'i_castle':(2.6,6,46,.1,1.,0.,[(-150,70,96),(-156,66,98)],[(-196,118,104),(-200,120,106)])})
# the long demonstration: the city building itself, a cut through the cathedral, one evening
SHOTS.update({
 'V_build':(20.,15,30,-.1,1.,0.,[(-318,-398,182),(-262,-432,170),(-196,-452,156),(-128,-458,140)],[(-22,34,44),(-14,36,43),(-6,38,42),(0,38,42)]),
 'W_section':(7.,20,26,.0,0.,1.,[(112,-6,66),(112,-6,66.01)],[(112,86,69),(112,86,69.01)]),
 'X_night':(7.,12,30,0.,1.,.4,[(-46,-404,42),(-46,-404,42)],[(-26,40,48),(-26,40,48)])})
ORDER='ABCDEGHFIJ'      # the edit
# the long cut: shot, seconds, key frames, and the stretch of the camera path it uses
DEMO=[('V_build',20.,15,0.,1.),('Y_houses',5.,12,0.,1.),('W_section',7.,20,0.,1.),
 ('a_facade',2.4,6,0.,1.),('b_buttress',1.8,5,0.,1.),('c_sign',1.8,5,0.,1.),('h_roofs',1.8,5,0.,1.),('i_castle',1.8,5,0.,1.),('d_wall',1.8,4,0.,1.),('g_vault',1.8,5,0.,1.),('e_table',1.8,5,0.,1.),('Z_people',3.,72,0.,1.),
 ('A_approach',5.5,11,.12,.80),('B_bridge',4.5,14,.05,.75),('N_under',3.,8,.1,.8),('K_quay',3.2,7,.15,.8),('S_fish',3.2,7,.1,.75),('C_market',4.5,14,.2,.9),('L_vennel',3.2,10,.2,.85),('M_lane',3.2,10,.2,.9),('D_square',4.2,10,.1,.75),
 ('E_nave',6.3,15,.08,.80),('Q_rose',4.,10,.1,.85),('T_choir',4.,9,.1,.85),('G_high',4.2,13,.2,.95),('H_court',4.5,12,.05,.8),('F_chapel',4.2,7,.1,.85),('I_hall',6.,14,.1,.9),('R_feast',3.4,8,.1,.8),('O_queens',4.5,9,.1,.9),('P_fort',4.,8,.1,.85),('X_night',7.,12,0.,1.),('J_city',9.5,18,0.,1.)]
CUT={n:(s,k,a,b) for n,s,k,a,b in DEMO}
def dcam(n,t): _,_,a,b=CUT[n]; return camera(n,a+(b-a)*t)
def path(P,n,ease=True):
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)+1e-6)]; cs=CubicSpline(d/d[-1],P,bc_type='natural'); t=np.linspace(0,1,n); t=t*(1-.55)+.55*(t*t*(3-2*t)) if ease else t; return cs(t)
def camera(shot,u):
    """camera at normalised time u in 0..1 -> (4x4 world matrix, lens, shift_y)"""
    s=SHOTS[shot]; T=lambda P:(lambda P:CubicSpline(np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)+1e-6)]/ (np.linalg.norm(np.diff(P,axis=0),axis=1)+1e-6).sum(),P,bc_type='natural'))(np.array(P,float)); e=u*.45+.55*(u*u*(3-2*u)); p=T(s[6])(e); L=np.array(s[7],float); q=CubicSpline(np.linspace(0,1,len(L)),L,bc_type='natural')(e); d=q-p; h=math.hypot(d[0],d[1]); pi=math.atan2(d[2],h); a=pi*(1-s[5]); f=np.array([d[0]/h*math.cos(a),d[1]/h*math.cos(a),math.sin(a)]); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); up_=np.cross(r,f); M=np.eye(4); M[:3,0],M[:3,1],M[:3,2],M[:3,3]=r,up_,-f,p; return M,s[2],math.tan(pi-a)*s[2]/36.
if __name__=='__main__':
    import bpy,env; from mathutils import Matrix
    f,out,w,h,spp=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]); bpy.ops.wm.open_mainfile(filepath=f); s=bpy.context.scene; env.settings(w,h,spp,0,look='AgX - Medium High Contrast',thr=.05); s.view_layers[0].use_pass_z=True; I=s.render.image_settings
    if hasattr(I,'media_type'): I.media_type='MULTI_LAYER_IMAGE'
    I.file_format='OPEN_EXR_MULTILAYER'; I.color_depth='32'; I.exr_codec='ZIP'; c=bpy.data.cameras.new('film'); c.clip_end=30000; o=bpy.data.objects.new('film',c); s.collection.objects.link(o); s.camera=o; ppl=[(q,np.array(q.matrix_world.translation)) for q in bpy.data.objects if q.type=='MESH' and q.data.name.startswith('Person')]
    for n in sys.argv[6].split(','):
        n=next(k for k in SHOTS if k.startswith(n)); S=SHOTS[n]; K=S[1]; D=f'{out}/{n}'; os.makedirs(D,exist_ok=True); tr=np.array([camera(n,u)[0][:3,3] for u in np.linspace(0,1,60)])
        far=n[0] in 'AJ'
        for q in bpy.data.objects:
            if q.type=='MESH' and q.data.name.startswith(('Smoke','Bird')): q.hide_render=True                    # these move: see walkers.py and interp.py
        for q,p in ppl: q.hide_render=(not far and '_walk_' in q.data.name) or bool(np.min(np.linalg.norm(tr[:,:2]-p[:2],axis=1))<(1.25 if n[0]=='I' else 2.4) and np.min(np.abs(tr[:,2]-p[2]))<6)      # clear the camera's path for the whole shot
        ks=range(K) if len(sys.argv)<8 else [int(x) for x in sys.argv[7].split(',')]
        for k in ks:
            p=f'{D}/k{k:03d}'
            if os.path.exists(p+'.json') and len(sys.argv)<8: continue
            t=time.time(); M,l,sy=camera(n,k/(K-1)); o.matrix_world=Matrix(M.tolist()); c.lens=l; c.shift_y=sy; s.render.filepath=p+'.exr'; bpy.ops.render.render(write_still=True); json.dump(dict(M=M.tolist(),lens=l,sx=0.,sy=sy,ev=S[3],haze=S[4]),open(p+'.json','w')); print(n,k,round(time.time()-t,1),flush=True)
