"""Condense the CC0 plant/prop scans into a light instancing library (build/lib_<part>.blend). usage: lib_build.py part names..."""
import bpy,sys,os,numpy as np,bmesh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(n):
    pre=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{R}/assets/models/{n}/{n}.gltf'); return [o for o in bpy.data.objects if o not in pre and o.type=='MESH']
def arrays(me):
    nv,nl,nf=len(me.vertices),len(me.loops),len(me.polygons); co=np.empty(nv*3,'f');me.vertices.foreach_get('co',co); lv=np.empty(nl,'i');me.loops.foreach_get('vertex_index',lv); ls=np.empty(nf,'i');me.polygons.foreach_get('loop_start',ls); lt=np.empty(nf,'i');me.polygons.foreach_get('loop_total',lt); mi=np.empty(nf,'i');me.polygons.foreach_get('material_index',mi); uv=np.empty(nl*2,'f'); me.uv_layers[0].data.foreach_get('uv',uv); return co.reshape(-1,3),lv,ls,lt,mi,uv.reshape(-1,2)
def make(name,co,lv,ls,lt,mi,uv,mats):
    used,inv=np.unique(lv,return_inverse=True); me=bpy.data.meshes.new(name); me.vertices.add(len(used)); me.vertices.foreach_set('co',co[used].ravel()); me.loops.add(len(lv)); me.loops.foreach_set('vertex_index',inv.astype('i')); me.polygons.add(len(lt)); me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(lt)[:-1]].astype('i')); me.polygons.foreach_set('material_index',mi); me.polygons.foreach_set('use_smooth',np.ones(len(lt),bool))
    for m in mats: me.materials.append(m)
    me.update(calc_edges=True); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',uv.ravel()); me.update(); return me
def thin(o,name,target,leafkey=('leaves','twig','twigs'),share=.8,seed=1,maxscale=3.2):
    """keep a random subset of leaf islands, enlarged so the crown keeps its mass; keep the thickest wood islands"""
    me=o.data; co,lv,ls,lt,mi,uv=arrays(me); fi=np.repeat(np.arange(len(lt)),lt); r=np.random.default_rng(seed)
    a=lv; b=np.r_[lv[1:],lv[0]]; same=np.r_[fi[1:]==fi[:-1],False]; n=len(co); _,comp=connected_components(coo_matrix((np.ones(same.sum()),(a[same],b[same])),shape=(n,n)),directed=False)
    fc=comp[lv[ls]]; leafm=[i for i,m in enumerate(me.materials) if any(k in m.name.lower() for k in leafkey) and 'dead' not in m.name.lower()]; isleaf=np.isin(mi,leafm); keep=np.zeros(len(lt),bool); lc=np.unique(fc[isleaf]); cnt=np.bincount(fc,minlength=comp.max()+1); tl=target*share; avg=cnt[lc].mean(); k=min(len(lc),max(8,int(tl/avg))); sel=r.choice(lc,k,replace=False); f=min(maxscale,(len(lc)/k)**.5); keep|=np.isin(fc,sel)&isleaf
    cen=np.zeros((comp.max()+1,3)); c=np.bincount(comp); 
    for q in range(3): cen[:,q]=np.bincount(comp,co[:,q])/np.maximum(c,1)
    vs=np.isin(comp,sel); co=co.copy(); co[vs]=cen[comp[vs]]+(co[vs]-cen[comp[vs]])*f
    wc=np.unique(fc[~isleaf]); mn=np.full((comp.max()+1,3),1e9);mx=-mn; [np.minimum.at(mn[:,q],comp,co[:,q]) for q in range(3)]; [np.maximum.at(mx[:,q],comp,co[:,q]) for q in range(3)]; size=np.linalg.norm(mx-mn,axis=1)*np.sqrt(np.maximum(cnt,1)); order=wc[np.argsort(-size[wc])]; bud=target*(1-share)*6; cs=np.cumsum(cnt[order]); keepw=order[:max(1,int(np.searchsorted(cs,bud)))]; wood=np.isin(fc,keepw)&~isleaf
    def sub(m): fs=np.nonzero(m)[0]; idx=np.concatenate([np.arange(ls[i],ls[i]+lt[i]) for i in fs]) if len(fs)<200000 else np.nonzero(m[fi])[0]; return co,lv[idx],None,lt[fs],mi[fs],uv[idx]
    L=make(name+'_l',*sub(keep),list(me.materials)); W=make(name+'_w',*sub(wood),list(me.materials)); wo=bpy.data.objects.new(name+'_w',W); bpy.context.scene.collection.objects.link(wo); ratio=min(1,target*(1-share)/max(1,len(W.polygons)))
    if ratio<.95: d=wo.modifiers.new('d','DECIMATE'); d.ratio=ratio; bpy.context.view_layer.update(); W=bpy.data.meshes.new_from_object(wo.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bm=bmesh.new(); bm.from_mesh(L); bm.from_mesh(W); out=bpy.data.meshes.new(name); bm.to_mesh(out); bm.free(); [out.materials.append(m) for m in me.materials]; print(name,len(me.polygons),'->',len(out.polygons),'leaf scale',round(float(f),2),flush=True); return out
SPEC={'trees':[('tree_small_02',[70000,5000]),('island_tree_01',[70000,5000]),('island_tree_02',[60000,4500])],'firs':[('fir_tree_01',[45000,4000])],'small':[]}
JOIN={'wooden_lantern_01','wooden_ladder','wooden_crate_01','wooden_crate_02','wooden_bucket_01','wooden_bucket_02','wine_barrel_01','wicker_basket_02','kite_shield'}
def main(part):
    bpy.ops.wm.read_factory_settings(use_empty=True); keep=[]
    if part in('trees','firs'):
        for n,tg in SPEC[part]:
            for i,o in enumerate(load(n)):
                if n=='fir_tree_01' and not o.name.startswith('fir_tree_01_c'): continue
                for j,t in enumerate(tg): keep.append(thin(o,f'{n}_{"near" if j==0 else "far"}',t,seed=3+j,maxscale=3.2 if j==0 else 8.))
    else:
        N="shrub_02 searsia_lucida grass_medium_02 fern_02 weed_plant_02 nettle_plant periwinkle_plant shrub_04 wine_barrel_01 wooden_barrels_01 wooden_crate_01 wooden_crate_02 wicker_basket_01 wicker_basket_02 wooden_bucket_01 wooden_bucket_02 wooden_lantern_01 wooden_ladder wooden_stool_01 wooden_table_02 jug_01 ceramic_vase_01 ceramic_vase_03 brass_pot_01 food_apple_01 food_pears_asian_01 yellow_onion kite_shield stone_fire_pit boulder_01 namaqualand_boulders_01 rock_moss_set_01 rock_face_01 rock_face_02 namaqualand_cliff_01 tree_stump_01".split()
        for n in N:
            try: obs=load(n)
            except Exception as e: print('skip',n,e); continue
            if n in JOIN and len(obs)>1:                      # multi-part scans become one mesh
                bpy.context.view_layer.update(); bm=bmesh.new(); mt=[]; out=bpy.data.meshes.new(n)
                for o in obs:
                    me=o.data.copy(); me.transform(o.matrix_world); base=len(mt); mt+=list(me.materials); idx=np.empty(len(me.polygons),'i'); me.polygons.foreach_get('material_index',idx); me.polygons.foreach_set('material_index',idx+base); bm.from_mesh(me)
                bm.to_mesh(out); bm.free(); out.name=n; [out.materials.append(q) for q in mt]
                for o in obs: d=o.data; bpy.data.objects.remove(o); d.name='src_'+d.name
                out.name=n; keep.append(out); continue
            for o in obs:
                if 'piece' in o.name: continue
                me=o.data; M=o.matrix_world.copy(); M.translation=(0,0,0); me.transform(M); me.name=o.name.replace('_LOD0','')
                if len(me.polygons)>40000:
                    o.matrix_world.identity(); d=o.modifiers.new('d','DECIMATE'); d.ratio=40000/len(me.polygons); bpy.context.view_layer.update(); nm=me.name; me.name='x'; me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.name=nm
                keep.append(me)
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for me in keep: me.use_fake_user=True
    for i in bpy.data.images:
        if i.source=='FILE': i.filepath=bpy.path.abspath(i.filepath)
    bpy.data.libraries.write(f'{R}/build/lib_{part}.blend',set(keep),fake_user=True); print(part,'done',len(keep),flush=True)
main(sys.argv[1])
