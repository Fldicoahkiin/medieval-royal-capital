"""Mesh accumulator -> Blender objects"""
import bpy, numpy as np
from mathutils import Matrix
def to_mesh(m,name,mats,smooth_angle=None):
    P,n,st,U,W,mi,S=m.arrays(); 
    # weld coincident vertices so smooth faces share normals
    q=np.round(P*2000).astype(np.int64); _,ix,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); Q=P[ix]
    me=bpy.data.meshes.new(name); me.vertices.add(len(Q)); me.vertices.foreach_set('co',Q.astype('f').ravel()); me.loops.add(len(inv)); me.loops.foreach_set('vertex_index',inv.astype('i')); me.polygons.add(len(n)); me.polygons.foreach_set('loop_start',st.astype('i'))
    for k in m.mats: me.materials.append(mats[k])
    me.polygons.foreach_set('material_index',mi.astype('i')); me.update(calc_edges=True)
    uv=me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv',U.astype('f').ravel()); a=me.attributes.new('wx','FLOAT_VECTOR','CORNER'); a.data.foreach_set('vector',W.astype('f').ravel())
    me.polygons.foreach_set('use_smooth',S)
    if S.any(): me.set_sharp_from_angle(angle=getattr(m,'sharp',.7))
    if me.validate(): pass
    me.update(); return me
def obj(me,name,col,M=None,color=None):
    o=bpy.data.objects.new(name,me); col.objects.link(o)
    if M is not None: o.matrix_world=Matrix([list(map(float,r)) for r in M])
    if color is not None: o.color=(*color,1)
    return o
def coll(name,parent=None):
    c=bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c); return c
