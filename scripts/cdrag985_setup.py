"""Pin only the authorized predecessor paths; freeze word lists before search."""
from cdrag985_common import *
def setup():
    clock('stage0_before'); t=time.monotonic()
    write(R/'START.json',dict(start_utc=START.isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),limits=dict(awake_seconds=14400,machine_seconds=12000,workers=1,stage0_seconds=1200,stage1_seconds=6000,stage1_stop_elapsed=8100),owned=['scripts/cdrag985_*','results/crib_drag_985_20261103/','notes/CRIB_DRAG_20261103.md','ledger files'],inputs='Named 972/976/977/979/980/944 sources and synthetic development plants only. No Eye input bytes or hashes in stages0-3.'))
    fold('START')
    paths=list((ROOT/'scripts').glob('fnc972_*'))
    paths += [ROOT/'scripts'/s for s in ['fnrt976_engine.cpp','fnob979_engine.cpp']]
    paths += [OLD/n for n in ['PILOT_FREEZE.json','CELL_TABLE.json','ENGINE_SPEC.md','GENERATED_MANIFEST.json']]
    paths += sorted((OG/'inputs').glob('*.json')) + sorted((OG/'answers').glob('*.json'))
    paths += [OG/'MENU.json', OG/'GROUPS.json']
    paths += [ROOT/'results/fn_beam_977_20261103'/n for n in ['MODELS.json','SOURCE_FREEZE.json']]
    paths += [ROOT/'results/marathon68_980_20261103'/n for n in ['CELL_TABLE980.json','MENU_INDEX980.json','PILOT_FREEZE980.json']]
    paths += [ROOT/'results/form_templates_20261102'/n for n in ['MENU_RULE.md','MENU_BUILD.json','MENU_SOURCES.json']]
    paths += [ROOT/'notes'/n for n in ['FREE_NAMING_CRIB_20261103.md','FREE_NAMING_REDTEAM_20261103.md','FREE_NAMING_BEAM_20261103.md','FREE_NAMING_ORDERED_BEAM_20261103.md','MARATHON68_FORM_CRIBS_20261103.md']]
    lane=Path.home()/'code/NoitaEyePuzzle-lane3/results/fn_redteam_976_20261103'
    paths += [lane/n for n in ['ENGINE_SEAL.json','LADDER_FREEZE976.json','GENERATED_MANIFEST.json']]
    paths += [lane/'generated/engine']
    for row in read(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json').values():
        p=ROOT/row['path']; assert sha(p)==row['sha256']; paths.append(p)
    models=read(ROOT/'results/fn_beam_977_20261103/MODELS.json')
    for b in models['books']:
        p=ROOT/f"results/fn_beam_977_20261103/generated/books/A{b['A']}_{b['book']}.txt"
        assert sha(p)==b['normalized_sha256']; paths.append(p)
    for m in models['models']:
        p=ROOT/m['path']; assert sha(p)==m['sha256']; paths.append(p)
    write(R/'PINS.json',dict(files={str(p):dict(sha256=sha(p),bytes=p.stat().st_size) for p in sorted(set(paths)) if p.is_file()},missing=[str(p) for p in paths if not p.is_file()],scope='Exact allowlisted paths; no scratch search, Eye packet access, protected jobs or writes to another clone.'))
    spec=read(ROOT/'results/marathon68_980_20261103/PILOT_FREEZE980.json')['shapes']
    cells=read(ROOT/'results/marathon68_980_20261103/CELL_TABLE980.json')['cells']
    vocab={}; info=[]
    for A in [27,30]:
        counter=collections.Counter()
        for b in models['books']:
            if b['A']==A:
                text=(ROOT/f"results/fn_beam_977_20261103/generated/books/A{A}_{b['book']}.txt").read_text()
                counter.update(re.findall('[^ ]+',text))
        words=sorted(counter,key=lambda w:(-counter[w],w))
        vocab[A]=words
        for size in [2000,8000,32000]:
            p=G/f'vocab/A{A}_{size}.txt'; p.write_text('\n'.join(words[:size])+'\n')
            info.append(dict(A=A,requested=size,actual=min(size,len(words)),sha256=sha(p),path=str(p.relative_to(ROOT)),unique_source_words=len(words)))
    coverage=[]
    for cell in cells:
        rule,A=cell['rule'],cell['A']; shape=spec[cell['S_star']]
        for pi in range(2):
            name=f'{rule}_A{A}_{pi}'; _,ans=plant(name); texts=ans['source']['text']; tokens=[]
            for b,(s,n,k) in enumerate(zip(texts,OPEN,shape)):
                # Tokens intersecting the missing part, including artificial seams
                # and clipped source/body boundaries, are counted explicitly.
                for m in re.finditer('[^ ]+',s):
                    if m.end()>n and m.start()<k:
                        tokens.append(dict(body=b,start=m.start(),end=m.end(),word=m.group(),fragment=s[max(n,m.start()):min(k,m.end())]))
            sizes={}
            for size in [2000,8000,32000]:
                vs=set(vocab[A][:size]); hit=sum(x['word'] in vs for x in tokens)
                sizes[str(size)]=dict(covered=hit,total=len(tokens),fraction=hit/len(tokens) if tokens else 1.0)
            coverage.append(dict(plant=name,shape=cell['S_star'],tokens=len(tokens),sizes=sizes,oov32k=[x for x in tokens if x['word'] not in set(vocab[A][:32000])]))
    write(R/'VOCAB.json',dict(lists=info,coverage=coverage,ordering='descending exact normalized-book token frequency, Unicode lexicographic ties; no plaintext-dependent additions',escape=dict(enabled=True,reason='At least one plant is below90% at32k; fragments/seams must stay reachable',max_nonspace_length=136,branches='All strings over A-1 nonspace letters through the next space, or a clipped string at the target boundary, including empty string for repeated/leading spaces; one logical wide word branch. Dictionary children precede residual escape children; overlap excluded; no language pruning.',bound_reason='136 is the maximum complete body length, frozen from public geometry, not fitted to answers.')))
    charge('stage0_pins_vocab',time.monotonic()-t); clock('stage0_checkpoint',lists=len(info),plants=len(coverage))
if __name__=='__main__': setup()
