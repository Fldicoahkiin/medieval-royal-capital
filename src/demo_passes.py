"""Renders that show how the city is made: layer by layer in clay and wire, a moving section through the cathedral, and an evening taken apart into its lights.
demo_passes.py blend outdir w h spp what[,what] [every]     what: build section night"""
import sys,os,time,json,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,keys,film; from mathutils import Matrix,Vector
def mat(name,f):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(f(t),o.inputs[0]); return m
def clay(t): b=t.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value=(.52,.50,.47,1); return b.outputs[0]
def wire(px):
    def f(t): w=t.nodes.new('ShaderNodeWireframe'); w.use_pixel_size=True; w.inputs[0].default_value=px; e=t.nodes.new('ShaderNodeEmission'); t.links.new(w.outputs[0],e.inputs['Strength']); return e.outputs[0]
    return f
def back(t): g=t.nodes.new('ShaderNodeNewGeometry'); e=t.nodes.new('ShaderNodeEmission'); t.links.new(g.outputs['Backfacing'],e.inputs['Strength']); return e.outputs[0]
clipat=lambda u:58.+(92.2-58.)*u
def main():
    a=sys.argv; out=a[2]; w,h,spp=map(int,a[3:6]); what=a[6].split(','); every=int(a[7]) if len(a)>7 else 1; s,o,c=keys.start(a[1],w,h,spp); vl=s.view_layers[0]; C=bpy.data.collections; O=bpy.data.objects
    def pose(n,u): M,l,sy=film.camera(n,u); o.matrix_world=Matrix(M.tolist()); c.lens=l; c.shift_y=sy; return dict(M=M.tolist(),lens=l,sx=0.,sy=sy,ev=film.SHOTS[n][3],haze=film.SHOTS[n][4])
    def shot(p,J,**x):
        if os.path.exists(p+'.json'): return
        t=time.time(); s.render.filepath=p+'.exr'; bpy.ops.render.render(write_still=True); json.dump({**J,**x},open(p+'.json','w')); print(p.split('/')[-2],p.split('/')[-1],round(time.time()-t,1),flush=True)
    ks=lambda K:range(K) if every==1 else sorted({0,K//2,K-1})
    keys.clear('A_approach',True,[]); walls=[q for q in C['Landmarks'].objects if q.name.startswith(('TownWall','Bridge','NorthGate'))]; big=[q for q in C['Landmarks'].objects if q not in walls]
    if 'build' in what:
        n='V_build'; D=f'{out}/{n}'; os.makedirs(D,exist_ok=True); cl,wi=mat('Clay',clay),mat('Wire',wire(1.1*w/3840 if w>1900 else .6)); col=lambda k,on:setattr(C[k],'hide_render',not on); sun=next(q for q in O if q.type=='LIGHT' and q.data.type=='SUN')
        def stage(L):
            col('Streets',L>0); [setattr(q,'hide_render',L<1) for q in walls]; [setattr(q,'hide_render',L<2 or q.name=='LightShafts') for q in big]; col('Houses',L>2); col('Props',L>3); col('Nature',L>3)
        for tag,L,m,sp in (('B',4,None,spp),('N',4,cl,max(2,spp-1)),('H',3,cl,max(2,spp-1)),('L',2,cl,max(2,spp-1)),('S',1,cl,max(2,spp-1)),('T',0,cl,max(2,spp-2)),('W',4,wi,3)):      # one stage at a time, so the scene is synced once per stage
            stage(L); vl.material_override=m; s.cycles.samples=sp; s.cycles.use_denoising=tag!='W'; bg=s.world.node_tree.nodes['Background'].inputs[1]; keep=bg.default_value
            if tag=='W': bg.default_value=0.; sun.hide_render=True
            for k in ks(film.SHOTS[n][1]): shot(f'{D}/{tag}{k:03d}',pose(n,k/(film.SHOTS[n][1]-1)))
            if tag=='W': bg.default_value=keep; sun.hide_render=False
        stage(4); vl.material_override=None; s.cycles.samples=spp; s.cycles.use_denoising=True
    if 'section' in what:
        n='W_section'; D=f'{out}/{n}'; os.makedirs(D,exist_ok=True); K=film.SHOTS[n][1]; J=pose(n,0); y0=-o.matrix_world.translation.y; ax=-(o.matrix_world.to_3x3()@Vector((0,0,1)))      # the cutting plane faces the camera
        for k in ks(K): d=clipat(k/(K-1)); c.clip_start=d; shot(f'{D}/k{k:03d}',J,clip=d)
        bg=s.world.node_tree.nodes['Background'].inputs[1]; keep=bg.default_value; bg.default_value=0.; vl.material_override=mat('Inside',back); s.cycles.samples=2; s.cycles.use_denoising=False                          # which pixels look into the hollow of something that was cut
        for k in ks(K): d=clipat(k/(K-1)); c.clip_start=d; shot(f'{D}/m{k:03d}',J,clip=d)
        bg.default_value=keep; vl.material_override=None; s.cycles.samples=spp; s.cycles.use_denoising=True
        c.clip_start=.05
    if 'night' in what:
        n='X_night'; D=f'{out}/{n}'; os.makedirs(D,exist_ok=True); J=pose(n,0); bg=s.world.node_tree.nodes['Background'].inputs[1]; keep=bg.default_value; sun=next(q for q in O if q.type=='LIGHT' and q.data.type=='SUN'); E=sun.data.energy; pts=[q for q in O if q.type=='LIGHT' and q!=sun]; em=[]
        for m in bpy.data.materials:
            if not m.node_tree: continue
            for q in m.node_tree.nodes:
                if q.type=='BSDF_PRINCIPLED' and (q.inputs['Emission Strength'].is_linked or q.inputs['Emission Strength'].default_value>0): em.append((m,q))
        off=mat('noemit',clay); print('emitters',sorted({m.name for m,_ in em}))
        muted=[]
        def emission(on):
            for m,q in em:
                i=q.inputs['Emission Strength']
                if on:
                    while muted and False: pass
                if not on and i.is_linked: muted.append((m,i.links[0].from_socket,i)); m.node_tree.links.remove(i.links[0]); i.default_value=0.
                elif not on: muted.append((m,i.default_value,i)); i.default_value=0.
            if on:
                for m,v,i in muted: m.node_tree.links.new(v,i) if hasattr(v,'links') else setattr(i,'default_value',v)
                muted.clear()
        t=s.world.node_tree; ev=t.nodes['Environment Texture']; bk=t.nodes['Background']; mn=t.nodes.new('ShaderNodeVectorMath'); mn.operation='MINIMUM'; mn.inputs[1].default_value=(1.6,1.6,1.6); t.links.new(ev.outputs[0],mn.inputs[0]); shot(f'{D}/full',J); t.links.new(mn.outputs[0],bk.inputs[0])      # the photographed sky has its own sun: clip it, the lamp sun does the work here
        K=film.SHOTS[n][1]-2; bg.default_value=0.; emission(False); [setattr(q,'hide_render',True) for q in pts]; sun.data.color=(1,1,1)
        for k in ks(K):                                                     # white sun, from the afternoon of the stills down to the western horizon
            t=k/(K-1); el=math.radians(24.*(1-t)**1.0-1.0*t+.5); az=math.atan2(-.42,-.80)-math.radians(34*t); sun.rotation_euler=Vector((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el))).to_track_quat('Z','Y').to_euler(); shot(f'{D}/sun{k:03d}',J,el=el)
        sun.hide_render=True; bg.default_value=keep; shot(f'{D}/sky',J); bg.default_value=0.; emission(True); [setattr(q,'hide_render',False) for q in pts]
        for m in bpy.data.materials:                                        # evening: a third of the panes in town have a light behind them, and the great windows glow
            if m.name=='glass' or m.name.startswith(('glass2','glass4','glassA','glassB','glassC','glassD','rose','hallglass')):
                t=m.node_tree
                for q in [q for q in t.nodes if q.type=='BSDF_PRINCIPLED']:
                    if m.name=='glass':
                        g=t.nodes.new('ShaderNodeNewGeometry'); sn=t.nodes.new('ShaderNodeVectorMath'); sn.operation='SNAP'; sn.inputs[1].default_value=(1.7,1.7,1.5); wn=t.nodes.new('ShaderNodeTexWhiteNoise'); lt=t.nodes.new('ShaderNodeMath'); lt.operation='LESS_THAN'; lt.inputs[1].default_value=.42; mu=t.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=3.2; t.links.new(g.outputs['Position'],sn.inputs[0]); t.links.new(sn.outputs[0],wn.inputs[0]); t.links.new(wn.outputs[0],lt.inputs[0]); t.links.new(lt.outputs[0],mu.inputs[0]); t.links.new(mu.outputs[0],q.inputs['Emission Strength']); q.inputs['Emission Color'].default_value=(1.,.52,.18,1)
                    else:
                        b=q.inputs['Base Color']; (t.links.new(b.links[0].from_socket,q.inputs['Emission Color']) if b.is_linked else setattr(q.inputs['Emission Color'],'default_value',(1,.6,.3,1))); q.inputs['Emission Strength'].default_value=2.6
        s.cycles.samples=spp*3; shot(f'{D}/lamps',J)
def stage():
    """an empty stage with the city's own sky, sun and materials: the houses of the catalogue, and the townsfolk walking"""
    a=sys.argv; out=a[2]; w,h,spp=map(int,a[3:6]); what=a[6]; every=int(a[7]) if len(a)>7 else 1; s,o,c=keys.start(a[1],w,h,spp); O=bpy.data.objects; H={}
    for q in O:
        if q.type=='MESH' and q.data.name.startswith('House'): H.setdefault(q.data.name,q.data)
    M={m.name:m for m in bpy.data.materials}; [setattr(m,'use_fake_user',True) for m in H.values()]; bpy.data.batch_remove([q for q in O if q.type in('MESH','EMPTY') or (q.type=='LIGHT' and q.data.type!='SUN')]); vl=s.view_layers[0]; me=bpy.data.meshes.new('floor'); R=900. ; me.from_pydata([(-R,-R,0),(R,-R,0),(R,R,0),(-R,R,0)],[],[(0,1,2,3)]); uv=me.uv_layers.new(name='UVMap'); [setattr(uv.data[i],'uv',(x*R,y*R)) for i,(x,y) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1)))]; fl=O.new('floor',me); s.collection.objects.link(fl)
    def look(p,t,lens,level=0.):
        d=Vector(t)-Vector(p); hz=math.hypot(d.x,d.y); pi=math.atan2(d.z,hz); q=pi*(1-level); o.rotation_euler=Vector((d.x/hz*math.cos(q),d.y/hz*math.cos(q),math.sin(q))).to_track_quat('-Z','Y').to_euler(); o.location=p; c.lens=lens; c.shift_y=math.tan(pi-q)*lens/36.; bpy.context.view_layer.update(); return dict(M=[list(r) for r in o.matrix_world],lens=lens,sx=0.,sy=c.shift_y,ev=0.,haze=1.)
    def shot(p,J):
        if os.path.exists(p+'.json'): return
        t=time.time(); s.render.filepath=p+'.exr'; bpy.ops.render.render(write_still=True); json.dump(J,open(p+'.json','w')); print(p.split('/')[-2],p.split('/')[-1],round(time.time()-t,1),flush=True)
    if what=='houses':
        D=f'{out}/Y_houses'; os.makedirs(D,exist_ok=True); print('variants',len(H)); fl.data.materials.append(mat('Floor',lambda t:(lambda b:(setattr(b.inputs[0],'default_value',(.30,.285,.26,1)),b.outputs[0])[1])(t.nodes.new('ShaderNodeBsdfDiffuse')))); L=sorted(H.values(),key=lambda m:(round(m.dimensions[2] if hasattr(m,'dimensions') else max(v.co.z for v in m.vertices),1))); hs=[(max(v.co.x for v in m.vertices)-min(v.co.x for v in m.vertices),max(v.co.y for v in m.vertices),max(v.co.z for v in m.vertices)) for m in L]; rows=8; n=len(L); per=math.ceil(n/rows)
        for i,m in enumerate(L): row,k=i//per,i%per; q=O.new(f'v{i}',m); s.collection.objects.link(q); q.location=((k-(per-1)/2)*13.+(row%2)*3.,row*24.,0); q.rotation_euler=(0,0,0)
        cl=mat('Clay',clay); K=12
        for tag,mt in (('B',None),('N',cl)):
            vl.material_override=mt
            for k in (range(K) if every==1 else (0,K//2,K-1)): u=k/(K-1); u=u*.4+.6*u*u*(3-2*u); shot(f'{D}/{tag}{k:03d}',look((-52+62*u,-34+16*u,27-10*u),(-4+30*u,62,2),30))
    else:
        D=f'{out}/Z_people'; os.makedirs(D,exist_ok=True); fl.data.materials.append(M['cobble']); LIB=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'build/walkbodies.blend'); NP=24
        with bpy.data.libraries.load(LIB) as (x,y): y.meshes=[m for m in x.meshes if m.startswith('W_')]
        B={}
        for m in y.meshes:
            _,k,i,p=m.name.split('.')[0].split('_'); B.setdefault((k,int(i)),{})[int(p)]=m
            for q in range(len(m.materials)): m.materials[q]=M.get(m.materials[q].name.split('.')[0],m.materials[q])
        S_=[('man',0,-1.0,0.,.0),('woman',0,.15,-.5,.35),('cloak',0,1.25,.3,.6),('man',1,-2.1,1.2,.2),('monk',0,-.35,1.6,.8),('woman',1,.9,2.1,.1),('man',2,2.3,1.7,.45),('woman',2,-1.5,3.0,.7),('cloak',1,.2,3.6,.3),('man',3,1.7,3.7,.9)]; obs=[]
        for k,i,x,y_,ph in S_: q=O.new(f'{k}{i}',B[(k,i)][0]); s.collection.objects.link(q); obs.append((q,B[(k,i)],x,y_,ph))
        s.cycles.samples=spp; F=72
        for f in (range(F) if every==1 else (0,F//2,F-1)):
            t=f/24.; adv=1.08*t
            for q,bd,x,y_,ph in obs: q.data=bd[int(((t/1.04+ph)%1)*NP)%NP]; q.location=(x,y_-adv,0); q.rotation_euler=(0,0,0)
            u=f/(F-1); shot(f'{D}/{f:04d}',look((2.6-3.4*u,-8.6-adv*.9,1.55),(.1-.1*u,.6-adv,1.12),36))
stage() if sys.argv[6] in ('houses','people') else main()
