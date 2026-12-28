"""The finishing of the stills (grade.py) rebuilt as compositor nodes, so F12 in the packaged .blend gives the finished picture.
Every constant is the one in grade.py; only the faint film grain is left out."""
import bpy,math
SUN=(-.80,-.42,.40)
def setup(s,look='AgX - Medium High Contrast',probe=None):
    vl=s.view_layers[0]; vl.use_pass_z=True; t=bpy.data.node_groups.new('Flacier grade','CompositorNodeTree'); t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); s.compositing_node_group=t; s.render.use_compositing=True; N,L=t.nodes,t.links; frame=[None]; col=[0,0]
    def new(k,label=None,**a):
        q=N.new(k); q.parent=frame[0]; q.location=(col[0]*175,-(col[1]%6)*175); col[1]+=1; col[0]+=col[1]%6==0
        if label: q.label=label
        for x,v in a.items(): setattr(q,x,v)
        return q
    def section(name): col[0]+=2; col[1]=0; frame[0]=None; f=N.new('NodeFrame'); f.label=name; frame[0]=f
    def put(v,sock):
        if isinstance(v,(int,float)): sock.default_value=v
        elif isinstance(v,(tuple,list)): sock.default_value=tuple(v) if len(v)==len(sock.default_value) else (*v,1.)
        else: L.new(v,sock)
    def m(op,*a,clamp=False):
        q=new('ShaderNodeMath',operation=op,use_clamp=clamp)
        for v,i in zip(a,q.inputs): put(v,i)
        return q.outputs[0]
    def vm(op,*a,out=0):
        q=new('ShaderNodeVectorMath',operation=op)
        for v,i in zip(a,q.inputs): put(v,i)
        return q.outputs[out]
    def scale(v,k): q=new('ShaderNodeVectorMath',operation='SCALE'); put(v,q.inputs[0]); put(k,q.inputs['Scale']); return q.outputs[0]
    def xyz(a,b,c): q=new('ShaderNodeCombineXYZ'); [put(v,i) for v,i in zip((a,b,c),q.inputs)]; return q.outputs[0]
    def sep(v): q=new('ShaderNodeSeparateXYZ'); L.new(v,q.inputs[0]); return q.outputs
    def drv(label,path,expr='v',also=()):                                   # a number read live from the active camera or the render size
        q=new('ShaderNodeValue',label); d=q.outputs[0].driver_add('default_value').driver; d.type='SCRIPTED'
        for i,p in enumerate((path,*also)): v=d.variables.new(); v.name='v' if not i else f'v{i}'; v.type='SINGLE_PROP'; v.targets[0].id_type='SCENE'; v.targets[0].id=s; v.targets[0].data_path=p
        d.expression=expr; return q.outputs[0]
    clamp=lambda v,a,b:m('MINIMUM',m('MAXIMUM',v,a),b)
    # ---- the ray of every pixel, from the active camera
    section('Camera ray'); rl=new('CompositorNodeRLayers',scene=s); ic=new('CompositorNodeImageCoordinates'); L.new(rl.outputs['Image'],ic.inputs[0]); nx,ny,_=sep(ic.outputs['Normalized']); asp=drv('height / width','render.resolution_y','v/v1',('render.resolution_x',)); f=drv('lens / sensor','camera.data.lens','v/v1',('camera.data.sensor_width',))
    cu=m('SUBTRACT',nx,.5); cv=m('MULTIPLY',m('SUBTRACT',ny,.5),asp); u=m('ADD',cu,drv('shift x','camera.data.shift_x')); v=m('ADD',cv,drv('shift y','camera.data.shift_y')); D=xyz(m('DIVIDE',u,f),m('DIVIDE',v,f),-1.); Ln=vm('LENGTH',D,out=1)
    rot=new('ShaderNodeVectorRotate','to world',rotation_type='EULER_XYZ'); L.new(D,rot.inputs['Vector']); L.new(xyz(*[drv(f'camera rotation {a}',f'camera.rotation_euler[{i}]') for i,a in enumerate('xyz')]),rot.inputs['Rotation']); R=vm('NORMALIZE',rot.outputs[0]); Rz=sep(R)[2]; z0=drv('camera height','camera.location[2]')
    # ---- exponential height haze lit by the sun
    section('Height haze'); hz=drv('haze of this camera','camera["haze"]'); dp=rl.outputs['Depth']; sky=m('GREATER_THAN',dp,1e6); dist=m('MINIMUM',m('MULTIPLY',m('MINIMUM',dp,1e6),Ln),2.5e4); q=m('DIVIDE',m('MULTIPLY',Rz,dist),95.); near=m('LESS_THAN',m('ABSOLUTE',q),1.05e-4); qs=m('ADD',m('MULTIPLY',q,m('SUBTRACT',1.,near)),near); k=m('DIVIDE',m('SUBTRACT',1.,m('EXPONENT',m('MULTIPLY',clamp(qs,-20.,50.),-1.))),qs); k=m('ADD',m('MULTIPLY',k,m('SUBTRACT',1.,near)),near)
    tau=m('ADD',m('MULTIPLY',m('MULTIPLY',m('MULTIPLY',dist,.00042),m('EXPONENT',m('DIVIDE',m('MAXIMUM',z0,0.),-95.))),k),m('MULTIPLY',dist,3.2e-5)); tau=m('MULTIPLY',tau,hz); ts=m('MULTIPLY',clamp(m('MULTIPLY',m('EXPONENT',m('DIVIDE',clamp(Rz,0.,1.),-.045)),1.15),0.,3.),m('MAXIMUM',hz,.6)); tau=m('ADD',m('MULTIPLY',tau,m('SUBTRACT',1.,sky)),m('MULTIPLY',ts,sky)); T=m('EXPONENT',m('MULTIPLY',tau,-1.))
    l=math.sqrt(sum(a*a for a in SUN)); ph=clamp(vm('DOT_PRODUCT',R,tuple(a/l for a in SUN),out=1),0.,1.); p2=m('MULTIPLY',ph,ph); p8=m('POWER',p2,4.); air=vm('ADD',scale((.546,.63,.756),m('ADD',.80,m('MULTIPLY',ph,.2))),scale((1.,.74,.47),m('ADD',m('MULTIPLY',p8,1.5),m('MULTIPLY',p2,.55)))); c=vm('ADD',scale(rl.outputs['Image'],T),scale(air,m('SUBTRACT',1.,T))); haze_=c
    # ---- exposure and bloom
    section('Exposure, bloom'); ev=drv('exposure of this camera','camera["ev"]','pow(2,v)'); c=vm('MINIMUM',vm('MAXIMUM',scale(c,ev),(0.,0.,0.)),(60.,60.,60.)); r_,g_,b_=sep(c); lum=m('MAXIMUM',m('MAXIMUM',r_,g_),b_); hi=scale(c,clamp(m('DIVIDE',m('SUBTRACT',lum,1.1),m('MAXIMUM',lum,1e-4)),0.,1.)); px=drv('picture width / 1920','render.resolution_x','v*v1/192000',('render.resolution_percentage',))
    for w,sg in((.10,6),(.06,24),(.035,80)):                               # a Gaussian of this node has a sigma of a third of its size
        b=new('CompositorNodeBlur',f'bloom {sg}px'); L.new(hi,b.inputs['Image']); z=m('MULTIPLY',px,3.*sg); L.new(xyz(z,z,0.),b.inputs['Size']); c=vm('ADD',c,scale(b.outputs[0],w))
    # ---- in display space: vignette and split toning
    def disp(v,inv): n=new('CompositorNodeConvertToDisplay','to display' if not inv else 'back to scene light'); L.new(v,n.inputs[0]); n.inputs['Invert'].default_value=inv; n.view_settings.view_transform='AgX'; n.view_settings.look=look; return n.outputs[0]
    bloom_=c; section('Vignette, tone'); x=disp(c,False); dsp_=x; rr=clamp(m('DIVIDE',m('SQRT',m('ADD',m('MULTIPLY',cu,cu),m('MULTIPLY',cv,cv))),.57),0.,1.); x=scale(x,m('SUBTRACT',1.,m('MULTIPLY',m('POWER',rr,2.6),.20))); a=sep(x); me=m('DIVIDE',m('ADD',m('ADD',a[0],a[1]),a[2]),3.); x=vm('ADD',x,scale((.012,.004,-.014),clamp(m('SUBTRACT',m('MULTIPLY',me,2.),.5),0.,1.))); x=vm('ADD',x,scale((-.008,0.,.012),clamp(m('SUBTRACT',.6,m('MULTIPLY',me,2.)),0.,1.)))
    x=vm('MINIMUM',vm('MAXIMUM',x,(0.,0.,0.)),(1.,1.,1.)); section('Output'); x=scale(disp(x,True),m('DIVIDE',1.,ev)); g=new('NodeGroupOutput'); L.new(x if probe is None else dict(R=R,L=xyz(Ln,Ln,Ln),T=xyz(T,T,T),air=air,haze=haze_,bloom=bloom_,uv=xyz(cu,cv,z0),disp=dsp_)[probe],g.inputs[0])      # colour management then applies the same AgX, look and exposure again
def manage(s,look='AgX - Medium High Contrast'):
    """colour management that matches: AgX, the same look, and the exposure of whichever camera is active"""
    s.view_settings.view_transform='AgX'; s.view_settings.look=look; d=s.view_settings.driver_add('exposure').driver; d.type='SCRIPTED'; v=d.variables.new(); v.name='ev'; v.type='SINGLE_PROP'; v.targets[0].id_type='SCENE'; v.targets[0].id=s; v.targets[0].data_path='camera["ev"]'; d.expression='ev'
