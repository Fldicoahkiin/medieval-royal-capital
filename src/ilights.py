"""warm practical lights for the interiors (world coordinates)"""
import bpy
CA=[(62+13+6.8*(i+1),86,46+9.4,170.) for i in range(5)]+[(62+61.05,86,46+10.6,260.),(62+88.2,86,46+3.4,120.),(62+66,77.4,47.6,26.),(62+66,94.6,47.6,26.)]
HA=[(-207+x,93+7.25,74+8.2,190.) for x in (18.6,24.4,30.2)]+[(-207+20.14,93+13.75-1.5,74+1.1,95.),(-207+12.2,93+7.25,74+3.4,45.)]
CH=[(-196+x,157,74+6.9,70.) for x in (4.,10.,16.)]+[(-196+24.,157,74+3.2,45.)]
def add(col):
    for n,L in(('Cathedral',CA),('Hall',HA),('Chapel',CH)):
        for i,(x,y,z,e) in enumerate(L): l=bpy.data.lights.new(f'{n}_{i}','POINT'); l.energy=e*1.5; l.color=(1.,.60,.28); l.shadow_soft_size=.45; o=bpy.data.objects.new(f'{n}_{i}',l); o.location=(x,y,z); col.objects.link(o)
