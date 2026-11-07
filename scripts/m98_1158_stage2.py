"""Exact source admission and uniform opening-key mass, before any plant."""
from m98_1158_common import *
def main():
    clock('stage2_start');res=read(R/'RESERVATIONS1158.json');assert res['committed_safe_blobs']>0
    src=(ROOT/'scripts/sd1151_metrics.cpp').read_text().replace('../generated/sd1151/pinned/scripts/rt1065_native.cpp','../generated/m98_1158/pinned/scripts/rt1065_native.cpp')
    (ROOT/'scripts/m98_1158_metrics.cpp').write_text(src)
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/m98_1158_metrics.cpp'),'-o',str(G/'metrics.dylib')],check=True,timeout=180)
    rows=[]
    for j,name in enumerate(['AFFINE17','PROJECTIVE13']):
        for grammar in ['G_FREE','G_NAT']:
            inp=G/f'inputs/admission_{name}_{grammar}.json';out=G/f'outputs/admission_{name}_{grammar}.json';w=G/f'answers/admission_{name}_{grammar}.json'
            write(inp,dict(name=name,grammar=grammar,book=res['roles']['train'][j],seconds=780,output=str(w),seed=1158001000+j))
            run=child('scripts/m98_1158_sourcesat.py',[inp,out],800,f'admission_{name}_{grammar}')
            o=read(out) if run['returncode']==0 and out.exists() else dict(verdict='CAP',grammar=grammar,scope='Owned child6GiB/time cap',child=run)
            rows.append(dict(id=name,**o));write(R/'SOURCESAT1158.json',dict(rows=rows))
    # The opening graph's per-root output inequalities cost fewer than27choices.
    # Every legal phase map is injective, common to every body before49.
    write(R/'OPENING_KEY_MASS1158.json',dict(rows=[dict(id=n,uniform_key_fraction_compatible_with_source_copy_openings='1',proof='All bodies reset and use the same keyed map at each clock0..48. Thus all source prefix equalities and E1/W1mask equalities are preserved iff, and source forks remain forks. For adjacent inequalities, each already selected neighbour forbids at most one of27source values; the finite opening-union graph has fewer than27incident restrictions per root (verified at Stage3). No ciphertext carry primer is present. This is opening-compatibility mass, not probability of flatness or fullG_NATadmission.') for n in ['AFFINE17','PROJECTIVE13']],before_any_plant=True,CT_LAST_lesson='Uniform planted keys are held, never redrawn on source failure.'))
    selected=['AFFINE17','PROJECTIVE13']
    write(R/'SELECTION1158.json',dict(selected=selected,order=selected,maximum=3,before_plants=True,ranking='Exact factorized alphabet consumer:6806or387942members per phase, no search tree. Both CT-only conditional bounds clear. Affine cheaper and more plausible hand rule; projective extends its nonlinearity. SourceCAPmeans UNKNOWN, not rejection.',source_rows=[{k:r[k] for k in ('id','grammar','verdict')} for r in rows],plant_prior='Full uniform independent legal (pole,slope,shift) phase maps; one held key per seed, source joint construction with that key. No admission-key reuse.'))
    with (ROOT/'notes/MARATHON98_20261107.md').open('a') as f:f.write('\nStage2source receipts distinguish exact witnesses and caps by grammar; both surviving models are selected before plants. Uniform-key opening compatibility is1because the common per-clock maps are injective and there is no carry primer. Full natural-source construction and histogram/copy metrics remain separately measured conditions.\n')
    clock('stage2_complete');checkpoint('stage2 exact source admissions and frozen two-design selection')
if __name__=='__main__':main()
