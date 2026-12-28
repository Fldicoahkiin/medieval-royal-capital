"""Download the CC0 Poly Haven assets used by the project."""
import json,os,sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
R=os.path.dirname(os.path.abspath(__file__))+'/assets'
UA={'User-Agent':'asset-fetch/1.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
def save(u,f):
    if os.path.exists(f) and os.path.getsize(f)>0: return
    os.makedirs(os.path.dirname(f),exist_ok=True); b=get(u); open(f,'wb').write(b)
TEX="""medieval_blocks_05 yellow_stone_wall white_sandstone_bricks_03 white_sandstone_blocks_02 castle_brick_01 castle_wall_slates old_stone_wall sandstone_blocks_04 large_sandstone_blocks_01 rustic_stone_wall
clay_roof_tiles_03 clay_roof_tiles_02 roof_3 roof_09 roof_slates_02 grey_roof_01 reed_roof_03
clay_plaster yellow_plaster worn_mossy_plasterwall rough_plaster_broken plastered_wall
medieval_wood weathered_planks old_planks_02 rough_wood weathered_brown_planks wood_shutter
cobblestone_floor_04 cobblestone_floor_08 cobblestone_05 monastery_stone_floor grassy_cobblestone brown_mud_leaves_01 aerial_grass_rock leafy_grass rock_face_03 cliff_side rocks_ground_02 rusty_metal_02 castle_brick_07""".split()
DISP={'cobblestone_floor_04','cobblestone_floor_08','cobblestone_05','monastery_stone_floor','grassy_cobblestone','medieval_blocks_05','yellow_stone_wall','castle_wall_slates','clay_roof_tiles_03','rock_face_03','cliff_side'}
HDR="table_mountain_2_puresky table_mountain_1_puresky kloppenheim_06_puresky quarry_04_puresky qwantani_late_afternoon_puresky".split()
MOD="""wine_barrel_01 wooden_barrels_01 wooden_crate_01 wooden_crate_02 wicker_basket_01 wicker_basket_02 wooden_bucket_01 wooden_bucket_02 wooden_lantern_01 wooden_ladder wooden_stool_01 wooden_table_02 jug_01 ceramic_vase_01 ceramic_vase_03 brass_pot_01 food_apple_01 food_pears_asian_01 yellow_onion kite_shield large_castle_door large_iron_gate gothic_statue horse_statue_01 stone_fire_pit
tree_small_02 island_tree_01 island_tree_02 island_tree_03 fir_tree_01 pine_tree_01 fir_sapling_medium shrub_01 shrub_02 shrub_03 shrub_04 searsia_burchellii searsia_lucida grass_medium_01 grass_medium_02 grass_bermuda_01 nettle_plant fern_02 weed_plant_02 dandelion_01 periwinkle_plant
rock_face_01 rock_face_02 namaqualand_cliff_01 namaqualand_cliff_02 coastal_cliff_01 coastal_cliff_04 mountainside boulder_01 rock_moss_set_01 rock_moss_set_02 namaqualand_boulders_01 modular_wooden_pier ship_pinnace tree_stump_01""".split()
jobs=[]; meta={}
def plan_t(n):
    f=json.loads(get(f'https://api.polyhaven.com/files/{n}')); i=json.loads(get(f'https://api.polyhaven.com/info/{n}'))
    meta[n]={'dim':i.get('dimensions')}
    m={'Diffuse':'diff','nor_gl':'nor','Rough':'rough'}
    if n in DISP: m['Displacement']='disp'
    for k,s in m.items():
        if k in f: jobs.append((f[k]['2k']['jpg']['url'],f'{R}/tex/{n}_{s}.jpg'))
def plan_h(n):
    f=json.loads(get(f'https://api.polyhaven.com/files/{n}')); jobs.append((f['hdri']['4k']['hdr']['url'],f'{R}/hdri/{n}.hdr'))
def plan_m(n):
    f=json.loads(get(f'https://api.polyhaven.com/files/{n}')); i=json.loads(get(f'https://api.polyhaven.com/info/{n}'))
    meta[n]={'poly':i.get('polycount'),'dim':i.get('dimensions')}
    g=f['gltf']['1k']['gltf']; d=f'{R}/models/{n}'; jobs.append((g['url'],f'{d}/{n}.gltf'))
    for p,v in g.get('include',{}).items(): jobs.append((v['url'],f'{d}/{p}'))
def safe(fn):
    def w(a):
        for k in range(3):
            try: return fn(*a) if isinstance(a,tuple) else fn(a)
            except Exception as e: err=e
        print('FAIL',a,err)
    return w
with ThreadPoolExecutor(16) as ex:
    list(ex.map(safe(plan_t),TEX)); list(ex.map(safe(plan_h),HDR)); list(ex.map(safe(plan_m),MOD))
    print(len(jobs),'files'); list(ex.map(safe(save),jobs))
json.dump(meta,open(f'{R}/meta.json','w'),indent=0)
for n in MOD: print(n,meta.get(n))
print({n:meta[n]['dim'] for n in TEX if n in meta})
