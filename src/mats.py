"""Weathered material library (Cycles/EEVEE node trees)."""
import bpy, os, json
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/assets'
META=json.load(open(R+'/meta.json'))
_img={}
def img(n,s,data):
    k=(n,s)
    if k not in _img:
        i=bpy.data.images.load(f'{R}/tex/{n}_{s}.jpg',check_existing=True); i.colorspace_settings.name='Non-Color' if data else 'sRGB'; _img[k]=i
    return _img[k]
class B:
    def __init__(s,name):
        m=bpy.data.materials.new(name); 
        try: m.use_nodes=True
        except Exception: pass
        s.m=m; s.t=m.node_tree; s.t.nodes.clear(); s.o=s.n('OutputMaterial'); s.p=s.n('BsdfPrincipled'); s.l(s.p.outputs[0],s.o.inputs[0]); s._c={}
    def n(s,t,**k):
        x=s.t.nodes.new('ShaderNode'+t)
        for a,b in k.items(): setattr(x,a,b)
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def put(s,i,v):
        if v is None: return
        if hasattr(v,'is_output') or isinstance(v,bpy.types.NodeSocket): s.l(v,i)
        else:
            if hasattr(i.default_value,'__len__') and not hasattr(v,'__len__'): v=[v]*len(i.default_value)
            if hasattr(i.default_value,'__len__') and len(i.default_value)==4 and len(v)==3: v=(*v,1)
            i.default_value=v
    def m1(s,op,a,b=None,c=None,cl=False):
        x=s.n('Math',operation=op,use_clamp=cl); s.put(x.inputs[0],a); s.put(x.inputs[1],b); s.put(x.inputs[2],c); return x.outputs[0]
    def mul(s,*a):
        r=a[0]
        for b in a[1:]: r=s.m1('MULTIPLY',r,b)
        return r
    def add(s,a,b): return s.m1('ADD',a,b)
    def inv(s,a): return s.m1('SUBTRACT',1.,a)
    def mx(s,*a):
        r=a[0]
        for b in a[1:]: r=s.m1('MAXIMUM',r,b)
        return r
    def ss(s,x,a,b,lo=0.,hi=1.):
        if a>b: a,b,lo,hi=b,a,hi,lo
        r=s.n('MapRange',interpolation_type='SMOOTHSTEP'); s.put(r.inputs[0],x); 
        for i,v in zip((1,2,3,4),(a,b,lo,hi)): r.inputs[i].default_value=v
        return r.outputs[0]
    def mix(s,a,b,f,mode='MIX'):
        x=s.n('Mix',data_type='RGBA',blend_type=mode); I=[i for i in x.inputs if i.enabled]; s.put(I[0],f); s.put(I[1],a); s.put(I[2],b); return [o for o in x.outputs if o.enabled][0]
    def mixf(s,a,b,f):
        x=s.n('Mix',data_type='FLOAT'); I=[i for i in x.inputs if i.enabled]; s.put(I[0],f); s.put(I[1],a); s.put(I[2],b); return [o for o in x.outputs if o.enabled][0]
    def vm(s,op,a,b=None,sc=None):
        x=s.n('VectorMath',operation=op); s.put(x.inputs[0],a); s.put(x.inputs[1],b)
        if sc is not None: s.put(x.inputs['Scale'],sc)
        return x.outputs['Value' if op in('LENGTH','DOT_PRODUCT','DISTANCE') else 'Vector']
    def xyz(s,x=0.,y=0.,z=0.): c=s.n('CombineXYZ'); s.put(c.inputs[0],x);s.put(c.inputs[1],y);s.put(c.inputs[2],z); return c.outputs[0]
    def sep(s,v): c=s.n('SeparateXYZ'); s.put(c.inputs[0],v); return c.outputs
    def noise(s,v,sc,det=3.,rough=.55,dist=0.,col=False):
        x=s.n('TexNoise'); s.put(x.inputs['Vector'],v); x.inputs['Scale'].default_value=sc; x.inputs['Detail'].default_value=det; x.inputs['Roughness'].default_value=rough; x.inputs['Distortion'].default_value=dist; return x.outputs[1 if col else 0]
    def white(s,v,col=False): x=s.n('TexWhiteNoise'); s.put(x.inputs[0],v); return x.outputs[1 if col else 0]
    # cached inputs
    def c(s,k,f):
        if k not in s._c: s._c[k]=f()
        return s._c[k]
    @property
    def uv(s): return s.c('uv',lambda:s.n('UVMap',uv_map='UVMap').outputs[0])
    @property
    def pos(s): return s.c('pos',lambda:s.n('NewGeometry').outputs['Position'])
    @property
    def nrm(s): return s.c('nrm',lambda:s.sep(s.n('NewGeometry').outputs['Normal'])[2])
    @property
    def oi(s): return s.c('oi',lambda:s.n('ObjectInfo').outputs)
    @property
    def wx(s): return s.c('wx',lambda:s.sep(s.n('Attribute',attribute_name='wx').outputs['Vector']))
    @property
    def rnd(s): return s.oi['Random']
    def uvo(s): return s.c('uvo',lambda:s.vm('ADD',s.uv,s.xyz(s.mul(s.rnd,37.3),0.,0.)))       # per-object horizontal shift
    def tex(s,n,scale=1.,vec=None,off=(0,0),what=('diff','rough','nor'),proj=None):
        d=META[n]['dim']; k=(1000./d[0]/scale,1000./d[1]/scale); out={}
        mp=s.n('Mapping'); s.put(mp.inputs['Vector'],vec if vec is not None else s.uvo()); mp.inputs['Scale'].default_value=(k[0],k[1],k[0]); mp.inputs['Location'].default_value=(off[0],off[1],0)
        for w in what:
            t=s.n('TexImage'); t.image=img(n,w,w!='diff'); t.interpolation='Linear'
            if proj: t.projection='BOX'; t.projection_blend=.35
            s.l(mp.outputs[0],t.inputs[0]); out[w]=t.outputs[0]
        return out
    def nmap(s,col,strength=1.): x=s.n('NormalMap',uv_map='UVMap'); s.put(x.inputs['Color'],col); s.put(x.inputs['Strength'],strength); return x.outputs[0]
    def bump(s,h,strength=.3,dist=.02,nor=None): x=s.n('Bump'); s.put(x.inputs['Height'],h); s.put(x.inputs['Strength'],strength); x.inputs['Distance'].default_value=dist; s.put(x.inputs['Normal'],nor); return x.outputs[0]
    def hsv(s,c,h=.5,sa=1.,v=1.): x=s.n('HueSaturation'); s.put(x.inputs['Hue'],h); s.put(x.inputs['Saturation'],sa); s.put(x.inputs['Value'],v); s.put(x.inputs['Color'],c); return x.outputs[0]
    def out(s,col,rough,nor=None,spec=.35,metal=0.,**k):
        s.put(s.p.inputs['Base Color'],col); s.put(s.p.inputs['Roughness'],rough); s.put(s.p.inputs['Normal'],nor); s.put(s.p.inputs['Specular IOR Level'],spec); s.put(s.p.inputs['Metallic'],metal)
        for a,b in k.items(): s.put(s.p.inputs[a.replace('_',' ')],b)
        return s.m

def weather(b,col,rough,nor,damp=1.,streak=1.,crust=1.,moss=1.,var=.22,soot=1.):
    """shared ageing layers: macro tone drift, rain streaks, black gypsum crust, rising damp, moss, soot"""
    H,Tt,So=b.wx[0],b.wx[1],b.wx[2]; u=b.sep(b.uvo())
    n1=b.noise(b.pos,.11,4.); n2=b.noise(b.pos,1.3,5.,.62)
    st=b.noise(b.xyz(b.mul(u[0],1.9),b.mul(u[1],.085),b.mul(b.rnd,50.)),1.,5.,.6)
    col=b.mix(col,b.mix((1-var*1.5,1-var*1.55,1-var*1.6),(1+var,1+var*.92,1+var*.75),b.ss(n1,.32,.68)),1.,'MULTIPLY')
    led=b.ss(Tt,7.,.1); run=b.mul(b.ss(st,.50,.70),b.add(.22,b.mul(led,.78)),streak)
    col=b.mix(col,b.mix(col,(.30,.285,.27),.92,'MULTIPLY'),b.mul(run,.82))                       # dirty water runs
    lime=b.mul(b.ss(st,.36,.27),b.ss(Tt,3.5,.2),.17*streak); col=b.mix(col,(.50,.47,.40),lime)      # pale lime bleeding from joints
    cr=b.mul(b.ss(b.add(b.mul(n1,.55),b.mul(n2,.45)),.53,.66),b.ss(Tt,14.,.5,.25,1.),crust); col=b.mix(col,(.055,.05,.046),b.mul(cr,.62))
    dm=b.mul(b.ss(b.add(H,b.mul(b.m1('SUBTRACT',n2,.5),2.6)),1.7,.05),damp); col=b.mix(col,b.mix(col,(.42,.42,.36),1.,'MULTIPLY'),dm)
    up=b.ss(b.nrm,.35,.85); ms=b.mul(b.mx(b.mul(dm,b.ss(n2,.50,.62)),b.mul(up,b.ss(n2,.42,.58),.85)),moss); col=b.mix(col,b.mix((.040,.047,.018),(.090,.092,.036),n2),b.mul(ms,.68))
    if soot: col=b.mix(col,(.018,.016,.015),b.mul(So,b.ss(n2,.25,.7,.35,1.),.85*soot))
    rough=b.mixf(rough,.55,b.mul(dm,.6)); return col,rough,nor,dict(n1=n1,n2=n2,st=st,dm=dm,run=run)

def patch_mask(b,sx=2.7,sy=1.7,amt=.12,edge=.5):
    """irregular rectangular areas where masonry has been rebuilt"""
    w=b.vm('ADD',b.uvo(),b.vm('SCALE',b.vm('SUBTRACT',b.noise(b.uvo(),1.1,3.,col=True),(.5,.5,.5)),None,sc=edge)); c=b.vm('FLOOR',b.vm('MULTIPLY',w,(1/sx,1/sy,0))); return b.m1('GREATER_THAN',b.white(b.vm('ADD',c,b.xyz(b.mul(b.rnd,91.),0,0))),1-amt)

def stone(name,t1,t2,s1=1.,s2=1.,tint=(1,1,1),tint2=(1,1,1),amt=.14,nor=1.15,sat=1.,blend=(.5,.6),obj=False,**k):
    b=B(name); a=b.tex(t1,s1); c=b.tex(t2,s2,off=(.37,.21)); a2=b.tex(t1,s1*1.13,off=(.51,.33))
    big=b.noise(b.pos,.23,3.); f=b.ss(big,blend[0]-.012,blend[0]+.012)                                 # break the tiling with an offset sample
    col=b.mix(a['diff'],a2['diff'],f); ro=b.mixf(a['rough'],a2['rough'],f); no=b.mix(a['nor'],a2['nor'],f); col=b.mix(col,tint,1.,'MULTIPLY')
    p=b.mx(patch_mask(b,amt=amt),b.ss(big,blend[1],blend[1]+.02)); col=b.mix(col,b.mix(c['diff'],tint2,1.,'MULTIPLY'),p); ro=b.mixf(ro,c['rough'],p); no=b.mix(no,c['nor'],p)
    if sat!=1.: col=b.hsv(col,.5,sat)
    if obj: col=b.mix(col,b.oi['Color'],.55,'MULTIPLY')
    col,ro,_,i=weather(b,col,ro,None,**k); return b.out(col,ro,b.nmap(no,nor))

def build():
    M={}
    def reg(n,m): M[n]=m
    reg('castle',stone('castle','yellow_stone_wall','white_sandstone_bricks_03',1.25,1.1,(.67,.62,.54),(.60,.55,.46),amt=.09,sat=.74,blend=(.5,.66)))
    reg('keep',stone('keep','white_sandstone_bricks_03','yellow_stone_wall',1.4,1.25,(.61,.56,.48),(.68,.62,.54),amt=.10,sat=.78,blend=(.48,.62),crust=1.25))
    reg('wallstone',stone('wallstone','medieval_blocks_05','castle_wall_slates',1.3,1.1,(.64,.62,.58),(.78,.74,.67),amt=.16,sat=.60,blend=(.5,.57),damp=1.1,crust=1.2))
    reg('cath',stone('cath','white_sandstone_blocks_02','sandstone_blocks_04',1.5,1.1,(.60,.57,.51),(.60,.57,.52),amt=.08,sat=.82,blend=(.5,.66),streak=1.25,crust=1.35,moss=.6))
    reg('ashlar',stone('ashlar','sandstone_blocks_04','large_sandstone_blocks_01',.8,1.,(.58,.56,.52),(.66,.63,.57),amt=.16,nor=1.2,sat=.62,blend=(.5,.60),streak=1.2,crust=1.3))
    reg('stoneA',stone('stoneA','yellow_stone_wall','old_stone_wall',1.05,1.,(.86,.80,.70),(.95,.90,.82),amt=.10,sat=.80,obj=True))
    reg('stoneB',stone('stoneB','castle_brick_01','yellow_stone_wall',1.1,1.,(.86,.76,.66),(.80,.74,.64),amt=.14,sat=.72,obj=True))
    reg('stoneC',stone('stoneC','castle_wall_slates','medieval_blocks_05',1.,1.,(.98,.90,.78),(.72,.66,.58),amt=.12,sat=.85,obj=True))
    reg('stoneD',stone('stoneD','old_stone_wall','castle_wall_slates',1.,1.,(1.05,.95,.82),(.9,.84,.74),amt=.1,obj=True))
    # ---- lime plaster with spalled patches
    b=B('plaster'); p=b.tex('plastered_wall',1.); q=b.tex('old_stone_wall',1.); w=b.tex('worn_mossy_plasterwall',1.2,what=('diff',))
    col=b.mix((.80,.76,.68),b.oi['Color'],1.,'MULTIPLY'); g=b.n('RGBToBW'); b.l(w['diff'],g.inputs[0]); col=b.mix(col,b.mix((.52,.48,.42),(1.12,1.1,1.06),b.ss(g.outputs[0],.12,.52)),.75,'MULTIPLY')
    n=b.noise(b.vm('ADD',b.uvo(),b.xyz(0,0,b.mul(b.rnd,30.))),.9,6.,.6); bias=b.add(n,b.add(b.mul(b.ss(b.wx[0],2.6,.2),.13),b.mul(b.rnd,.05)))
    ho=b.ss(bias,.665,.672); rim=b.mul(b.ss(bias,.625,.665),b.inv(ho)); col=b.mix(col,b.mix(col,(.60,.52,.42),1.,'MULTIPLY'),rim); col=b.mix(col,b.mix(q['diff'],(.78,.68,.56),1.,'MULTIPLY'),ho)
    col,ro,_,i=weather(b,col,b.mixf(p['rough'],q['rough'],ho),None,streak=1.15,crust=.55,moss=.8,var=.13)
    cr=b.noise(b.uvo(),7.,4.,.65); nn=b.bump(b.add(b.mul(ho,-1.),b.mul(cr,.22)),.55,.035,b.nmap(b.mix(p['nor'],q['nor'],ho),.9)); reg('plaster',b.out(col,ro,nn,spec=.2))
    # ---- woods
    def wood(name,t,sc,tint,var=.35,sat=.6,grey=.35,st=.8):
        b=B(name); a=b.tex(t,sc); r=b.white(b.vm('FLOOR',b.vm('SCALE',b.uv,None,sc=.45))); c=b.hsv(a['diff'],.5,sat); c=b.mix(c,tint,1.,'MULTIPLY'); c=b.mix(c,b.mix(b.xyz(1-var,1-var,1-var),b.xyz(1+var,1+var,1+var),b.m1('FRACT',b.add(r,b.mul(b.rnd,3.)))),1.,'MULTIPLY')
        n=b.noise(b.pos,.8,3.); c=b.mix(c,(.27,.25,.225),b.mul(b.ss(n,.42,.68),grey)); dm=b.ss(b.wx[0],1.,.0); c=b.mix(c,b.mix(c,(.45,.45,.4),1.,'MULTIPLY'),dm); c=b.mix(c,(.018,.016,.014),b.mul(b.wx[2],.7)); return b.out(c,b.mixf(a['rough'],.8,.5),b.nmap(a['nor'],st),spec=.25)
    reg('timber',wood('timber','rough_wood',2.4,(.56,.46,.37),st=1.1,grey=.34)); reg('timber_lt',wood('timber_lt','rough_wood',2.4,(.85,.70,.55),st=1.1,grey=.45)); reg('plank',wood('plank','old_planks_02',1.,(.70,.58,.46))); reg('roughwood',wood('roughwood','weathered_brown_planks',1.,(.85,.74,.62)))
    reg('door',wood('door','medieval_wood',.9,(.92,.66,.46),grey=.18)); reg('shutterwood',wood('shutterwood','weathered_planks',.8,(.62,.50,.40)))
    b=B('shutpaint'); a=b.tex('weathered_planks',.8); n=b.noise(b.uvo(),6.,5.,.7); rr=b.white(b.xyz(b.mul(b.rnd,33.),0,0)); pc=b.mix(b.mix((.055,.085,.075),(.16,.045,.032),b.ss(rr,.45,.5)),(.07,.075,.10),b.ss(rr,.75,.8)); c=b.mix(pc,b.hsv(a['diff'],.5,.6,.62),b.ss(n,.42,.70,.12,.95)); reg('shutpaint',b.out(c,.75,b.nmap(a['nor'],1.),spec=.25))
    # ---- roofs
    def roof(name,t,sc,lo,hi,sat,li=.5,mossy=.6,nor=1.,spec=.25,streak=.6):
        b=B(name); a=b.tex(t,sc); a2=b.tex(t,sc,off=(.413,.25)); n1=b.noise(b.pos,.16,3.); n2=b.noise(b.pos,.9,5.,.65); f=b.ss(n1,.49,.51)
        c=b.hsv(b.mix(a['diff'],a2['diff'],f),b.add(.503,b.mul(b.white(b.xyz(b.mul(b.rnd,13.),0,0)),.022)),sat); r=b.rnd; u=b.sep(b.uvo())
        c=b.mix(c,b.mix(lo,hi,r),1.,'MULTIPLY'); cell=b.white(b.vm('FLOOR',b.vm('MULTIPLY',b.uvo(),(5.77,4.,0)))); c=b.mix(c,b.mix((.55,.55,.56),(1.42,1.36,1.25),cell),.75,'MULTIPLY')
        c=b.mix(c,b.mix((.62,.60,.58),(1.2,1.17,1.1),b.ss(n1,.3,.7)),1.,'MULTIPLY'); s=b.noise(b.xyz(b.mul(u[0],1.3),b.mul(u[1],.10),b.mul(r,40.)),1.,4.); c=b.mix(c,b.mix(c,(.36,.35,.33),1.,'MULTIPLY'),b.mul(b.ss(s,.5,.68),streak))
        c=b.mix(c,(.33,.32,.25),b.mul(b.ss(n2,.60,.72),li)); mm=b.mul(b.ss(b.add(n2,b.mul(b.ss(b.wx[1],1.,5.),.10)),.56,.68),b.ss(b.white(b.xyz(b.mul(r,77.),0,0)),.35,.8,.15,1.),mossy); c=b.mix(c,b.mix((.045,.055,.018),(.11,.11,.035),cell),mm)
        return b.out(c,b.mixf(b.mixf(a['rough'],.9,.35),.95,mm),b.nmap(b.mix(a['nor'],a2['nor'],f),nor),spec=spec)
    reg('roof_tile',roof('roof_tile','clay_roof_tiles_03',2.0/2.6,(.38,.33,.27),(.92,.82,.62),.52)); reg('roof_moss',roof('roof_moss','roof_3',1.,(.70,.50,.42),(.95,.76,.62),.72,mossy=.4)); reg('roof_pan',roof('roof_pan','roof_09',.55,(.75,.6,.5),(1.,.85,.7),.8))
    reg('roof_shingle',roof('roof_shingle','roof_slates_02',1.,(.42,.38,.34),(.78,.70,.62),.8,mossy=.8,li=.35)); reg('roof_slate',roof('roof_slate','grey_roof_01',.62,(.72,.80,.95),(1.15,1.2,1.3),.8,mossy=.35,li=.42,spec=.5,streak=.4)); reg('roof_thatch',roof('roof_thatch','reed_roof_03',1.,(.55,.50,.42),(1.,.9,.72),.8,nor=1.3,mossy=.7))
    b=B('lead'); n=b.noise(b.pos,1.2,5.); reg('lead',b.out(b.mix((.13,.145,.15),(.30,.32,.32),n),.55,b.bump(n,.2,.02),metal=.4))
    # ---- metal / glass / void
    b=B('iron'); a=b.tex('rusty_metal_02',.7); n=b.noise(b.pos,6.,4.); reg('iron',b.out(b.mix((.028,.026,.025),b.mix(a['diff'],(.5,.42,.36),1.,'MULTIPLY'),b.ss(n,.42,.66)),b.mixf(.5,.9,n),b.nmap(a['nor'],.6),metal=.35))
    b=B('gold'); n=b.noise(b.pos,3.,4.); reg('gold',b.out(b.mix((.55,.33,.09),(.86,.58,.2),n),b.mixf(.45,.25,n),metal=1.))
    b=B('dark'); reg('dark',b.out((.006,.005,.004),.95,spec=.05))
    def glass(name,emit=None,stain=False):
        b=B(name); u=b.sep(b.uv); s=.13 if not stain else .22; p=b.m1('DIVIDE',b.add(u[0],b.mul(u[1],.62)),s); q=b.m1('DIVIDE',b.m1('SUBTRACT',u[0],b.mul(u[1],.62)),s); fp,fq=b.m1('FRACT',p),b.m1('FRACT',q)
        lead=b.mx(b.m1('LESS_THAN',fp,.09),b.m1('LESS_THAN',fq,.09)); cell=b.xyz(b.m1('FLOOR',p),b.m1('FLOOR',q),b.mul(b.rnd,99.)); r=b.white(cell,True); rf=b.white(cell)
        g=(.018,.022,.018) if not stain else b.mix(b.hsv((.35,.05,.06),b.add(.5,b.mul(rf,.75)),1.,.35),(.01,.01,.012),.45); col=b.mix(g,(.05,.05,.05),lead); geo=b.n('NewGeometry'); nn=b.vm('NORMALIZE',b.vm('ADD',geo.outputs['Normal'],b.vm('SCALE',b.vm('SUBTRACT',r,(.5,.5,.5)),None,sc=.09)))
        k={}
        if emit: k=dict(Emission_Color=b.mix(b.mix((1.,.36,.07),(1.,.50,.14),rf),(0,0,0),lead),Emission_Strength=b.mul(emit,b.ss(b.noise(b.uv,.9,2.),.3,.7,.35,1.)))
        return b.out(col,b.mixf(.10,.7,lead),nn,spec=.6,**k)
    reg('glass',glass('glass')); reg('glasslit',glass('glasslit',1.5)); reg('stained',glass('stained',stain=True))
    interiors(reg)
    # ---- textiles
    def cloth(name,c1,obj=False):
        b=B(name); n=b.noise(b.pos,2.2,4.); u=b.sep(b.uv); weave=b.mul(b.m1('SINE',b.mul(u[0],2400.)),b.m1('SINE',b.mul(u[1],2400.))); c=b.mix(c1 if not obj else b.oi['Color'],(.42,.40,.36),b.mul(b.ss(n,.45,.75),.35),'MULTIPLY'); return b.out(c,.92,b.bump(b.add(b.mul(n,1.),b.mul(weave,.012)),.25,.03),spec=.1,Sheen_Weight=.2)
    for n,c in dict(cloth_blue=(.022,.045,.105),cloth_red=(.115,.030,.024),cloth_ochre=(.33,.20,.07),cloth_linen=(.29,.245,.18),cloth_green=(.05,.10,.045),cloth_brown=(.12,.07,.04),cloth_grey=(.14,.13,.12),cloth_royal=(.012,.032,.105),wool_blue=(.030,.045,.070),wool_red=(.105,.032,.026),wool_green=(.040,.058,.032),wool_brown=(.085,.055,.036),wool_grey=(.10,.095,.09),wool_ochre=(.21,.135,.06),wool_dark=(.030,.026,.024),hay=(.45,.33,.12),leather=(.10,.055,.03),soil=(.05,.035,.022)).items(): reg(n,cloth(n,c))
    b=B('ivy'); u=b.sep(b.uv); r=b.white(b.vm('FLOOR',b.vm('SCALE',b.uv,None,sc=1.))); geo=b.n('NewGeometry'); ri=geo.outputs['Random Per Island']; c=b.mix((.022,.045,.012),(.075,.115,.028),ri); c=b.mix(c,(.20,.07,.025),b.mul(b.ss(ri,.86,.97),b.ss(b.noise(b.pos,.4,2.),.5,.6))); reg('ivy',b.out(c,.5,spec=.4,Subsurface_Weight=0.))
    b=B('smoke'); u=b.sep(b.uv); x=b.m1('ABSOLUTE',b.m1('SUBTRACT',b.mul(u[0],2.),1.)); n=b.noise(b.vm('ADD',b.pos,b.xyz(0,0,0)),.42,5.,.62,.6); a=b.mul(b.ss(x,1.,.15),b.ss(b.add(n,b.mul(u[1],-.10)),.40,.72),b.ss(u[1],0.,.05),b.ss(u[1],1.,.35)); lw=b.n('LayerWeight'); lw.inputs[0].default_value=.5; a=b.mul(a,b.ss(lw.outputs['Facing'],.97,.6),.58); reg('smoke',b.out((.62,.62,.64),1.,spec=0.,Alpha=a))
    b=B('ruststain'); u=b.sep(b.uv); n=b.noise(b.xyz(b.mul(u[0],11.),b.mul(u[1],.7),b.mul(b.rnd,30.)),1.,4.,.6); a=b.mul(b.ss(n,.46,.66),b.ss(u[1],0.,.85),b.ss(b.m1('ABSOLUTE',b.m1('SUBTRACT',b.mul(u[0],2.),1.)),1.,.6),.72); reg('ruststain',b.out(b.mix((.13,.045,.014),(.045,.022,.012),n),.9,spec=.1,Alpha=a))
    b=B('flame'); reg('flame',b.out((.1,.03,.01),.9,Emission_Color=(1.,.42,.10),Emission_Strength=14.))
    # ---- people: skin with painted lips, brows and cheeks (wx carries the masks), hair, eyes
    b=B('skin'); n=b.noise(b.pos,38.,4.); m_=b.sep(b.n('Attribute',attribute_name='wx').outputs['Vector']); isf=b.m1('LESS_THAN',m_[0],2.); c=b.mix((.36,.205,.140),(.44,.262,.185),n); lp_=b.mul(m_[0],isf); br_=b.mul(m_[1],isf); ck=b.mul(m_[2],isf); c=b.mix(c,(.36,.105,.085),b.mul(lp_,.8)); c=b.mix(c,(.09,.055,.035),b.mul(br_,.75)); c=b.mix(c,(.50,.19,.13),b.mul(ck,.45)); reg('skin',b.out(c,.48,b.bump(n,.12,.002),spec=.35,Subsurface_Weight=.12,Subsurface_Radius=(.012,.004,.002)))
    for n_,c1,c2 in(('hair_dark',(.012,.009,.007),(.045,.030,.020)),('hair_brown',(.045,.024,.012),(.13,.070,.034)),('hair_fair',(.17,.105,.045),(.36,.24,.11)),('hair_grey',(.14,.13,.12),(.36,.34,.31))): b=B(n_); q=b.sep(b.pos); st=b.noise(b.xyz(b.mul(q[0],120.),b.mul(q[1],120.),b.mul(q[2],9.)),1.,3.); reg(n_,b.out(b.mix(c1,c2,st),.5,b.bump(st,.5,.004),spec=.4))
    b=B('steel'); n=b.noise(b.pos,14.,4.); reg('steel',b.out(b.mix((.20,.20,.205),(.36,.36,.36),n),b.mixf(.36,.60,n),metal=.92)); b=B('eyewhite'); reg('eyewhite',b.out((.62,.58,.54),.18,spec=.5)); b=B('eyeiris'); reg('eyeiris',b.out((.045,.032,.022),.08,spec=.6))
    # ---- paving
    def pave(name,t1,t2,s1=1.,s2=1.,tint=(1,1,1),wet=1.,nor=1.3,mudk=.5):
        b=B(name); a=b.tex(t1,s1); c=b.tex(t2,s2,off=(.2,.6)); m=b.tex('brown_mud_leaves_01',1.4); n1=b.noise(b.pos,.13,4.); n2=b.noise(b.pos,.8,5.,.6); f=b.ss(n1,.52,.545); col=b.mix(b.mix(a['diff'],c['diff'],f),tint,1.,'MULTIPLY'); ro=b.mixf(a['rough'],c['rough'],f); no=b.mix(a['nor'],c['nor'],f)
        md=b.mul(b.ss(b.add(n2,b.mul(b.wx[2],.22)),.60,.72),mudk); col=b.mix(col,b.mix(m['diff'],(.62,.55,.46),1.,'MULTIPLY'),md); no=b.mix(no,m['nor'],md)
        col=b.mix(col,b.mix((.66,.64,.60),(1.12,1.08,1.),n1),1.,'MULTIPLY'); col=b.mix(col,(.05,.055,.02),b.mul(b.ss(b.wx[2],.55,1.),b.ss(n2,.45,.6),.6))
        w=b.mul(b.ss(b.add(b.noise(b.pos,.33,4.),b.mul(b.wx[2],.08)),.56,.63),wet); g=b.n('RGBToBW'); b.l(a['diff'],g.inputs[0]); pd=b.mul(b.ss(w,.55,.95),b.ss(g.outputs[0],.36,.18,.55,1.)); col=b.mix(col,b.mix(col,(.40,.39,.38),1.,'MULTIPLY'),w); ro=b.mixf(b.mixf(ro,.30,w),.045,pd); return b.out(col,ro,b.nmap(no,b.mixf(b.mixf(nor,nor*.7,w),.05,pd)),spec=.45)
    reg('cobble',pave('cobble','cobblestone_floor_04','cobblestone_05',1.25,1.05,(1.0,.94,.85))); reg('flag',pave('flag','monastery_stone_floor','cobblestone_floor_08',1.6,1.2,(1.02,1.10,1.10),wet=.75,mudk=.25)); reg('stairstone',pave('stairstone','large_sandstone_blocks_01','sandstone_blocks_04',.8,.7,(.86,.82,.75),wet=.55,nor=1.,mudk=.35)); reg('dirt',pave('dirt','brown_mud_leaves_01','grassy_cobblestone',1.6,1.4,(.82,.72,.6),mudk=.8))
    # ---- terrain: triplanar grass / mud / rock by slope and by the 'gm' attribute (urban, near street, -)
    b=B('terrain'); g=b.sep(b.n('Attribute',attribute_name='gm').outputs['Vector']); P=b.pos; gr=b.tex('leafy_grass',1.6,P,proj=1,what=('diff','nor')); g2=b.tex('aerial_grass_rock',1.,P,proj=1,what=('diff',)); mu=b.tex('brown_mud_leaves_01',1.7,P,proj=1,what=('diff','nor')); rk=b.tex('rock_face_03',2.6,P,proj=1,what=('diff','nor')); r2=b.tex('cliff_side',4.6,P,proj=1,what=('diff',)); cb=b.tex('grassy_cobblestone',1.2,P,proj=1,what=('diff',))
    n1=b.noise(P,.05,5.); n2=b.noise(P,.5,5.,.62); grass=b.mix(b.mix(gr['diff'],(.80,.80,.52),1.,'MULTIPLY'),b.mix(g2['diff'],(.95,.9,.65),1.,'MULTIPLY'),b.ss(n1,.35,.65,.25,.85)); grass=b.mix(grass,b.mix((.6,.58,.45),(1.25,1.15,.85),n2),1.,'MULTIPLY')
    grass=b.mix(b.hsv(grass,.525,.85,.80),(.55,.72,.42),.55,'MULTIPLY'); vo=b.n('TexVoronoi'); vo.inputs['Scale'].default_value=.0105; b.put(vo.inputs['Vector'],b.vm('ADD',P,b.vm('SCALE',b.noise(P,.012,2.,col=True),None,sc=26.))); vc=b.sep(vo.outputs['Color']); q=b.sep(P); an=b.mul(b.m1('FLOOR',b.mul(vc[0],5.)),.63); cr_=b.add(b.mul(q[0],b.m1('COSINE',an)),b.mul(q[1],b.m1('SINE',an))); strip=b.white(b.xyz(b.m1('FLOOR',b.mul(cr_,.10)),b.mul(vc[1],99.),0)); furrow=b.m1('SINE',b.mul(cr_,4.2)); fc=b.mix(b.mix((.060,.078,.022),(.17,.135,.055),b.ss(strip,.35,.75)),(.075,.050,.032),b.ss(strip,.80,.84)); fc=b.mix(fc,b.mix((.78,.78,.78),(1.18,1.16,1.1),b.ss(furrow,-1.,1.)),.8,'MULTIPLY'); fc=b.mix(fc,b.mix((.7,.7,.7),(1.25,1.25,1.2),n2),1.,'MULTIPLY')
    fm=b.mul(b.ss(b.nrm,.955,.985),b.ss(b.vm('LENGTH',b.vm('SUBTRACT',P,(0,40,20))),430.,520.),b.ss(b.noise(P,.0035,3.),.44,.47),b.m1('LESS_THAN',g[0],.05)); grass=b.mix(grass,fc,fm)
    mud=b.mix(b.mix(mu['diff'],(.75,.66,.55),1.,'MULTIPLY'),b.mix(cb['diff'],(.7,.62,.54),1.,'MULTIPLY'),b.ss(n2,.5,.56)); um=b.ss(b.add(g[0],b.mul(b.m1('SUBTRACT',n2,.5),.9)),.42,.62); col=b.mix(grass,mud,um)
    ln=b.sep(P); band=b.noise(b.xyz(b.mul(ln[0],.05),b.mul(ln[1],.05),b.mul(ln[2],.55)),1.,4.); rock=b.mix(b.mix(b.hsv(rk['diff'],.5,.55),(1.0,.95,.86),1.,'MULTIPLY'),b.mix(b.hsv(r2['diff'],.5,.42),(1.05,1.0,.92),1.,'MULTIPLY'),b.ss(n1,.4,.6)); rock=b.mix(rock,b.mix((.45,.43,.40),(1.3,1.2,1.05),b.ss(band,.35,.62)),.85,'MULTIPLY'); rock=b.mix(rock,(.07,.08,.03),b.mul(b.ss(n2,.56,.68),.55))
    sl=b.ss(b.add(b.nrm,b.mul(b.m1('SUBTRACT',n2,.5),.35)),.80,.68); col=b.mix(col,rock,sl); bh=b.n('RGBToBW'); b.l(col,bh.inputs[0]); wt=b.ss(ln[2],1.6,.2); col=b.mix(col,b.mix(col,(.35,.33,.30),1.,'MULTIPLY'),wt); reg('terrain',b.out(col,b.mixf(.92,.45,wt),b.bump(b.add(b.mul(bh.outputs[0],1.),b.mul(n2,.25)),.8,.12),spec=.25))
    # ---- far country: forest / meadow / limestone / snow by height and slope
    b=B('farland'); P=b.pos; z=b.sep(P)[2]; n1=b.noise(P,.0016,6.,.62); n2=b.noise(P,.012,5.,.65); up=b.nrm
    vo=b.n('TexVoronoi'); vo.inputs['Scale'].default_value=.0055; b.put(vo.inputs['Vector'],P); vc=b.sep(vo.outputs['Color']); mead=b.mix(b.mix((.050,.068,.022),(.080,.092,.032),n2),b.mix((.13,.115,.05),(.07,.052,.034),vc[1]),b.ss(vc[0],.55,.6,0.,.8)); wood=b.mix((.014,.022,.010),(.032,.042,.018),n2); col=b.mix(mead,wood,b.ss(b.add(n1,b.mul(b.ss(z,60.,420.),.25)),.50,.56)); rk=b.mix((.20,.19,.175),(.36,.34,.32),n2); col=b.mix(col,rk,b.mx(b.ss(up,.80,.64),b.ss(b.add(z,b.mul(n1,500.)),900.,1180.))); sn=b.mul(b.ss(b.add(z,b.mul(n2,500.)),1050.,1350.),b.ss(up,.42,.66)); col=b.mix(col,(.80,.83,.88),sn); reg('farland',b.out(col,.95,b.bump(n2,.6,14.),spec=.1))
    # ---- river
    b=B('water'); P=b.pos; q=b.sep(P); w1=b.noise(b.xyz(b.mul(q[0],.35),b.mul(q[1],.9),0),1.,3.,.55,.6); w2=b.noise(P,2.4,3.,.6); w3=b.noise(P,.045,3.); amp=b.ss(w3,.38,.66,.25,1.); reg('water',b.out(b.mix((.012,.022,.018),(.030,.040,.028),w3),.055,b.bump(b.add(b.mul(w1,1.),b.mul(w2,.22)),b.mul(amp,.28),.12),spec=.55))
    return M

def interiors(reg):
    """dressed interior stone, floors, gilding, and windows that glow from within and tint the sunlight they let through"""
    def indoor(name,t,sc,tint,sat=.6,nor=.6,var=.10,spec=.25,ro_=None):
        b=B(name); a=b.tex(t,sc,vec=b.uv); a2=b.tex(t,sc*1.11,vec=b.uv,off=(.41,.23)); n1=b.noise(b.pos,.16,4.); n2=b.noise(b.pos,1.1,5.,.6); f=b.ss(n1,.485,.515); c=b.hsv(b.mix(a['diff'],a2['diff'],f),.5,sat); c=b.mix(c,tint,1.,'MULTIPLY'); c=b.mix(c,b.mix((1-var*1.6,)*3,(1+var,)*3,b.ss(n1,.3,.7)),1.,'MULTIPLY'); c=b.mix(c,b.mix(c,(.62,.58,.52),1.,'MULTIPLY'),b.mul(b.ss(n2,.54,.72),.55)); c=b.mix(c,(.03,.026,.022),b.mul(b.wx[2],b.ss(n2,.3,.7),.8)); reg(name,b.out(c,ro_ or .82,b.nmap(b.mix(a['nor'],a2['nor'],f),nor),spec=spec))
    indoor('intstone','sandstone_blocks_04',1.3,(.98,.92,.80),sat=.42,nor=.9); indoor('vaultstone','white_sandstone_blocks_02',.62,(1.0,.96,.86),sat=.36,nor=.5,var=.10); indoor('hallplaster','plastered_wall',1.4,(1.10,.98,.80),sat=.7,nor=.8,var=.16); indoor('gildstone','sandstone_blocks_04',1.1,(1.06,.94,.74),sat=.6,nor=.4); indoor('sootstone','castle_brick_01',.8,(.16,.13,.11),sat=.3,nor=1.)
    def polished(name,c1,c2,ro=.22):
        b=B(name); n=b.noise(b.pos,1.4,7.,.62,2.2); v=b.noise(b.pos,.5,5.,.6,3.); c=b.mix(c1,c2,b.ss(n,.35,.65)); c=b.mix(c,(.62,.58,.50),b.mul(b.ss(b.m1('ABSOLUTE',b.m1('SUBTRACT',v,.5)),.022,.0),.45)); reg(name,b.out(c,b.mixf(ro,ro+.25,n),spec=.5))
    polished('marble',(.52,.47,.39),(.66,.61,.52),.28); polished('marbledark',(.030,.034,.036),(.085,.085,.080),.14)
    # tiled pavement: large squares with a dark diagonal inlay and worn walkways
    b=B('floortile'); u=b.sep(b.uv); t=.62; p=b.m1('DIVIDE',u[0],t); q=b.m1('DIVIDE',u[1],t); fp,fq=b.m1('FRACT',p),b.m1('FRACT',q); d1=b.add(b.m1('ABSOLUTE',b.m1('SUBTRACT',fp,.5)),b.m1('ABSOLUTE',b.m1('SUBTRACT',fq,.5))); cellv=b.xyz(b.m1('FLOOR',p),b.m1('FLOOR',q),0); r=b.white(cellv); r2=b.white(b.vm('ADD',cellv,b.xyz(b.m1('GREATER_THAN',d1,.5),7.,3.))); inl=b.m1('GREATER_THAN',d1,.5); mort=b.mx(b.m1('LESS_THAN',b.m1('ABSOLUTE',b.m1('SUBTRACT',d1,.5)),.013),b.m1('GREATER_THAN',b.mx(b.m1('ABSOLUTE',b.m1('SUBTRACT',fp,.5)),b.m1('ABSOLUTE',b.m1('SUBTRACT',fq,.5))),.489)); n=b.noise(b.pos,2.6,6.,.62); big=b.noise(b.pos,.30,3.)
    c=b.mix(b.mix((.34,.30,.24),(.45,.41,.33),r2),b.mix((.105,.098,.090),(.18,.115,.085),r2),inl); c=b.mix(c,b.mix((.70,.68,.64),(1.16,1.14,1.10),n),1.,'MULTIPLY'); c=b.mix(c,(.05,.042,.034),b.mul(mort,.85)); c=b.mix(c,b.mix(c,(.66,.62,.56),1.,'MULTIPLY'),b.ss(big,.45,.7)); ro=b.add(b.mixf(.16,.46,b.ss(n,.35,.7)),b.mul(mort,.4)); reg('floortile',b.out(c,ro,b.bump(b.add(b.mul(mort,-1.),b.add(b.mul(n,.18),b.mul(r2,.5))),.25,.006),spec=.5))
    # labyrinth: eleven circuits broken along the axes
    b=B('labyrinth'); P=b.uv; u=b.sep(P); Rl=b.vm('LENGTH',P) if 0 else b.m1('SQRT',b.add(b.mul(b.m1('SUBTRACT',u[0],30.),b.m1('SUBTRACT',u[0],30.)),b.mul(u[1],u[1]))); X=b.m1('SUBTRACT',u[0],30.); ring=b.m1('DIVIDE',b.m1('SUBTRACT',Rl,1.0),.385); k=b.m1('FLOOR',ring); wallr=b.m1('LESS_THAN',b.m1('FRACT',ring),.20); od=b.m1('MODULO',k,2.); gx=b.mul(b.m1('LESS_THAN',b.m1('ABSOLUTE',X),.34),od); gy=b.mul(b.m1('LESS_THAN',b.m1('ABSOLUTE',u[1]),.34),b.inv(od)); wl=b.mul(wallr,b.inv(b.mx(gx,gy))); bar1=b.mul(b.m1('LESS_THAN',b.m1('ABSOLUTE',b.m1('SUBTRACT',b.m1('ABSOLUTE',X),.40)),.045),od,b.m1('GREATER_THAN',Rl,1.0)); ins=b.mul(b.m1('LESS_THAN',Rl,5.24),b.m1('GREATER_THAN',Rl,1.0)); wl=b.mul(b.mx(wl,b.mul(bar1,.0)),ins); ang=b.m1('ARCTAN2',u[1],X); pet=b.mul(b.m1('LESS_THAN',Rl,b.add(.62,b.mul(b.m1('COSINE',b.mul(ang,6.)),.22))),b.m1('GREATER_THAN',Rl,.16)); n=b.noise(b.pos,2.6,6.,.62); c=b.mix((.47,.42,.33),(.045,.05,.055),b.mx(wl,pet)); c=b.mix(c,b.mix((.72,.70,.66),(1.14,1.12,1.08),n),1.,'MULTIPLY'); reg('labyrinth',b.out(c,b.mixf(.15,.42,n),spec=.5))
    # encaustic tiles and diapered dado of the royal chapel
    def tiles(name,t,a,c_,ro):
        b=B(name); u=b.sep(b.uv); p=b.m1('DIVIDE',u[0],t); q=b.m1('DIVIDE',u[1],t); cell=b.xyz(b.m1('FLOOR',p),b.m1('FLOOR',q),1.); x=b.m1('SUBTRACT',b.m1('FRACT',p),.5); y=b.m1('SUBTRACT',b.m1('FRACT',q),.5); r=b.m1('SQRT',b.add(b.mul(x,x),b.mul(y,y))); th=b.m1('ARCTAN2',y,x); chk=b.m1('MODULO',b.m1('ABSOLUTE',b.add(b.m1('FLOOR',p),b.m1('FLOOR',q))),2.)
        foil=b.m1('LESS_THAN',r,b.add(.27,b.mul(b.m1('COSINE',b.mul(th,4.)),.10))); hole=b.m1('LESS_THAN',r,.07); rg=b.m1('LESS_THAN',b.m1('ABSOLUTE',b.m1('SUBTRACT',r,.43)),.03); mot1=b.mx(b.mul(foil,b.inv(hole)),rg); star=b.m1('LESS_THAN',r,b.add(.24,b.mul(b.m1('ABSOLUTE',b.m1('COSINE',b.mul(th,4.))),.20))); mot2=b.mul(star,b.inv(b.m1('LESS_THAN',r,.12))); m_=b.mixf(mot1,mot2,chk); g=b.m1('GREATER_THAN',b.mx(b.m1('ABSOLUTE',x),b.m1('ABSOLUTE',y)),.485); n=b.noise(b.pos,3.,6.); base=b.mix(a[0],a[1],chk); c=b.mix(base,c_,b.mul(m_,b.ss(n,.30,.45,.45,1.))); c=b.mix(c,b.mix((.7,.68,.65),(1.15,1.12,1.08),n),1.,'MULTIPLY'); c=b.mix(c,(.05,.04,.03),b.mul(g,.8)); reg(name,b.out(c,b.mixf(ro,ro+.25,n),b.bump(b.add(b.mul(g,-1.),b.mul(b.white(cell),.4)),.2,.005),spec=.5))
    tiles('encaustic',.34,((.19,.038,.022),(.052,.030,.024)),(.58,.40,.15),.17); tiles('diaper',.23,((.018,.045,.20),(.23,.022,.02)),(.72,.47,.13),.35)
    b=B('starvault'); u=b.sep(b.uv); t=.52; q=b.m1('DIVIDE',u[1],t*.866); row=b.m1('FLOOR',q); p=b.add(b.m1('DIVIDE',u[0],t),b.mul(b.m1('MODULO',b.m1('ABSOLUTE',row),2.),.5)); x=b.m1('SUBTRACT',b.m1('FRACT',p),.5); y=b.m1('SUBTRACT',b.m1('FRACT',q),.5); r=b.m1('SQRT',b.add(b.mul(x,x),b.mul(y,y))); th=b.m1('ARCTAN2',y,x); st=b.m1('LESS_THAN',r,b.add(.075,b.mul(b.m1('ABSOLUTE',b.m1('COSINE',b.mul(th,3.))),.105))); n=b.noise(b.pos,1.1,5.); c=b.mix(b.mix((.010,.030,.150),(.020,.058,.235),n),(.90,.60,.20),st); reg('starvault',b.out(c,b.mixf(.72,.30,st),metal=b.mul(st,.85),spec=.3))
    b=B('gildpaint'); u=b.sep(b.uv); k=b.m1('MODULO',b.m1('ABSOLUTE',b.m1('FLOOR',b.m1('DIVIDE',b.add(u[1],b.mul(u[0],1.2)),.21))),3.); n=b.noise(b.pos,2.6,5.); g=b.m1('LESS_THAN',b.m1('FRACT',b.m1('DIVIDE',b.add(u[1],b.mul(u[0],1.2)),.21)),.17); c=b.mix(b.mix((.26,.022,.020),(.014,.045,.20),b.m1('GREATER_THAN',k,.5)),(.62,.40,.12),b.m1('GREATER_THAN',k,1.5)); c=b.mix(c,(.82,.55,.18),g); c=b.mix(c,b.mix((.72,.70,.68),(1.1,1.1,1.1),n),1.,'MULTIPLY'); reg('gildpaint',b.out(c,.42,metal=b.mul(b.mx(g,b.m1('GREATER_THAN',k,1.5)),.8),spec=.4))
    b=B('painted'); n=b.noise(b.pos,.38,3.); h=b.white(b.vm('FLOOR',b.vm('SCALE',b.pos,None,sc=.9))); reg('painted',b.out(b.mix(b.mix((.42,.33,.22),(.30,.060,.045),b.ss(n,.47,.53)),(.035,.075,.20),b.ss(n,.58,.62)),.55,spec=.3))
    b=B('tin'); n=b.noise(b.pos,5.,4.); reg('tin',b.out(b.mix((.34,.34,.33),(.56,.55,.52),n),b.mixf(.28,.5,n),metal=.95)); b=B('wax'); reg('wax',b.out((.72,.62,.42),.5,spec=.4,Emission_Color=(1.,.62,.25),Emission_Strength=.35)); b=B('charlog'); n=b.noise(b.pos,9.,5.); reg('charlog',b.out(b.mix((.012,.010,.009),(.09,.07,.055),b.ss(n,.5,.7)),.95,b.bump(n,.6,.03),Emission_Color=(1.,.20,.03),Emission_Strength=b.mul(b.ss(b.noise(b.pos,4.,3.),.56,.66),9.)))
    b=B('candleflame'); reg('candleflame',b.out((0,0,0),1.,Emission_Color=(1.,.55,.18),Emission_Strength=60.)); b=B('fire'); u=b.sep(b.uv); n=b.noise(b.pos,5.,3.); a=b.mul(b.ss(u[1],1.02,.55),b.ss(b.add(n,b.mul(u[1],-.12)),.28,.5)); reg('fire',b.out((0,0,0),1.,spec=0.,Emission_Color=b.mix((1.,.62,.18),(1.,.20,.03),b.ss(u[1],.15,.9)),Emission_Strength=11.,Alpha=a))
    b=B('carpet'); u=b.sep(b.uv); y=b.m1('DIVIDE',u[1],1.5); edge=b.m1('GREATER_THAN',b.m1('ABSOLUTE',b.m1('SUBTRACT',y,.5)),.40); e2=b.m1('GREATER_THAN',b.m1('ABSOLUTE',b.m1('SUBTRACT',y,.5)),.46); p=b.m1('SUBTRACT',b.m1('FRACT',b.m1('DIVIDE',u[0],.75)),.5); d=b.add(b.m1('ABSOLUTE',p),b.m1('ABSOLUTE',b.m1('SUBTRACT',y,.5))); dia=b.mul(b.m1('LESS_THAN',d,.33),b.m1('GREATER_THAN',d,.27)); core=b.m1('LESS_THAN',d,.10); n=b.noise(b.pos,14.,3.); c=b.mix((.15,.016,.016),(.52,.33,.10),b.mx(dia,core,b.mul(edge,b.inv(e2)))); c=b.mix(c,(.016,.035,.10),e2); c=b.mix(c,b.mix((.7,.7,.7),(1.2,1.2,1.2),n),1.,'MULTIPLY'); reg('carpet',b.out(c,.95,b.bump(n,.5,.01),spec=.1,Sheen_Weight=.3))
    def picture(name,f,ro,sheen=0.,metal=0.):
        b=B(name); t=b.n('TexImage'); t.image=bpy.data.images.load(f'{R}/made/{f}.jpg',check_existing=True); b.l(b.uv,t.inputs[0]); n=b.noise(b.pos,60.,2.); g=b.n('RGBToBW'); b.l(t.outputs[0],g.inputs[0]); reg(name,b.out(t.outputs[0],ro,b.bump(n,.25,.004),spec=.2,Sheen_Weight=sheen,metal=metal))
    picture('altarpaint','altar',.34); [picture(f'tapestry{k}',f'tapestry{k}',.95,.25) for k in range(3)]
    # ---- medieval glass
    SUND=(-.80,-.42,.40); L=sum(v*v for v in SUND)**.5; SUND=tuple(v/L for v in SUND)
    def window(name,pattern,lw=1.1,odd=False,cy=7.,R_=4.6,power=1.35,pale=0.,cam=.85):
        b=B(name); u=b.sep(b.uv); x,y=u[0],u[1]; vo=b.n('TexVoronoi'); vo.inputs['Scale'].default_value=7.; wv=b.vm('ADD',b.xyz(x,y,0),b.xyz(b.mul(b.rnd,0.),0,0)); b.put(vo.inputs['Vector'],wv); rc=b.sep(vo.outputs['Color']); ed=b.n('TexVoronoi',feature='DISTANCE_TO_EDGE'); ed.inputs['Scale'].default_value=7.; b.put(ed.inputs['Vector'],wv); lead=b.m1('LESS_THAN',ed.outputs['Distance'],.06)
        blue=b.mix((.010,.040,.42),(.03,.12,.72),rc[1]); red=b.mix((.45,.008,.010),(.78,.030,.015),rc[1]); gold=b.mix((.86,.44,.045),(.95,.66,.16),rc[1]); green=b.mix((.02,.24,.07),(.10,.46,.13),rc[1]); white=b.mix((.62,.62,.50),(.86,.82,.66),rc[1])
        any_=b.mix(b.mix(b.mix(red,gold,b.m1('GREATER_THAN',rc[0],.30)),green,b.m1('GREATER_THAN',rc[0],.55)),white,b.m1('GREATER_THAN',rc[0],.74))
        if pattern=='lancet':
            xl=b.mul(b.m1('SUBTRACT',b.m1('FRACT',b.add(b.m1('DIVIDE',x,lw),.5 if odd else 0.)),.5),lw); h=lw*1.28; yc=b.mul(b.m1('SUBTRACT',b.m1('FRACT',b.m1('DIVIDE',y,h)),.5),h); r=b.m1('SQRT',b.add(b.mul(xl,xl),b.mul(yc,yc))); rm=lw*.37; alt=b.m1('MODULO',b.m1('FLOOR',b.m1('DIVIDE',y,h)),2.)
            ins=b.m1('LESS_THAN',r,rm); rim=b.mul(b.m1('LESS_THAN',r,rm+.07*lw),b.inv(ins)); bord=b.m1('GREATER_THAN',b.m1('ABSOLUTE',xl),lw*.43); field=b.mix(b.mix(blue,red,b.m1('GREATER_THAN',rc[2],.80)),b.mix(red,blue,b.m1('GREATER_THAN',rc[2],.72)),b.mul(alt,.0)); c=b.mix(field,any_,ins); c=b.mix(c,b.mix(red,white,b.m1('GREATER_THAN',rc[2],.62)),rim); c=b.mix(c,b.mix(red,gold,b.m1('GREATER_THAN',rc[2],.45)),bord); lead=b.mx(lead,b.m1('LESS_THAN',b.m1('ABSOLUTE',b.m1('SUBTRACT',r,rm)),.014),b.m1('LESS_THAN',b.m1('ABSOLUTE',b.m1('SUBTRACT',r,rm+.07*lw)),.012),b.m1('LESS_THAN',b.m1('FRACT',b.m1('DIVIDE',y,.62)),.045))
        elif pattern=='rose':
            yy=b.m1('SUBTRACT',y,cy); r=b.m1('DIVIDE',b.m1('SQRT',b.add(b.mul(x,x),b.mul(yy,yy))),R_); th=b.m1('ARCTAN2',yy,x); sec=b.m1('FRACT',b.add(b.m1('DIVIDE',th,6.28318/12.),12.)); sec2=b.m1('FRACT',b.add(b.m1('DIVIDE',th,6.28318/24.),24.)); c=b.mix(gold,red,b.m1('GREATER_THAN',r,.10)); c=b.mix(c,b.mix(blue,any_,b.m1('LESS_THAN',b.m1('ABSOLUTE',b.m1('SUBTRACT',sec,.5)),.22)),b.m1('GREATER_THAN',r,.22)); c=b.mix(c,b.mix(red,gold,b.m1('GREATER_THAN',rc[2],.6)),b.m1('GREATER_THAN',r,.68)); c=b.mix(c,b.mix(blue,any_,b.m1('LESS_THAN',b.m1('ABSOLUTE',b.m1('SUBTRACT',sec2,.5)),.27)),b.m1('GREATER_THAN',r,.74)); c=b.mix(c,b.mix(blue,red,b.m1('GREATER_THAN',rc[2],.7)),b.m1('GREATER_THAN',r,.97)); lead=b.mx(lead,b.m1('LESS_THAN',b.m1('FRACT',b.m1('DIVIDE',y,.8)),.035))
        else:                                                                    # pale quarries with heraldic roundels
            s=.17; p=b.m1('DIVIDE',b.add(x,b.mul(y,.62)),s); q=b.m1('DIVIDE',b.m1('SUBTRACT',x,b.mul(y,.62)),s); fp,fq=b.m1('FRACT',p),b.m1('FRACT',q); rq=b.white(b.xyz(b.m1('FLOOR',p),b.m1('FLOOR',q),3.)); base=b.mix((.62,.66,.50),(.92,.88,.68),rq); xl=b.mul(b.m1('SUBTRACT',b.m1('FRACT',b.add(b.m1('DIVIDE',x,lw),.5)),.5),lw); h=2.6; yc=b.mul(b.m1('SUBTRACT',b.m1('FRACT',b.m1('DIVIDE',y,h)),.5),h); r=b.m1('SQRT',b.add(b.mul(xl,xl),b.mul(yc,yc))); ins=b.m1('LESS_THAN',r,.36); rim=b.mul(b.m1('LESS_THAN',r,.43),b.inv(ins)); c=b.mix(base,b.mix(b.mix(red,gold,rc[0]),blue,b.m1('GREATER_THAN',rc[2],.45)),ins); c=b.mix(c,gold,rim); c=b.mix(c,b.mix(red,blue,b.m1('GREATER_THAN',rc[2],.5)),b.m1('GREATER_THAN',b.m1('ABSOLUTE',xl),lw*.42)); ld=b.mul(b.mx(b.m1('LESS_THAN',fp,.085),b.m1('LESS_THAN',fq,.085)),b.inv(b.m1('LESS_THAN',r,.43))); lead=b.mx(ld,b.mul(lead,ins),b.m1('LESS_THAN',b.m1('ABSOLUTE',b.m1('SUBTRACT',r,.43)),.014),b.m1('LESS_THAN',b.m1('FRACT',b.m1('DIVIDE',y,.66)),.04))
        lead=b.m1('MINIMUM',lead,1.); g=b.n('NewGeometry'); outN=g.outputs['True Normal']; lp=b.n('LightPath'); t=b.t
        glow=b.mix(c,(0,0,0),lead); sunf=b.m1('MAXIMUM',b.vm('DOT_PRODUCT',b.vm('SCALE',outN,None,sc=-1.),SUND),0.); seen=b.mx(lp.outputs['Is Camera Ray'],lp.outputs['Is Glossy Ray']); stg=b.mul(b.add(1.,b.mul(sunf,1.5)),b.mixf(power,cam,seen)); em=b.n('Emission'); b.put(em.inputs[0],b.mix(b.mix(glow,(.60,.57,.52),.66),glow,seen)); b.put(em.inputs[1],stg)      # eyes see saturated glass, walls receive a mixed, whiter light
        b.out(b.mix(b.mix(c,(.02,.024,.02),.86),(.05,.05,.05),lead),b.mixf(.10,.7,lead),spec=.6); tr=b.n('BsdfTransparent'); b.put(tr.inputs[0],b.mix(b.mix(b.mix(c,c,1.,'ADD'),(1.,.97,.90),.22+pale),(0,0,0),b.mul(lead,.85))); m1=b.n('MixShader'); b.l(g.outputs['Backfacing'],m1.inputs[0]); b.l(b.p.outputs[0],m1.inputs[1]); b.l(em.outputs[0],m1.inputs[2]); m2=b.n('MixShader'); b.l(lp.outputs['Is Shadow Ray'],m2.inputs[0]); b.l(m1.outputs[0],m2.inputs[1]); b.l(tr.outputs[0],m2.inputs[2]); b.l(m2.outputs[0],b.o.inputs[0]); reg(name,b.m)
    window('glass2','lancet',1.8); window('glass4','lancet',1.1); window('glassA','lancet',.92); window('glassB','lancet',1.4); window('glassC','lancet',1.65,power=1.8); window('glassD','lancet',1.09,power=1.8); window('rose1','rose',cy=7.,R_=4.6,power=2.6,cam=.8); window('rose2','rose',cy=8.2,R_=4.55,power=2.); window('rose3','rose',cy=4.7,R_=3.05,power=2.2); window('hallglass','quarry',1.1,power=1.5,pale=.30,cam=.8)
    b=B('lightshaft'); u=b.sep(b.uv); n=b.noise(b.pos,.35,3.); a=b.mul(b.ss(u[1],1.,.1),b.ss(n,.3,.7,.3,1.),.020); reg('lightshaft',b.out((0,0,0),1.,spec=0.,Emission_Color=(1.,.86,.66),Emission_Strength=1.6,Alpha=a))
