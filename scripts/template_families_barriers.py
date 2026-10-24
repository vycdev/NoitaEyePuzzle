"""Bounded source-template reconstruction and independent structural barriers.
Only named exposed message values and retained source inventory are read.
No game code executes; all new bulk source/renderings stay ignored.
"""
from __future__ import annotations
import argparse,csv,hashlib,io,itertools,json,math,random,re,sys,time,unicodedata
from collections import Counter,defaultdict
from datetime import datetime,timezone
from pathlib import Path
from historical_wak_source import read_index
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/template_families_barriers_20261024'
GEN=OUT/'generated'
DEADLINE=datetime.fromisoformat('2026-10-24T11:09:21+00:00').timestamp()
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
def guard():
    if time.time()>=DEADLINE: raise TimeoutError('Owner hard UTC deadline')
def sha(b):return hashlib.sha256(b).hexdigest()
def save(n,x):
    (OUT/n).write_text(json.dumps(x,indent=2,ensure_ascii=True)+'\n',encoding='utf8')
def messages():
    raw=(ROOT/'data/derived/messages.json').read_bytes()
    assert sha(raw)=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    d=json.loads(raw)['messages']
    return {n:d[n]['values'][1:] for n in NAMES}
def arc(v,m):
    s=sorted(set(v))
    return m+1-max([s[0]+m-s[-1]]+[b-a for a,b in zip(s,s[1:])])
def depth(c,m,a):
    inv=pow(a[0],-1,m); ys={n:[] for n in c}; best=0;at=None
    for t in range(max(map(len,c.values()))):
        col=[]
        for n,x in c.items():
            if t>=len(x):continue
            y=(x[t]-sum(a[j]*ys[n][t-j] for j in range(1,min(t+1,len(a)))))*inv%m
            ys[n].append(y);col.append(y)
        k=arc(col,m)
        if k>best:best=k;at=t
    return best,at

def inverse(c,kind):
    out=[];prev=0
    for x in c:
        assert x!=prev
        q=(x-prev-1)%83 if kind=='gap' else x-(x>prev)
        assert 0<=q<82
        out.append(q);prev=x
    return out

def encode(q,kind):
    out=[];prev=0
    for v in q:
        x=(prev+1+v)%83 if kind=='gap' else v+(v>=prev)
        assert x!=prev
        out.append(x);prev=x
    return out

def barriers():
    guard();start=time.time();rng=random.Random(202610240819)
    arc_count=0
    for m in range(2,10):
        for bits in range(1,1<<m):
            v=[j for j in range(m) if bits>>j&1]
            brute=min(1+max((x-k)%m for x in v) for k in range(m))
            assert arc(v,m)==brute;arc_count+=1
    carrier_count=0
    for kind in ['gap','skip']:
        for prev in range(83):
            for q in range(82):
                x=(prev+1+q)%83 if kind=='gap' else q+(q>=prev)
                got=(x-prev-1)%83 if kind=='gap' else list(j for j in range(83) if j!=prev).index(x)
                assert x!=prev and got==q;carrier_count+=1
        for _ in range(100):
            q=[rng.randrange(82) for _ in range(150)]
            assert inverse(encode(q,kind),kind)==q
    conv_count=0
    for m in [8,9,82]:
        units=[j for j in range(m) if math.gcd(j,m)==1]
        for w in [1,2,4]:
            for _ in range(20):
                a=[rng.choice(units)]+[rng.randrange(m) for j in range(w-1)]
                p={str(i):[rng.randrange(min(5,m)) for t in range(40+i)] for i in range(4)}
                key=[rng.randrange(m) for t in range(43)]
                c={n:[(key[t]+sum(a[j]*x[t-j] for j in range(min(t+1,w))))%m for t in range(len(x))] for n,x in p.items()}
                expected=max(arc([x[t] for x in p.values() if t<len(x)],m) for t in range(43))
                assert depth(c,m,a)[0]==expected;conv_count+=1
    # The range lemma is checked on all nonempty binary-input maps over four labels.
    lemma_count=0
    maps=list(itertools.product(range(4),repeat=2))
    for f,g in itertools.product(maps,repeat=2):
        nodouble=all(f[a]!=g[b] for a,b in itertools.product(range(2),repeat=2))
        assert nodouble==set(f).isdisjoint(g);lemma_count+=1
    save('CONTROLS.json',dict(seed=202610240819,arc_exhaustive_subsets=arc_count,carrier_predecessor_rank_cases=carrier_count,carrier_stream_roundtrips=200,synthetic_convolution_cases=conv_count,range_lemma_cases=lemma_count,gate_credit=0))
    c=messages();overlaps=[];pair_witnesses=[]
    for t in range(max(map(len,c.values()))-1):
        left=defaultdict(list);right=defaultdict(list)
        for n,x in c.items():
            if t<len(x):left[x[t]].append(n)
            if t+1<len(x):right[x[t+1]].append(n)
        for v in sorted(left.keys()&right.keys()):
            overlaps.append(dict(t=t,label=v,left=left[v],right=right[v]))
            pair_witnesses.extend(dict(t=t,label=v,left=a,right=b) for a in left[v] for b in right[v])
    results=[]
    for kind in ['gap','skip']:
        guard();q={n:inverse(x,kind) for n,x in c.items()}
        assert all(encode(q[n],kind)==x for n,x in c.items())
        for a in [[1],[1,1,1,1]]:
            k,at=depth(q,82,a);results.append(dict(carrier=kind,weights=a,K=k,witness_position=at,settings=1))
        rows=[]
        for a0 in range(1,82):
            if math.gcd(a0,82)!=1:continue
            guard()
            for a1 in range(82):
                k,at=depth(q,82,[a0,a1]);rows.append(dict(weights=[a0,a1],K=k,witness_position=at))
        best=min(z['K'] for z in rows)
        results.append(dict(carrier=kind,width=2,unit_leading=True,minimum_K=best,settings=len(rows),best_settings=[z for z in rows if z['K']==best]))
        (GEN/f'{kind}_width2.json').write_text(json.dumps(rows),encoding='utf8')
    save('BARRIERS.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.time()-start,frame='first marker removed; common body reset; virtual predecessor zero',lengths={n:len(x) for n,x in c.items()},adjacent_within_message_doubles=sum(a==b for x in c.values() for a,b in zip(x,x[1:])),distinct_position_label_overlaps=len(overlaps),ordered_cross_message_witnesses=len(pair_witnesses),overlaps=overlaps,depth=results,part_c='Scattered width-one shared-stream codes are position-only. Universal no-doubles fails under full legal Cartesian plaintext transitions. Existence on these particular texts is NOT excluded; no probability without a specified random law.',gate_credit=0))
    print(json.dumps(dict(stage='barriers',overlaps=len(overlaps),witnesses=len(pair_witnesses),depth=results,seconds=time.time()-start)))

def sources():
    inv=ROOT/'results/divergence_text_hunt_20261023/generated/SOURCE_FILES.jsonl'
    raw=inv.read_bytes();assert sha(raw)=='88e7d1c3853b8fd4184f5342684ae90094a33dd672628a30df08669b3af77b7d'
    rows=[json.loads(x) for x in raw.splitlines()]
    meta=json.loads((ROOT/'results/divergence_text_hunt_20261023/EXTRACTION.json').read_text())
    streams={};entries={}
    try:
        for v,a in meta['archives'].items():
            p=Path(a['path']);b=p.read_bytes();assert sha(b)==a['sha256'];s=io.BytesIO(b)
            _,idx=read_index(s,len(b),a['entries']);streams[v]=s;entries[v]=idx
        for row in rows:
            guard()
            if row['version']=='reference':continue
            if Path(row['path']).suffix.lower() not in ['.lua','.xml','.csv']:continue
            if row['version'] in streams:
                z=entries[row['version']][row['path']];s=streams[row['version']];s.seek(z['offset']);b=s.read(z['bytes'])
            else:b=Path(row['origin']).read_bytes()
            assert sha(b)==row['sha256'],row['path']
            yield row,b.decode('utf-8-sig')
    finally:
        for s in streams.values():s.close()

def scan():
    guard();start=time.time();counts=Counter();hits=[];placeholders=[];manifest=[]
    pat=re.compile(r'GameTextGet\s*\(|GameTextGetTranslatedOrNot\s*\(|GamePrint\w*\s*\(|GuiText\s*\(|string\.format\s*\(|\$[0-9]|%[-+ #0-9.]*[sdifgeuoxXc]|\.\.')
    for row,text in sources():
        ext=Path(row['path']).suffix.lower();counts[row['version']+ext]+=1
        manifest.append({k:row[k] for k in ['version','path','bytes','sha256','origin']})
        if ext=='.csv':
            rr=list(csv.reader(io.StringIO(text)));header=rr[0] if rr else []
            for lineno,r in enumerate(rr[1:],2):
                for j,s in enumerate(r[1:],1):
                    lang=header[j] if j<len(header) else str(j)
                    if lang not in ['en','fi','ru','fr-fr','it','pt-br','es-es','de','pl','zh-cn','jp','ko']:continue
                    if re.search(r'\$\d|%[-+ #0-9.]*[sdifgeuoxXc]',s):
                        placeholders.append(dict(version=row['version'],path=row['path'],row=lineno,key=r[0],language=lang,text=s))
        else:
            lines=text.splitlines()
            for i,line in enumerate(lines):
                if pat.search(line):
                    hits.append(dict(version=row['version'],path=row['path'],line=i+1,text=line,context='\n'.join(lines[max(0,i-3):min(len(lines),i+4)])))
    for name,x in [('FORMAT_HITS.jsonl',hits),('PLACEHOLDERS.jsonl',placeholders),('SOURCE_MANIFEST.jsonl',manifest)]:
        (GEN/name).write_text(''.join(json.dumps(z,ensure_ascii=True)+'\n' for z in x),encoding='utf8')
    save('SCAN.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.time()-start,source_counts=dict(counts),source_files=len(manifest),lexical_format_or_concat_lines=len(hits),placeholder_translations=len(placeholders),placeholder_keys=len(set((x['version'],x['key']) for x in placeholders)),limits='Lexical scan, includes comments and path concatenations. No inferred finite domain or evaluated game function yet. Official English and installed Finnish mod kept distinct.'))
    print(json.dumps(dict(stage='scan',source_files=len(manifest),hits=len(hits),placeholders=len(placeholders))))


def inspect():
    wanted={
    'data/scripts/essences/essence_pickup.lua':None,
    'data/scripts/essences/essence_list.lua':None,
    'data/scripts/streaming_integration/scripts/delay_timer_update.lua':None,
    'data/scripts/items/orb_pickup.lua':None,
    'data/scripts/magic/fungal_shift.lua':None,
    'data/entities/animals/boss_wizard/debuff.lua':None,
    'data/scripts/gun/procedural/chargegun.lua':None,
    'data/scripts/newgame_plus.lua':(70,100),
    'data/scripts/status_effects/wither_start.lua':None,
    'data/scripts/director_helpers.lua':(260,325),
    'data/scripts/items/heart.lua':None,
    'data/scripts/items/heart_fullhp_temple.lua':None,
    'data/scripts/lib/utilities.lua':(730,870),
    }
    rows=[]
    for row,text in sources():
        if row['path'] in wanted:
            rg=wanted[row['path']];lines=text.splitlines()
            selected=lines if rg is None else lines[rg[0]-1:rg[1]]
            rows.append(dict(version=row['version'],path=row['path'],text='\n'.join(selected)))
    (GEN/'SEMANTIC_VIEWS.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
    print(json.dumps({'views':len(rows)}))



# Lex only data syntax; never import or execute Lua.
TOKEN=re.compile(r'--\[(=*)\[.*?\]\1\]|--[^\n]*|\[(=*)\[(.*?)\]\2\]|"(?:\\.|[^"\\])*"|\x27(?:\\.|[^\x27\\])*\x27|[A-Za-z_]\w*|\d+(?:\.\d+)?|\.\.|\S',re.S)
def tokens(text):
    out=[]
    for m in TOKEN.finditer(text):
        s=m.group()
        if s.startswith('--'):continue
        if s[:1] in ['"',"'"]:
            body=s[1:-1]
            body=re.sub(r'\\([abfnrtv\\"\x27])',lambda q:{'a':'\a','b':'\b','f':'\f','n':'\n','r':'\r','t':'\t','v':'\v'}.get(q[1],q[1]),body)
            out.append(('str',body,m.start()))
        elif s.startswith('[') and m.group(3) is not None:out.append(('str',m.group(3),m.start()))
        else:out.append(('sym',s,m.start()))
    return out

def table_records(text,name):
    ts=tokens(text);start=next((i+3 for i in range(len(ts)-2) if [t[1] for t in ts[i:i+3]]==[name,'=','{']),None)
    if start is None:return []
    depth=1;rows=[];row=None
    for i in range(start,len(ts)):
        typ,val,pos=ts[i]
        if val=='{' and typ=='sym':
            depth+=1
            if depth==2:row={}
        elif val=='}' and typ=='sym':
            if depth==2 and row is not None:rows.append(row)
            depth-=1
            if depth==0:break
        elif depth==2 and row is not None and i+2<len(ts) and ts[i+1][1]=='=' and ts[i+2][0]=='str':row[val]=ts[i+2][1]
    return rows

def table_strings(text,name):
    ts=tokens(text);start=next((i+3 for i in range(len(ts)-2) if [t[1] for t in ts[i:i+3]]==[name,'=','{']),None)
    if start is None:return []
    dep=1;out=[]
    for typ,val,_ in ts[start:]:
        if typ=='sym' and val=='{':dep+=1
        elif typ=='sym' and val=='}':
            dep-=1
            if not dep:break
        elif dep==1 and typ=='str':out.append(val)
    return out

def attrs(text,tag):
    for m in re.finditer(r'<'+tag+r'\b([^<>]*)>',text,re.S):
        d={k:v for k,_,v in re.findall(r'([\w:]+)\s*=\s*(["\x27])(.*?)\2',m[1],re.S)}
        yield d

def norm(s,mode):
    s=unicodedata.normalize('NFC',s.replace('\\n','\n'))
    if mode=='literal':return s
    s=s.upper()
    if mode=='upper_letters':return ''.join(c for c in s if c.isalpha())
    return ' '.join(''.join(c if c.isalpha() else ' ' for c in s).split())

def catalog():
    guard();start=time.time();src={};trans={};rows=[];defs=[];excluded=[];unresolved=[]
    for row,text in sources():
        if row['path'].endswith('.csv'):
            rr=list(csv.reader(io.StringIO(text)));header=rr[0] if rr else []
            if 'en' not in header:continue
            for lang in ['en','fi','ru','fr-fr','it','pt-br','es-es','de','pl','zh-cn','jp','ko']:
                if lang not in header:continue
                ix=header.index(lang);d={r[0]:r[ix] for r in rr[1:] if r and ix<len(r) and r[ix]}
                if d:trans[(row['version'],lang)]=d
        else:src[(row['version'],row['path'])]=text
    # Primary source versions each use their own table; the Finnish mod is a separately labelled current-build supplement.
    bindings=[('october2020','october2020_loose'),('installed_wak','installed_loose'),('installed_wak','installed_mod_fi')]
    for version,tv in bindings:
        guard()
        available=[(lang,d) for (v,lang),d in trans.items() if v==tv]
        for lang,tr in available:
            pool=version+':'+tv+':'+lang
            def resolve(key):return tr.get(key.lstrip('$')) if key.startswith('$') else key
            def add(family,value,field,source):
                if value is None or re.search(r'\$\d',value):return
                rows.append(dict(pool=pool,family=family,text=value,field=field,source=source))
            def subst(key,values):
                template=tr.get(key)
                if template is None:return None
                return re.sub(r'\$(\d+)',lambda m:values[int(m[1])] if int(m[1])<len(values) else m[0],template)
            # One finite declared perk record supplies the actual name/description pair.
            path='data/scripts/perks/perk_list.lua';perks=table_records(src.get((version,path),''),'perk_list')
            for perk in perks:
                if 'ui_name' in perk:
                    value=resolve(perk['ui_name'])
                    if value is not None:add('perk_pickup_title',subst('log_pickedup_perk',[value]),perk.get('id'),path+' -> data/scripts/perks/perk.lua')
                if 'ui_description' in perk:add('perk_pickup_description',resolve(perk['ui_description']),perk.get('id'),path+' -> data/scripts/perks/perk.lua')
            # Essence values are component fields, not guessed vocabulary.
            for (v,p),text in src.items():
                if v!=version or not p.startswith('data/entities/items/pickup/essence_') or not p.endswith('.xml'):continue
                for item in attrs(text,'ItemComponent'):
                    value=resolve(item.get('item_name',''))
                    if value is not None:add('essence_pickup_title',subst('log_pickedup_perk',[value]),p,p+' -> data/scripts/essences/essence_pickup.lua')
                    if 'ui_description' in item:add('essence_pickup_description',resolve(item['ui_description']),p,p+' -> data/scripts/essences/essence_pickup.lua')
            # Dynamic orb suffix is two decimal digits; native authored keys restrict this finite output set.
            orbscript=src.get((version,'data/scripts/items/orb_pickup.lua'),'')
            if 'itempickupdesc_orb_' in orbscript:
                for key in sorted(tr):
                    if re.fullmatch(r'itempickupdesc_orb_\d\d',key):add('orb_description_key_envelope',tr[key],key,'data/scripts/items/orb_pickup.lua; defined CSV keys, runtime reachability not asserted')
                for key in ['itempickupdesc_orb_discovered','itempickup_orb','itempickup_orb_discovered','itempickup_orb_evil']:
                    if key in tr:add('orb_notice_fixed_branch',tr[key],key,'data/scripts/items/orb_pickup.lua')
            # Timer truncates seconds to two decimal digits and remainder to 00..59. Every pair corresponds to one nonnegative lifetime modulo 6000.
            if (version,'data/scripts/streaming_integration/scripts/delay_timer_update.lua') in src:
                for sec in range(100):
                    for frame in range(60):add('delay_timer',subst('format_timer',[str(sec).zfill(2),str(frame).zfill(2)]),[sec,frame],'data/scripts/streaming_integration/scripts/delay_timer_update.lua')
            wiz='data/entities/animals/boss_wizard/debuff.lua'
            if (version,wiz) in src:
                effects=table_strings(src[(version,wiz)],'effects')
                for i in range(1,len(effects)+1):add('wizard_debuff_notice',tr.get('boss_wizard_'+str(i)),i,wiz)
            # Every material UI name is a source-typed superset of the held-material override. This deliberately overincludes unreachable held contents.
            fungal='data/scripts/magic/fungal_shift.lua'
            if (version,fungal) in src:
                names=set()
                for (v,p),text in src.items():
                    if v!=version or not p.startswith('data/materials') or not p.endswith('.xml'):continue
                    for item in itertools.chain(attrs(text,'CellData'),attrs(text,'CellDataChild')):
                        if item.get('ui_name'):names.add(item['ui_name'])
                for key in sorted(names):
                    value=resolve(key)
                    if value is not None:add('fungal_shift_material_ui_envelope',subst('logdesc_reality_mutation',[value.upper()]),key,fungal+' -> material XML ui_name; reachable subset not claimed')
                for key in table_strings(src[(version,fungal)],'log_messages'):add('fungal_shift_title',resolve(key),key,fungal)
            # Native multi-field formatter whose domains/ordering are declared in translation comments only stays unresolved, never supplied with arbitrary strings.
            for key,template in tr.items():
                if re.search(r'\$\d',template):
                    unresolved.append(dict(pool=pool,key=key,template=template,reason='Native/domain semantics not reconstructed unless separately listed; no arbitrary filler or field cross-product used'))
            defs.append(dict(pool=pool,perk_records=len(perks),finite_rows=sum(x['pool']==pool for x in rows)))
    # Runtime numeric values, viewer names, generic mod settings and data serialization have no finite authored text vocabulary.
    unresolved_classes=[
      dict(family='heart and golden-statue notices',fields='floor(max_hp*25), floor(healing*25), reward value',domain='runtime numeric component/stat values; no finite source ceiling reconstructed',sources=['data/scripts/items/heart.lua','data/scripts/items/heart_fullhp.lua','data/scripts/items/heart_fullhp_temple.lua','data/entities/animals/boss_centipede/rewards/gold_reward.lua']),
      dict(family='new game plus banner',fields='localized new_game_for_newgame_plus + space + repeated plus',domain='runtime newgame_n; unbounded here; no filler count guessed',sources=['data/scripts/newgame_plus.lua']),
      dict(family='streaming viewer names',fields='external viewer strings joined by comma/space',domain='external values, not source-supplied vocabulary',sources=['data/scripts/streaming_integration/event_list.lua']),
      dict(family='generic mod-settings and debug UI',fields='caller-supplied ui_name, runtime values',domain='open caller data; no nine-message vocabulary reconstructed',sources=['data/scripts/lib/mod_settings.lua','data/entities/_debug/debug_menu.lua']),
      dict(family='wither and utility serialization',fields='numeric resistance values or caller table entries',domain='internal storage/debug output, not a prose generator; open runtime values',sources=['data/scripts/status_effects/wither_start.lua','data/scripts/lib/utilities.lua']),
    ]
    (GEN/'FAMILY_OUTPUTS.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=True)+'\n' for x in rows),encoding='utf8')
    (GEN/'UNRESOLVED_PLACEHOLDERS.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=True)+'\n' for x in unresolved),encoding='utf8')
    save('CATALOG.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.time()-start,pools=defs,family_counts=dict(Counter(x['family'] for x in rows)),finite_output_rows=len(rows),all_placeholder_cells_in_catalogue_pools=len(unresolved),placeholder_count_correction='This counts all placeholder cells in the 24 pools, including keys reconstructed separately; it is not a count of wholly unresolved native formatters.',unresolved_classes=unresolved_classes,limits='Finite source branches and explicitly labelled typed envelopes only. No concatenation of title and description: GamePrintImportant receives separate fields. Missing translations are omitted, not silently replaced. Lua is parsed as data; runtime control flow and all source reachability are not proved. Wand naming is inspected separately before final scope.'))
    print(json.dumps(dict(stage='catalog',rows=len(rows),families=dict(Counter(x['family'] for x in rows)),pools=len(defs))))


def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def signature(text,w,alphabet=None):
    if alphabet is None:return [text[max(0,t-w+1):t+1] for t in range(len(text))]
    if any(c not in alphabet for c in text):return None
    values=[alphabet.index(c) for c in text]
    return [sum(values[max(0,t-w+1):t+1])%83 for t in range(len(text))]
def mask_equal(a,b):return ''.join('1' if x==y else '0' for x,y in zip(a,b))
def joint_count(domains,compat,limit=100000):
    if any(not x for x in domains):return dict(count=0,complete=True,nodes=0,examples=[])
    nodes=0;examples=[]
    def go(ds,chosen):
        nonlocal nodes
        nodes+=1
        if nodes>limit:raise TimeoutError('joint assignment node cap')
        if nodes%1000==0:guard()
        if len(chosen)==9:
            if len(examples)<3:examples.append([chosen[i] for i in range(9)])
            return 1
        i=min((j for j in range(9) if j not in chosen),key=lambda j:len(ds[j]));total=0
        for x in ds[i]:
            nxt=list(ds);ok=True
            for j in range(9):
                if j in chosen or j==i:continue
                allowed=compat[(i,j)].get(x,set())
                nxt[j]=ds[j]&allowed
                if not nxt[j]:ok=False;break
            if ok:total+=go(nxt,{**chosen,i:x})
        return total
    try:return dict(count=go(domains,{}),complete=True,nodes=nodes,examples=examples)
    except TimeoutError:return dict(count=None,complete=False,nodes=nodes,examples=examples)

def validate():
    guard();rng=random.Random(202610240830);checks=0
    assert table_records('-- perk_list={{id="BAD"}}\nperk_list={{id="A",ui_name="Alpha",f=function() local x={id="NOT"} end},{id="B",ui_name="Beta"}}','perk_list')==[{'id':'A','ui_name':'Alpha'},{'id':'B','ui_name':'Beta'}]
    assert table_strings('-- x={"BAD"}\nx={"A", "B"}','x')==['A','B']
    assert list(attrs('<ItemComponent item_name="$x" ui_description="hello"/>','ItemComponent'))==[{'item_name':'$x','ui_description':'hello'}]
    for w in range(1,7):
        for _ in range(100):
            a=''.join(rng.choice('ABC ') for _ in range(50));b=''.join(rng.choice('ABC ') for _ in range(50))
            changed=[x!=y for x,y in zip(a,b)]
            expected=['0' if any(changed[max(0,t-w+1):t+1]) else '1' for t in range(50)]
            assert mask_equal(signature(a,w),signature(b,w))==''.join(expected);checks+=1
            sig=signature(a,w,'ABC ')
            assert sig==[sum('ABC '.index(c) for c in a[max(0,t-w+1):t+1])%83 for t in range(50)]
    # Positive/negative nine-record assignment controls use independent brute enumeration (2^9).
    joint_cases=[]
    for trial in range(20):
        domains=[set(range(2)) for _ in range(9)];compat={}
        for i,j in itertools.combinations(range(9),2):
            allowed={(a,b) for a in range(2) for b in range(2) if (a==b==0 and trial%2==0) or rng.random()<.65}
            compat[(i,j)]={a:{b for x,b in allowed if x==a} for a in range(2)}
            compat[(j,i)]={b:{a for a,y in allowed if y==b} for b in range(2)}
        brute=sum(all(x[j] in compat[(i,j)].get(x[i],set()) for i,j in itertools.combinations(range(9),2)) for x in itertools.product(range(2),repeat=9))
        got=joint_count(domains,compat);assert got['complete'] and got['count']==brute;joint_cases.append(brute)
    # Planted complete nine outputs have exactly the target tree and pair masks by construction from independent printable strings.
    texts=['AAABABAB','AAACABAB','AAAABBAB','AABBABAB','AABABBAB','AABBBABA','AABBAABA','AABBABBA','AABBABAA']
    compat={}
    for i,j in itertools.combinations(range(9),2):
        target=mask_equal(texts[i],texts[j]);compat[(i,j)]={0:{0} if mask_equal(texts[i],texts[j])==target else set()};compat[(j,i)]={0:{0}}
    assert joint_count([{0} for _ in range(9)],compat)['count']==1
    compat[(0,1)]={0:set()};compat[(1,0)]={0:set()};assert joint_count([{0} for _ in range(9)],compat)['count']==0
    save('TEMPLATE_CONTROLS.json',dict(seed=202610240830,parser_controls=3,window_oracle_cases=checks,joint_bruteforce_cases=20,joint_bruteforce_counts=joint_cases,complete_joint_positive_and_negative=2,gate_credit=0))
    print(json.dumps({'stage':'validate','window_cases':checks,'joint_bruteforce':20}))

def search():
    guard();start=time.time();c=messages();lens=[len(c[n]) for n in NAMES]
    records=[json.loads(x) for x in (GEN/'FAMILY_OUTPUTS.jsonl').read_text().splitlines()]
    pools=defaultdict(list)
    for r in records:pools[r['pool']].append(r)
    # Same-language unions are a deliberately more permissive sensitivity: no undocumented text joins or arbitrary offsets.
    bylang=defaultdict(list)
    for pool,rr in list(pools.items()):bylang[pool.split(':')[-1]].extend(rr)
    for lang,rr in bylang.items():pools['both_versions_union:'+lang]=rr
    compact=[];bulk=[];passes=[]
    for pool,rr in pools.items():
        for mode in ['literal','upper_space','upper_letters']:
            guard();textmap={}
            for r in rr:
                text=norm(r['text'],mode)
                if len(text) in lens:textmap.setdefault(text,[]).append({k:r[k] for k in ['pool','family','field','source']})
            texts=sorted(textmap);domains=[{i for i,t in enumerate(texts) if len(t)==L} for L in lens]
            models=['position']+['window'+str(w) for w in range(2,7)]
            lang=pool.split(':')[-1];alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if lang=='fi' else '')+' '
            if lang in ['en','fi'] and mode!='literal':models+=['sum'+str(w) for w in range(2,7)]
            sigs={m:{i:signature(t,1 if m=='position' else int(m[-1]),alphabet if m.startswith('sum') else None) for i,t in enumerate(texts)} for m in models}
            compat={m:{} for m in ['prefix']+models};stats=[]
            for a,b in itertools.combinations(range(9),2):
                target=mask_equal(c[NAMES[a]],c[NAMES[b]]);prefix=lcp(c[NAMES[a]],c[NAMES[b]])
                for m in compat:compat[m][(a,b)]={};compat[m][(b,a)]={}
                row=dict(pair=[NAMES[a],NAMES[b]],prefix=prefix,compared_length=len(target),cartesian_pairs=len(domains[a])*len(domains[b]),prefix_pairs=0,full_passes={m:0 for m in models},early_passes={m:0 for m in models})
                for i,j in itertools.product(domains[a],domains[b]):
                    if lcp(texts[i],texts[j])!=prefix:continue
                    row['prefix_pairs']+=1
                    compat['prefix'][(a,b)].setdefault(i,set()).add(j);compat['prefix'][(b,a)].setdefault(j,set()).add(i)
                    endpoint=49 if (a,b)==(0,1) else 42 if (a,b)==(6,8) else len(target)
                    for m in models:
                        x,y=sigs[m][i],sigs[m][j]
                        if x is None or y is None:continue
                        predicted=mask_equal(x,y)
                        if predicted[:endpoint]==target[:endpoint]:row['early_passes'][m]+=1
                        if predicted==target:
                            row['full_passes'][m]+=1
                            compat[m][(a,b)].setdefault(i,set()).add(j);compat[m][(b,a)].setdefault(j,set()).add(i)
                stats.append(row)
            assignments={m:joint_count(domains,cc) for m,cc in compat.items()}
            config=dict(pool=pool,mode=mode,whole_outputs=len(texts),role_domain_sizes=dict(zip(NAMES,map(len,domains))),pairs=stats,joint=assignments)
            bulk.append(config)
            compact.append(dict(pool=pool,mode=mode,whole_outputs=len(texts),role_domain_sizes=dict(zip(NAMES,map(len,domains))),prefix_joint=assignments['prefix'],model_joint={m:{k:v for k,v in r.items() if k!='examples'} for m,r in assignments.items() if m!='prefix'},zero_prefix_pairs=[x['pair'] for x in stats if not x['prefix_pairs']],focus_pairs=[x for x in stats if x['pair'] in [['east1','west1'],['east4','east5']]]))
            for m,a in assignments.items():
                if m!='prefix' and a['count']:
                    for example in a['examples']:
                        passes.append(dict(pool=pool,mode=mode,model=m,assignment=[dict(role=n,text=texts[i],origins=textmap[texts[i]]) for n,i in zip(NAMES,example)]))
    (GEN/'SEARCH_DETAILS.json').write_text(json.dumps(bulk,indent=2),encoding='utf8')
    (GEN/'PASS_READING.json').write_text(json.dumps(passes,indent=2),encoding='utf8')
    save('TEMPLATE_SEARCH.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.time()-start,source_output_rows=len(records),configurations=len(compact),runs=compact,coherent_full_mask_assignments=sum((a['count'] or 0) for x in bulk for m,a in x['joint'].items() if m!='prefix'),incomplete_joint_searches=sum(not a['complete'] for x in bulk for a in x['joint'].values()),models='Whole exact lengths, all 36 exact LCP constraints, and all 36 full equality masks; position injective, noncancelling windows2..6, fixed EN27/FI30 rolling sums2..6 modulo83. Zero common plaintext prehistory. No unknown stream or key fitted.',limits='Finite source-defined outputs plus explicitly labelled source-typed supersets. Whole strings only; no arbitrary excerpts, title/description joins, filler, normalization repairs or numeric expansions. General colliding finite memory is not excluded. Native unknown-domain placeholders and runtime numeric fields remain outside completed finite search.'))
    print(json.dumps(dict(stage='search',configurations=len(compact),full_assignments=sum((a['count'] or 0) for x in bulk for m,a in x['joint'].items() if m!='prefix'),prefix_assignments=sum((x['joint']['prefix']['count'] or 0) for x in bulk),incomplete=sum(not a['complete'] for x in bulk for a in x['joint'].values()),seconds=time.time()-start)))


def call_audit():
    guard();calls=[];concats=[];wands=[];counts=Counter()
    watched={'GameTextGet','GameTextGetTranslatedOrNot','GamePrint','GamePrintImportant','GuiText','GuiButton','format','concat','gsub','SetText','GameSetPostFxParameter'}
    for row,text in sources():
        if not row['path'].endswith('.lua'):continue
        ts=tokens(text)
        for i,(typ,val,pos) in enumerate(ts):
            if val=='..' and typ=='sym':
                left=max(0,text.rfind('\n',0,pos));right=text.find('\n',pos)
                concats.append(dict(version=row['version'],path=row['path'],line=text.count('\n',0,pos)+1,text=text[left:right if right>=0 else len(text)].strip()))
            if typ!='sym' or val not in watched or i+1>=len(ts) or ts[i+1][1]!='(':continue
            dep=0;end=None
            for j in range(i+1,len(ts)):
                if ts[j][0]=='sym' and ts[j][1]=='(':dep+=1
                elif ts[j][0]=='sym' and ts[j][1]==')':
                    dep-=1
                    if not dep:end=ts[j][2]+1;break
            if end is not None:
                calls.append(dict(version=row['version'],path=row['path'],line=text.count('\n',0,pos)+1,function=val,expression=text[pos:end]))
                counts[row['version']+':'+val]+=1
        if 'gun_names' in text or re.search(r"Legendary.*\.\.",text):
            wands.append(dict(version=row['version'],path=row['path'],gun_names=table_strings(text,'gun_names'),text=text))
    # Explicit XML callers bound the source-derived gun base names and scripts.
    for row,text in sources():
        if row['path'].endswith('.xml') and re.search(r'data/scripts/gun/procedural/(?:chargegun|shotgun|elite_shotgun|gun_utilities)\.lua',text):
            wands.append(dict(version=row['version'],path=row['path'],text=text))
    (GEN/'CALLS.json').write_text(json.dumps(calls,indent=2),encoding='utf8')
    (GEN/'ACTIVE_CONCATENATIONS.json').write_text(json.dumps(concats,indent=2),encoding='utf8')
    (GEN/'WAND_DOMAIN_VIEWS.json').write_text(json.dumps(wands,indent=2),encoding='utf8')
    save('CALL_AUDIT.json',dict(active_calls_by_version_function=dict(counts),active_concat_operators=len(concats),wand_domain_source_views=len(wands),limits='Lua lexical tokens remove comments and preserve string literals. This inventories syntax, not runtime reachability; all source bodies remain ignored. Includes debug/API wrappers.'))
    print(json.dumps(dict(stage='call_audit',calls=len(calls),concat_operators=len(concats),wand_views=len(wands))))


def domain_bounds():
    guard();base=defaultdict(set);prefix=defaultdict(set);refs=[]
    for row,text in sources():
        v=row['version'];path=row['path']
        if path.endswith('.xml'):
            for a in attrs(text,'AbilityComponent'):
                if a.get('ui_name'):base[v].add(a['ui_name'])
            if re.search(r'data/scripts/gun/procedural/\w+\.lua',text):
                refs.append(dict(version=v,path=path,scripts=sorted(set(re.findall(r'data/scripts/gun/procedural/\w+\.lua',text)))))
        if path.endswith('.lua') and 'gun_names' in text:
            prefix[v].update(table_strings(text,'gun_names'))
    rows=[]
    for v in ['october2020','installed_wak']:
        # The named old scripts explicitly use Legendary as the rare branch.
        prefixes=prefix[v]|{'Legendary'}
        variants=[a+' '+b for a,b in itertools.product(prefixes,base[v])]
        rows.append(dict(version=v,adjectives=len(prefix[v]),rare_prefix='Legendary',source_ability_ui_names=len(base[v]),typed_envelope_combinations=len(variants),maximum_complete_lengths={m:max(map(lambda x:len(norm(x,m)),variants),default=0) for m in ['literal','upper_space','upper_letters']},minimum_required=98,source='gun_utilities/chargegun/shotgun and related naming formulas; all XML AbilityComponent ui_name values are an overinclusive source-typed envelope; reachability and embedded localization not asserted'))
    save('DOMAIN_BOUNDS.json',dict(wand_names=rows,xml_procedural_script_bindings=refs,native_formatter_counts=json.loads((OUT/'CALL_AUDIT.json').read_text())['active_calls_by_version_function'],limits='Wand bound concerns one prefix application on a source-declared base name only. Repeated renaming, external/mod callers and runtime names are outside it. No fabricated base name, arbitrary filler or guessed renderer substitution.'))
    print(json.dumps({'stage':'domain_bounds','wand_names':rows,'xml_bindings':len(refs)}))


def summarize():
    guard();c=messages();pairs=[]
    for a,b in itertools.combinations(NAMES,2):
        bits=mask_equal(c[a],c[b]);runs=[];at=0
        for v,g in itertools.groupby(bits):
            n=len(list(g));runs.append(dict(equal=v=='1',start=at,end_exclusive=at+n));at+=n
        pairs.append(dict(pair=[a,b],common_prefix=lcp(c[a],c[b]),compared_length=len(bits),equality_mask=bits,runs=runs))
    ew=next(x['equality_mask'] for x in pairs if x['pair']==['east1','west1']);ee=next(x['equality_mask'] for x in pairs if x['pair']==['east4','east5'])
    assert ew.startswith('1'*24+'0'*4+'1'*4+'0'*4+'1'*13)
    assert all(ee[t-1:t+2]=='101' for t in [27,40])
    save('GEOMETRY.json',dict(frame='remove one first marker; body index 0=original c1; half-open intervals',lengths={n:len(x) for n,x in c.items()},pairs=pairs,focus_assertions='E1/W1 24 equal,4 different,4 equal,4 different,13 equal; E4/E5 isolated differences27/40, both with equal neighbours: PASS'))
    rows=[json.loads(x) for x in (GEN/'FAMILY_OUTPUTS.jsonl').read_text().splitlines()];groups=defaultdict(list)
    for r in rows:groups[(r['pool'],r['family'])].append(r['text'])
    families=[]
    for (pool,family),texts in sorted(groups.items()):
        families.append(dict(pool=pool,family=family,rows=len(texts),distinct_raw_values=len(set(texts)),normalized_lengths={m:dict(minimum=min(len(norm(x,m)) for x in texts),maximum=max(len(norm(x,m)) for x in texts),eligible_role_lengths=sorted(set(len(norm(x,m)) for x in texts)&set(map(len,c.values())))) for m in ['literal','upper_space','upper_letters']}))
    save('FAMILY_SUMMARY.json',dict(families=families,meaning='Counts include source aliases and language versions, not independent hypotheses; timer contributes 84000 short outputs. No passing family to read.'))
    detail=json.loads((GEN/'SEARCH_DETAILS.json').read_text())
    save('SEARCH_TOTALS.json',dict(configurations=len(detail),configurations_with_all_nine_nonempty_length_domains=sum(all(x['role_domain_sizes'].values()) for x in detail),role_pair_configurations=36*len(detail),length_eligible_cartesian_pairs=sum(y['cartesian_pairs'] for x in detail for y in x['pairs']),exact_prefix_compatible_pairs=sum(y['prefix_pairs'] for x in detail for y in x['pairs']),prefix_joint_assignments=sum(x['joint']['prefix']['count'] or 0 for x in detail),complete_mask_assignments=sum(a['count'] or 0 for x in detail for m,a in x['joint'].items() if m!='prefix'),full_model_joint_queries=sum(len(x['joint'])-1 for x in detail),incomplete_joint_queries=sum(not a['complete'] for x in detail for a in x['joint'].values()),passing_families_read=0,limits='Empty role domains and impossible prefix pairs are sound early rejections; not every full mask is evaluated against a nonempty candidate set. No count treats skipped/capped work as completed plaintext trials.'))
    print((OUT/'SEARCH_TOTALS.json').read_text())

def manifest():
    guard();bulk=[]
    for p in sorted(GEN.iterdir()):
        if p.is_file():b=p.read_bytes();bulk.append(dict(path=p.relative_to(ROOT).as_posix(),bytes=len(b),sha256=sha(b)))
    script=Path(__file__)
    stages=['barriers','scan','inspect','call_audit','domain_bounds','validate','catalog','search','summarize','inspect_pairs','manifest']
    save('MANIFEST.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),python=sys.version,script=dict(path=script.relative_to(ROOT).as_posix(),sha256=sha(script.read_bytes())),imported_script=dict(path='scripts/historical_wak_source.py',sha256=sha((ROOT/'scripts/historical_wak_source.py').read_bytes())),regeneration=['python scripts/template_families_barriers.py '+s for s in stages],timeout_seconds_by_stage={s:180 if s=='barriers' else 120 for s in stages},deadline='2026-10-24T11:09:21Z; baked UTC guard intentionally refuses later research replays without new owner direction and an updated guard',seed_controls=[202610240819,202610240830],generated_files=len(bulk),generated_bytes=sum(x['bytes'] for x in bulk),bulk=bulk,limits='Only this new owned generated directory is inventoried. No private, historical answer, unrelated raw data or broad result traversal. Bulk source/code/text remain ignored.'))
    print(json.dumps(dict(stage='manifest',files=len(bulk),bytes=sum(x['bytes'] for x in bulk))))


def inspect_pairs():
    guard();c=messages();records=[json.loads(x) for x in (GEN/'FAMILY_OUTPUTS.jsonl').read_text().splitlines()];details=json.loads((GEN/'SEARCH_DETAILS.json').read_text());views=[]
    for run in details:
        for pair in run['pairs']:
            if not pair['prefix_pairs']:continue
            pool=run['pool'];mode=run['mode'];lang=pool.split(':')[-1]
            rr=[r for r in records if r['pool']==pool or (pool.startswith('both_versions_union:') and r['pool'].endswith(':'+lang))]
            ta={norm(r['text'],mode) for r in rr if len(norm(r['text'],mode))==len(c[pair['pair'][0]])}
            tb={norm(r['text'],mode) for r in rr if len(norm(r['text'],mode))==len(c[pair['pair'][1]])}
            target=mask_equal(c[pair['pair'][0]],c[pair['pair'][1]])
            for a,b in itertools.product(sorted(ta),sorted(tb)):
                if lcp(a,b)!=pair['prefix']:continue
                failures={}
                for model in pair['full_passes']:
                    alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if lang=='fi' else '')+' '
                    x=signature(a,1 if model=='position' else int(model[-1]),alphabet if model.startswith('sum') else None);y=signature(b,1 if model=='position' else int(model[-1]),alphabet if model.startswith('sum') else None)
                    failures[model]='unsupported alphabet' if x is None or y is None else [i for i,(u,v) in enumerate(zip(mask_equal(x,y),target)) if u!=v]
                views.append(dict(pool=pool,mode=mode,pair=pair['pair'],texts=[a,b],full_mask_failure_positions=failures))
    (GEN/'PREFIX_PAIR_READING.json').write_text(json.dumps(views,indent=2,ensure_ascii=False),encoding='utf8')
    save('INSPECTION.json',dict(prefix_pair_views=len(views),complete_family_passes=0,complete_family_readings=0,meaning='Both prefix-compatible pair views are retained for human inspection. Neither reaches a coherent nine-record assignment. No recovered plaintext or cipher decoder.'))
    print(json.dumps(views,ensure_ascii=True))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['barriers','scan','inspect','catalog','validate','search','call_audit','domain_bounds','summarize','inspect_pairs','manifest']);args=parser.parse_args()
    globals()[args.stage]()
