"""Task-owned latent frontend derived from964; no historical runtime imports."""
from jp1088_common import *
def main():
    src=(ROOT/'scripts/jl964_geometry.py').read_text().replace('from jl964_common import *',
       "from jp1088_common import *\nFORM=read(ROOT/'results/crib_rung_20261102/FORM.json')")
    (ROOT/'scripts/jp1088_geometry.py').write_text(src)
    (ROOT/'scripts/jp1088_cube.py').write_text((ROOT/'scripts/jl964_cube.py').read_text())
    src=(ROOT/'scripts/jl964_smt.py').read_text().replace('from jl964_common import *',
       'from jp1088_common import *\nfrom jp1088_physical import physical,maps')
    src=src.replace('from jl964_geometry import','from jp1088_geometry import')
    src=src.replace('from jl964_cube import','from jp1088_cube import')
    src=src.replace('PH.encode(key,b)','physical(key,[b])[0]')
    marker="    mark('paths_built')"
    assert marker in src
    src=src.replace(marker,'''    # A passage is a partial OUTPUT relabelling. The delayed action history
    # agrees only when its entering three source letters also agree. The
    # implication is exact with latent context; no context crib is invented.
    transport_constraints=0
    for h in p.get('passages',[]):
        i,j,si,sj,ll=h['i'],h['j'],h['start'],h['other_start'],h['length']
        if si<3 or sj<3:continue
        mapping={};reverse={};iso=True
        for d in range(ll):
            c,v=p['cipher'][i][si+d],p['cipher'][j][sj+d]
            if (c in mapping and mapping[c]!=v) or (v in reverse and reverse[v]!=c):iso=False;break
            mapping[c]=v;reverse[v]=c
        if not iso:continue
        gate=Z.And([plain[i][si+d]==plain[j][sj+d] for d in range(-3,ll)])
        for c,v in sorted(mapping.items()):
            add(Z.Implies(gate,pos(histories[i][si],c)==pos(histories[j][sj],v)))
            transport_constraints+=1
    mark('transport_paths_built')
    mark('paths_built')''')
    src=src.replace('class_digest=p[\'class_digest\'],class_count=len(groups),',
        "class_digest=p['class_digest'],class_count=len(groups),transport_constraints=transport_constraints,")
    (ROOT/'scripts/jp1088_smt.py').write_text(src)
    write(R/'LATENT_BUILD1088.json',dict(base=pin(ROOT/'scripts/jl964_smt.py'),
          files=[pin(ROOT/'scripts'/f'jp1088_{s}.py') for s in ('smt','geometry','cube','physical')]))
if __name__=='__main__':main()
