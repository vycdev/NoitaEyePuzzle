from bp1206_common import *
from bp1206_supervisor import run
clock('stage1_geometry_basis')
with(G/'logs/build_geometry.log').open('w')as f:m=run(['/usr/bin/clang++','-O3','-std=c++17','scripts/bp1206_geometry.cpp','-o',str(G/'geometry')],120,G/'logs/build_geometry.resource.json',stdout=f)
assert m['reason']=='EXIT',(G/'logs/build_geometry.log').read_text()
with(G/'logs/geometry.log').open('w')as f:m=run([str(G/'geometry'),str(G/'outputs/geometry.json')],120,G/'logs/geometry.resource.json',stdout=f)
assert m['reason']=='EXIT';dump('GEOMETRY1206',read(G/'outputs/geometry.json')|dict(resource=m));print('GEOMETRY PASS',flush=True)
