"""Freeze Noita-native whole-key menus before any synthetic plant exists."""
from m70_990_common import *
from m70_990_native import write_binary
import xml.etree.ElementTree as ET

def uncomment_lua(text):
    # Retain quoted tokens; remove Lua line/long comments without evaluating Lua.
    result=[];i=0
    while i<len(text):
        if text.startswith('--',i):
            long=re.match(r'--\[(=*)\[',text[i:])
            if long:
                end=']'+long[1]+']';j=text.find(end,i+len(long[0]));i=len(text)if j<0 else j+len(end)
            else:
                j=text.find('\n',i);i=len(text)if j<0 else j
            result.append(' ')
        elif text[i]in '\"\'':
            quote=text[i];j=i+1
            while j<len(text):
                if text[j]=='\\':j+=2;continue
                if text[j]==quote:j+=1;break
                j+=1
            result.append(text[i:j]);i=j
        else:result.append(text[i]);i+=1
    return ''.join(result)

def catalogs():
    out={kind:{}for kind in ['actions','references','runes','materials']}
    def add(kind,label,build,path):
        if not label:return
        row=out[kind].setdefault(label,dict(label=label,provenance=[]))
        row['provenance'].append(dict(build=build,path=path))
    for build in ['oct2020','current']:
        root=G/'assets'/build
        for p in sorted(root.rglob('*')):
            if not p.is_file():continue
            name=str(p.relative_to(root));ext=p.suffix.lower()
            if ext in ['.lua','.xml','.txt']:
                text=p.read_text(encoding='utf8',errors='replace')
                if ext=='.lua':text=uncomment_lua(text)
                for label in re.findall(r'\$([A-Za-z_][A-Za-z_0-9]*)',text):add('references',label,build,name)
                if name=='data/scripts/gun/gun_actions.lua':
                    for label in re.findall(r'\bid\s*=\s*[\"\']([^\"\']+)[\"\']',text):add('actions',label,build,name)
                if name=='data/materials.xml':
                    # Noita's material XML has duplicate attributes and does not
                    # satisfy a strict XML parser. Read literal record names;
                    # do not repair or execute the game's configuration.
                    cleaned=re.sub(r'<!--.*?-->','',text,flags=re.S)
                    for tag in re.findall(r'<CellData(?:Child)?\b[^>]*>',cleaned,re.S):
                        field=re.search(r'\bname\s*=\s*[\"\']([^\"\']+)[\"\']',tag)
                        if field:add('materials',field[1],build,name)
            if 'rune' in name.lower():
                add('runes',Path(name).stem,build,name)
                if ext=='.xml':
                    try:
                        for e in ET.fromstring(p.read_bytes()).iter():
                            if e.get('name'):add('runes',e.get('name'),build,name)
                    except ET.ParseError:pass
    return {kind:list(v.values())for kind,v in out.items()}

def main():
    clock('2 before proposals');assert not list((G/'answers').glob('*.json'))
    cats=catalogs();write(G/'native_catalogs.json',cats)
    lines=(ROOT/'notes/IDEAS.md').read_text().splitlines()
    terms=['Eye-themed spell/perk/item definitions','111: Historical localization','A79 |','S04 |']
    quotes=[next(s for s in lines if t in s)for t in terms]
    roles=['Noita engine programmer','Finnish localiser of the game','pixel and glyph artist on the game','dataminer and modder']
    kinds=['actions','references','runes','materials'];proposals=[];menuindex=[]
    for person,(role,kind)in enumerate(zip(roles,kinds)):
        for method,mechanism,A in [('keyword','CL',27),('digest','B3',30)]:
            ident=f'B{2*person+1+(mechanism=="B3"):02d}';keys=[dict(v,kind='real')for v in cats[kind]]
            assert keys,(kind,'empty table')
            # Same complete-key recipe applied to reversed native labels.
            seen={k['label']for k in keys};decoys=[]
            for row in keys:
                label=row['label'][::-1]
                if label in seen:continue
                decoys.append(dict(label=label,kind='decoy',provenance=row['provenance']));seen.add(label)
                if len(decoys)>=math.ceil(len(keys)*.1):break
            assert len(decoys)>=math.ceil(len(keys)*.1)
            combined=keys+decoys
            path=G/'menus'/(ident+'.json');write(path,combined)
            binary=G/'menus'/(ident+'.bin');write_binary(binary,combined,mechanism,A)
            row=dict(id=ident,kind='B',persona=role,source=kind,mechanism=mechanism,A=A,real_keys=len(keys),decoy_keys=len(decoys),whole_key_bits=math.log2(len(combined)),naming='All83 sites fixed by SHA256 hash-priority sorting of native label plus glyph0..82, domain M70-native-deck; tie glyph ID. No free name or extra seed.',actions='CL first4 retained a-z/space letter indices, cyclic repetition if shorter.'if mechanism=='CL'else 'B3 six SHA256 domain M70-native-action bytes modulo13; exact949 actions/delayed3 reader.',grammar='Owner-copy table labels in archive/build encounter order; merge identical labels across builds and keep provenance; no Eye selection, no language score. Decoys reverse native labels and use the identical whole-key expansion.',range='83-card permutation; reader sites3a (CL/A27) or floor83a/A (B3/A30). Every emitted card moves outside reader bank before next emission; no adjacent doubles. Identical resets plus injective readers give shared openings and exact first fork; conditioned six-history copies give18 shifted isomorphs.',novelty='NEW scoped whole-key menu',nearest_row_quoted=quotes[person],novelty_scope='New finite native-label dictionary and completely paid hash-priority naming/actions under existing CL or B3 puzzle rules. Earlier native lists/codebooks and seed sweeps are credited; not a new cipher family or worldwide novelty claim.',menu_path=str(path.relative_to(ROOT)),menu_sha256=sha(path),binary_path=str(binary.relative_to(ROOT)),binary_sha256=sha(binary),real_label_hash=digest([k['label']for k in keys]),decoy_label_hash=digest([k['label']for k in decoys]),cap_seconds=1200)
            proposals.append(row);menuindex.append({k:row[k]for k in ['id','A','mechanism','real_keys','decoy_keys','menu_path','menu_sha256','binary_path','binary_sha256']})
    blocked=[]
    for i,(role,A,consumer)in enumerate(zip(roles,[27,30,27,30],['984 CL SW','982 B3 SE','984 CL SW','982 H2 SE'])):
        blocked.append(dict(id=f'A{i+1:02d}',kind='A',persona=role,A=A,consumer=consumer,status='EXTERNAL_INPUT_BLOCKED',natural_source=['tablet and lore translation values','Finnish translation values','rune font/glyph captions','book and message translation values'][i],reason='Complete pinned WAK indices contain no translations or font definitions; copied loose directories have none. No game-file download authorized. Forced opening/copy grammar cannot be filled from missing natural string values; identifiers are not substituted.',menu_sha256=None,decoy_sha256=None,nearest_row_quoted=quotes[i],novelty='EXTENSION of gated consumer with unavailable natural source'))
    write(R/'MENUS990.json',dict(menus=menuindex,native_catalogs_sha256=sha(G/'native_catalogs.json'),native_catalog_counts={k:len(v)for k,v in cats.items()}))
    config=dict(before_any_plant=True,before_eye_access=True,personas_are_one_executor_roles=True,proposals=proposals+blocked,new_proposals=8,total_proposals=12,awake_start=START.isoformat(),limits=dict(awake_seconds=14400,machine_seconds=12000,workers=1),model='Nine reset bodies, public glyph IDs,1027 positions, no crib; complete key is one native label index. Full domain includes decoys. No RNG seeds or native routine asserted.',pilot='Two fresh sealed synthetic plants perB proposal; full-domain decoder must recover exactly2/2 with no wrong/decoy full decode. Every returned key physically replayed and checked by unchanged984/982 consumer.',gate='Four further fresh planted cases perB proposal with fresh committed-source-disjoint books; select lowest candidate index before revealing truth;>=3/4 >=1007/1027, residuals legal-key ciphertext-equivalent, every message exact re-encryption; unique plaintext requires exact recovery. Two certified matched nulls perplant search the full key domain and must be exhaustive empty. Any wrong or decoy survivor makesLOOSE and fails. Seal alloutputs before answers are opened.',eye='Only after passing gate and pushed GATE990.md/EYE_RUN990.md: four certified Eye-parent nulls first, seeds990900000+4j+i, each full-domain, then exactly one full-domain Eye sweep. No rerun, no fitting. Every survivor separate physical replay and unchanged consumer. Any readable Eye output stops all other science.',seeds=dict(pilot='990100000+1000j+i',gate='990200000+1000j+i',gate_null='990300000+8j+2i+k',eye_null='990900000+4j+i'),selection='All eight availableB menus inB01..B08 order. TypeA remains blocked. Freeze menus, decoder, source packet grammar, sourcebooks and success rule before any plant. No native phase: SHA256 is an experiment recipe and no claim about Noita internals.',sources_sha256=sha(R/'SOURCES990.json'),menus_sha256=sha(R/'MENUS990.json'),reused_sources={p:sha(ROOT/p)for p in ['scripts/lfnm984_physical.py','scripts/lfnm984_nulls.py','scripts/m68c982_source.py','scripts/engrt949_model.py','scripts/lfn981_engine.cpp','scripts/fnrt976_engine.cpp']},novelty_inputs={p:sha(ROOT/p)for p in ['notes/IDEAS.md','data/research-map.json']})
    write(R/'PROPOSALS990.json',config)
    clock('2 proposals checkpoint',proposals=12,kindB=8,kindA_blocked=4,domains=[p['real_keys']+p['decoy_keys']for p in proposals])
if __name__=='__main__':main()
