"""Exact-path pins, committed source metadata and prior-work coverage."""
from wm1021_common import *

def metadata(obj):
    ids=set();hashes=set()
    def walk(z,k='',trail=()):
        # Candidate catalogues and inherited exclusion lists are not evidence
        # that a book was actually used or reserved. Earlier summaries can
        # reflect entire public catalogues in these fields.
        if any(any(t in a for t in ['candidate','rejected','catalog','excluded']) for a in trail+(k,)):
            return
        if isinstance(z,dict):
            for a,b in z.items():walk(b,str(a).lower(),trail+(k,))
        elif isinstance(z,list):
            eligible=any('reserv' in a or a in ['books','book_ids','used_ids','excluded_ids','used_books','chosen'] for a in trail+(k,))
            if eligible and all(type(a)is int for a in z):ids.update(a for a in z if 10<a<100000)
            for a in z:walk(a,k,trail)
        elif type(z)is int and 10<z<100000 and (k in ['book','book_id','bid','gutenberg_id','pg_id','ebook_id'] or
               k=='id' and any('book' in a for a in trail)):
            ids.add(z)
        elif isinstance(z,str):
            hashes.update(re.findall(r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])',z))
            ids.update(map(int,re.findall(r'(?:/ebooks/|/epub/|pg|A27_|A30_)(\d{3,6})',z)))
    walk(obj);return ids,hashes

def main():
    clock('stage0_before')
    paths={
      'packet_hash_only':ROOT/'results/c1k1_eye_run_20261102/generated/EYE_INPUT.json',
      'null959':ROOT/'scripts/efrt959_nulls.py',
      'null959_extensions':ROOT/'scripts/efrt959_null_extensions.py',
      'tolerant_source':ROOT/'scripts/tol1001_engine.cpp',
      'tolerant_binary':LANE1/'results/tolerant_gate98_1011_20261104/generated/engine',
      'checker1011':ROOT/'scripts/tq1011_certificate.py',
      'encrypter':ROOT/'scripts/rf1017_physical.py',
      'relation_source':ROOT/'scripts/rf1017_relation.cpp',
      'relation_binary':ROOT/'results/relation_forms_1017_20261104/generated/relation_engine',
      'language_source':ROOT/'scripts/lg1013_engine.cpp',
      'language_binary':LANE3/'results/language_naming_1013_20261104/generated/engine',
      'B2_source':ROOT/'scripts/a27_speed946_engine.cpp',
      'B2_physical':ROOT/'scripts/a27_speed946_physical.py',
      'B2_auth':ROOT/'results/b2_eye_964_20261103/AUTHORIZATION.json',
      'B2_result':ROOT/'results/b2_eye_964_20261103/EYE_RESULT_B2.json',
      'v3_source':ROOT/'scripts/a27_eye957_v3collect.py',
      'v3_freeze':ROOT/'results/a27_speed_20261102/PACKAGE_FREEZE_B2.json',
      'MENU1015':LANE1/'results/tolerant_windows_1015_20261104/MENU1015.json',
    }
    # Resolve named variants by committed pin metadata, never a bulk search.
    for role in ['B2_source','MENU1015']:
        if not paths[role].exists():paths.pop(role)
    for A in [27,30]:
        paths[f'table_A{A}']=ROOT/f'results/relation_forms_1017_20261104/generated/tables/{A}_M61_A4.actions'
        paths[f'LM_A{A}']=LANE3/f'results/language_naming_1013_20261104/generated/models/A{A}_order5.bin'
        paths[f'opening_menu1013_A{A}']=LANE3/f'results/language_naming_1013_20261104/generated/EYE_MENU_A{A}.json'
    roles=LANE1/'results/first_symbol_framing_1020_20261104/ROLES1020.json'
    remote=subprocess.check_output(['git','rev-parse','origin/main'],cwd=ROOT,text=True).strip()
    role_rel=str(roles.relative_to(LANE1))
    rp=subprocess.run(['git','cat-file','-e',remote+':'+role_rel],cwd=ROOT,capture_output=True)
    if rp.returncode==0:
        raw=subprocess.check_output(['git','show',remote+':'+role_rel],cwd=ROOT)
        assert hashlib.sha256(raw).hexdigest()==sha(roles)
        paths['ROLES1020']=roles
        c0=dict(handoff_pushed=True,roles_sha256=sha(roles),role='BASE',
                convention='The unchanged1020 BASE comparison: c0 metadata outside rearrangement; drop c0; common reset before retained body.',
                qualification='ROLES1020 has multiple OPEN roles, no selected c0 winner. CT and KEY use different initial conditions; BASE results are not coverage of those roles. No1020 role experiment is repeated.')
    else:c0=dict(handoff_pushed=False,role='BASE',convention='933: drop c0; common reset per retained body')
    pins={k:dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for k,p in paths.items()}
    assert pins['packet_hash_only']['sha256']=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
    write(R/'PINS1021.json',dict(start_utc=START.isoformat(),origin_snapshot=remote,pins=pins,
          c0=c0,packet_parsed=False,owned_paths=['scripts/wm1021_*','results/whole_message_1021_20261104/','notes/WHOLE_MESSAGE_DESIGNS_20261104.md','notes/pending/step1021_IDEAS_ROWS.md']))
    rows=[];ids=set();hashes=set()
    snapshots=[(ROOT,remote),(LANE1,'HEAD'),(LANE3,'HEAD')]
    for root,ref in snapshots:
        names=subprocess.check_output(['git','ls-tree','-r','--name-only',ref,'results'],cwd=root,text=True).splitlines()
        allowed=[p for p in names if len(Path(p).parts)==3 and
                 re.search(r'(?:1004|100[6-9]|101[0-9]|1020)',Path(p).parts[1]) and
                 re.search(r'SOURCE|BOOK|RESERV|FRESHNESS|MODELS',Path(p).name,re.I) and p.endswith('.json') and
                 not any(t in p for t in ['jl964','joint_long','hy1019','generated/'])]
        write(G/f'metadata_allowlist_{root.name}.json',dict(root=str(root),ref=ref,paths=allowed))
        for p in allowed:
            raw=subprocess.check_output(['git','show',ref+':'+p],cwd=root)
            try:obj=json.loads(raw)
            except ValueError:continue
            a,b=metadata(obj);ids|=a;hashes|=b
            rows.append(dict(root=str(root),ref=ref,path=p,sha256=hashlib.sha256(raw).hexdigest(),book_ids=sorted(a)))
    write(G/'committed_metadata.json',rows)
    write(R/'FRESHNESS1021.json',dict(snapshot=remote,metadata_count=len(rows),metadata_sha256=sha(G/'committed_metadata.json'),
          excluded_ids=sorted(ids),excluded_hashes=sorted(hashes),scope='Committed source/reservation metadata1004,1006-1020 in origin and named clones; inherited exclusions retained conservatively.',
          private_or_runtime_outputs_read=False))
    coverage();clock('stage0_checkpoint',pins=len(pins),metadata=len(rows))

def coverage():
    pat=re.compile(r'transpos|revers|end.key|back.to.front|rail.?fence|columnar|interleav|whole.message',re.I)
    hits=[]
    lines=(ROOT/'notes/IDEAS.md').read_text().splitlines()
    for n,line in enumerate(lines,1):
        if pat.search(line):hits.append(dict(source='notes/IDEAS.md',line=n,text=line))
    obj=read(ROOT/'data/research-map.json')
    def walk(z,trail=''):
        if isinstance(z,dict):
            for k,v in z.items():walk(v,trail+'/'+k)
        elif isinstance(z,list):
            for i,v in enumerate(z):walk(v,trail+'/'+str(i))
        elif isinstance(z,str)and pat.search(z):hits.append(dict(source='data/research-map.json',field=trail,text=z))
    walk(obj)
    write(G/'prior_keyword_inventory.json',hits)
    out=['# Whole-message coverage1021','',
      'This inventory searches only the two owner-named public ledgers. All keyword matches, including false positives, are retained in the ignored authenticated inventory. No previous experiment is rerun.','',
      'The closest whole-message antecedents are steps710 (input-block reversal), 835 (EOF reset E=R B R), and837 (complete cold reversal/fault audit). Steps830/833 concern probability reversal, not a decrypting consumer. Steps961 REVERSE6 and974 keyword-columnar/weave permute the initial naming, not the message. Historical ordinary transposition/list and reversed-glyph framing screens have their original cipher/alphabet scope.','',
      'New scope: a finite permutation interface around the exact1011/1017/1013 consumers, mapped positional cribs, explicit first true-key contradiction and a model-scoped legality coverage proof. No new-family claim for reversal conjugacy.','',
      f'Inventory SHA256: {sha(G/"prior_keyword_inventory.json")}; {len(hits)} matched fields/lines.','']
    for h in hits:
        text=h['text'];loc=str(h.get('line',h.get('field')))
        # Commit every matching location and a compact excerpt; full line bytes are authenticated.
        out.append(f'- `{h["source"]}:{loc}` ({hashlib.sha256(text.encode()).hexdigest()[:12]}): '+text[:650].replace('\n',' '))
    (R/'COVERAGE1021.md').write_text('\n'.join(out)+'\n')
if __name__=='__main__':main()
