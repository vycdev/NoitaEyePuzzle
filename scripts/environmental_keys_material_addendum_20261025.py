"""Complete four material-texture profiles missed by an opening-tag-only scan.

Uses exactly the frozen transformations and families, with old artwork strings,
seeds, bit keys and initial decks excluded by exact identity. No old result is
rerun/regraded and no scorer or cipher rule is changed.
"""
import collections, csv, itertools, json, os, pickle, shutil, sys, time
import environmental_keys_20261025 as t
BASE=t.OUT;BG=t.GEN;EXT=BASE/'material_addendum';EG=EXT/'generated';EG.mkdir(parents=True,exist_ok=True)
def init():
    t.clock('material addendum input extraction, no new target access')
    rows=json.loads((BG/'MATERIAL_NEW_CANDIDATES.json').read_bytes());old=json.loads((BG/'CANDIDATES.json').read_bytes());assert len(rows)==4
    for i,r in enumerate(rows):r['id']=f'M{i+1:04d}'
    original=set(k['key'] for k in json.loads((BG/'KEYS.json').read_bytes())['keys']);oldseeds={r['seed'] for r in json.loads((BG/'SEEDS.json').read_bytes())['entries']}
    t.OUT=EXT;t.GEN=EG
    import environmental_keys_extract_20261025 as extract
    extract.ROWS=rows;extract.ART=[];extract.key_variants();t.save('generated/CANDIDATES.json',rows)
    kr=t.load('generated/KEYS.json');aliases=[k for k in kr['keys'] if k['key'] in original];new=[k for k in kr['keys'] if k['key'] not in original]
    for i,k in enumerate(new):k['id']=f'MK{i+1:04d}'
    kr['keys']=new;kr['distinct_keys']=len(new);kr['covered_prior_artwork_literal_aliases']=len(aliases);t.save('generated/KEYS.json',kr)
    sr=t.load('generated/SEEDS.json');oldaliases=[r for r in sr['entries'] if r['seed'] in oldseeds];sr['entries']=[r for r in sr['entries'] if r['seed'] not in oldseeds];sr['covered_prior_artwork_seed_aliases']=len(oldaliases);t.save('generated/SEEDS.json',sr)
    (EG/'seeds.txt').write_text(''.join(str(r['seed'])+'\n' for r in sr['entries']),encoding='ascii')
    with (EXT/'CANDIDATES.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f);w.writerow(['candidate','kind','values','radix','origin'])
        for r in rows:
            for o in r['origins']:w.writerow([r['id'],r['kind'],''.join(map(str,r['values'])),r['radix'],json.dumps(o,separators=(',',':'))])
    t.save('SCOPE.json',dict(utc=t.utc(),reason='Final source audit found Graphics.texture_file and EdgeGraphics.Image.filename inside material cell blocks; initial supplement only searched CellData opening-tag attributes. Same frozen regular-strip grammar yields four additional profiles, all in temple material textures. This is a source coverage correction, before inspecting any outcome from these four profiles.',base_candidates=4,new_literal_keys=len(new),literal_keys_covered_by_base=len(aliases),new_seed_values=len(sr['entries']),seed_values_covered_by_base=len(oldaliases),source=t.pin(BASE/'MATERIAL_TEXTURES.json'),base_key_material=[t.pin(BG/n) for n in ['KEYS.json','SEEDS.json','CESSATION_KEYS.json','PROCEDURE_MATERIAL.pkl']],unknown_key_fits=0,gate_credit=0))
    print('MATERIAL ADDENDUM',len(new),'new literals',len(sr['entries']),'new seeds',flush=True)
def main():
    init()
    for key in ['TEMP','TMP']:(EG/'tmp').mkdir(exist_ok=True);os.environ[key]=str(EG/'tmp')
    (EG/'numba-cache').mkdir(exist_ok=True);os.environ['NUMBA_CACHE_DIR']=str(EG/'numba-cache')
    import environmental_keys_sweep_20261025 as literal
    literal.calibrate()
    import environmental_keys_decks_20261025 as proc
    original_material=proc.material
    previous_decks=pickle.loads((BG/'PROCEDURE_MATERIAL.pkl').read_bytes())[1]
    def exclude_previous_decks():
        banks,old=original_material();return banks,old+[(f'base_artwork_{d["id"]}',d['deck']) for d in previous_decks]
    proc.material=exclude_previous_decks;proc.controls();proc.prepare()
    import environmental_keys_cessation_20261025 as cessation
    original_makekeys=cessation.makekeys;oldbits={bytes(r['bits']) for r in json.loads((BG/'CESSATION_KEYS.json').read_bytes())}
    def exclude_previous_bitkeys():
        rows=original_makekeys();aliases=sum(bytes(r['bits']) in oldbits for r in rows);rows=[r for r in rows if bytes(r['bits']) not in oldbits]
        for i,r in enumerate(rows):r['id']=i
        t.save('generated/CESSATION_KEYS.json',rows);t.save('CESSATION_BIT_ALIASES.json',dict(exact_prior_bit_keys_skipped=aliases,new_bit_keys=len(rows)));return rows
    cessation.makekeys=exclude_previous_bitkeys;cessation.controls()
    import environmental_keys_seeded_20261025 as seeded
    seeded.OLD=t.ROOT/'results/rng_seeded_decks_20261024';seeded.OG=seeded.OLD/'generated';seeded.EXE=EG/'seeded.exe'
    seeded.controls();seeded.prepare()
    t.clock('material addendum frozen target release')
    t.save('TARGET_RELEASE.json',dict(utc=t.utc(),literal_source=t.pin(t.ROOT/'scripts/environmental_keys_sweep_20261025.py'),material_driver=t.pin(t.ROOT/'scripts/environmental_keys_material_addendum_20261025.py'),key_files=[t.pin(EG/n) for n in ['KEYS.json','SEEDS.json','CANDIDATES.json','CESSATION_KEYS.json','PROCEDURE_MATERIAL.pkl']],coverage='Only values not already covered in completed base artwork tests. All standard controls pass first; no target-dependent choice.',gate_credit=0))
    literal.run('main');literal.run('extra');proc.run();cessation.run();seeded.run()
    import environmental_keys_inspect_20261025 as inspection
    inspection.literal();inspection.procedure();inspection.selection()
    print('MATERIAL ADDENDUM COMPLETE',flush=True)
if __name__=='__main__':main()
