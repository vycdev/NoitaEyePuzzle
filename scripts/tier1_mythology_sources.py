"""A30 authored mythology-name source preflight; no Eye input or scoring.

Read only the named current localization CSV and pinned October WAK index,
and only data/scripts/items/sampo.lua if that exact member exists. A bounded
literal name query is an inventory aid, never a fitted name dictionary/key.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import struct
import time
import unicodedata

ROOT=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
CSV=Path(r'C:\Program Files (x86)\Steam\steamapps\common\Noita\data\translations\common.csv')
CSV_SHA='65bf2afded9ffaccb402eeae58685378448cf605c00ec0217d6da19869e9bc06'
WAK=ROOT/'results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak'
WAK_SHA='4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f'
MEMBER='data/scripts/items/sampo.lua'
REQUESTED=['item_mcguffin_'+str(i) for i in range(15)]+['item_mcguffin_33']
# Fixed inventory lookup anchors: no discovered term is added, no source sorting
# turns these lookup terms into a plaintext/name sequence, and no Eye data is read.
NAME_ANCHORS=['sampo','kantele','ukko','hiisi','ahti','tapio','nyyrikki','mielikki',
              'kullervo','loviatar','louhi','tuoni','tuonela','pohjola','sampsa',
              'pellervoinen','joukahainen','aino','marjatta','ilmarinen',
              'lemminkäinen','lemminkainen','väinämöinen','vainamoinen',
              'tursas','iku-tursas','iku tursas','vipunen','viipunen']
PAT=re.compile(r'(?<![A-Za-zÅÄÖåäö])(?:'+ '|'.join(re.escape(x) for x in NAME_ANCHORS)+r')(?![A-Za-zÅÄÖåäö])',re.I)
QUERY={'exact_requested_keys':REQUESTED,'inventory_name_anchors':NAME_ANCHORS,
       'scope':'Only item_, animal_, enemy_ key namespaces; match complete literal query terms in the key (underscores as word boundaries) or English display value.',
       'ordering':'Preserve CSV declaration/record order. Requested numeric identifiers are recorded separately as source key suffixes, never promoted to a runtime/cipher order.',
       'decision':'A fixed inventory/order is insufficient: require an authored source statement selecting a specified name sequence and connecting it to Eye indexing/83 labels. Otherwise UNCLEAR with zero transforms and nulls.',
       'coverage_limit':'Bounded literal anchor inventory, not an exhaustive classification of every Finnish game name.'}


def sha(b):return hashlib.sha256(b).hexdigest()


def write_json(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def exact_index(b):
    if len(b)<16:raise ValueError('short WAK')
    version,count,first,padding=struct.unpack_from('<4I',b)
    if version!=0 or padding!=0 or not 16<=first<=len(b) or count>1000000:raise ValueError('invalid WAK header')
    cursor=16; wanted=None; names=set()
    for _ in range(count):
        if cursor+12>first:raise ValueError('truncated WAK index')
        off,n,nlen=struct.unpack_from('<3I',b,cursor);cursor+=12
        if cursor+nlen>first or off<first or off+n>len(b):raise ValueError('bad index entry')
        name=b[cursor:cursor+nlen].decode('utf8');cursor+=nlen
        if name in names or not name.startswith('data/') or '..' in name.split('/'):raise ValueError('invalid/duplicate member')
        names.add(name)
        if name==MEMBER:wanted=(off,n)
    if cursor!=first:raise ValueError('index boundary mismatch')
    return count,wanted


def matches(key,english):
    if not re.match(r'(?:item|animal|enemy)_',key):return []
    s=unicodedata.normalize('NFC',key.replace('_',' ')+' '+english)
    return list(dict.fromkeys(m[0] for m in PAT.finditer(s)))


def select_rows(rows):
    header=rows[0]
    if 'en' not in header:raise ValueError('missing English header')
    en=header.index('en'); notes=next((i for i,x in enumerate(header) if x.startswith('NOTES')),None)
    selected=[]
    for record_number,row in enumerate(rows[1:],2):
        key=row[0] if row else ''; english=row[en] if len(row)>en else ''
        terms=matches(key,english); requested=key in REQUESTED
        if not requested and not terms:continue
        if not key or len(row)<=en:raise ValueError('selected row missing key/display field')
        langs={k:bool(row[i]) if i<len(row) else False for i,k in enumerate(header) if i>0 and k and i<=11}
        selected.append({'csv_record_number':record_number,'key':key,'english_column_literal':english,
                         'requested_mcguffin_key':requested,'literal_inventory_matches':terms,
                         'notes':row[notes] if notes is not None and notes<len(row) else '',
                         'localization_present':langs})
    return header,selected


def selftest():
    rows=list(csv.reader(io.StringIO(',en,fi,NOTES\nitem_mcguffin_0,"A, B",,literal\nanimal_thundermage,Ukko,,note\nitem_mcguffin_140,unrelated,,\nanimal_other,ukkom,,\n')))
    _,s=select_rows(rows)
    assert [r['key'] for r in s]==['item_mcguffin_0','animal_thundermage']
    assert s[0]['english_column_literal']=='A, B'
    assert matches('animal_thundermage_big','Suur-Ukko')==['Ukko']
    assert matches('status_ukko','Ukko')==[]
    return {'exact_key_match_not_prefix':True,'quoted_csv_fields':True,'literal_term_boundaries':True,'only_item_enemy_namespaces':True}


def relevant_map(x):
    found=[]
    def walk(o):
        if isinstance(o,dict):
            if 'id' in o and o.get('title') and re.search(r'mytholog|mcguffin|sampo|Finnish lore|authored names',json.dumps(o),re.I):
                found.append({'id':o['id'],'title':o['title']})
            for v in o.values():walk(v)
        elif isinstance(o,list):
            for v in o:walk(v)
    walk(x)
    return found


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--run',action='store_true');args=ap.parse_args()
    if not args.run:print(json.dumps(QUERY,ensure_ascii=True,indent=2));return
    started=time.perf_counter();local=Path(__file__).resolve().parents[1]
    out=local/'results/tier1_mythology_sources_20261010';gen=out/'generated';checks=selftest()
    paths=[ROOT/'notes/IDEAS.md',ROOT/'notes/LORE_CLUES.md',ROOT/'data/research-map.json']
    docs={str(p):p.read_bytes() for p in paths};map_hits=relevant_map(json.loads(docs[str(paths[2])].decode('utf-8-sig')))
    raw=CSV.read_bytes()
    if sha(raw)!=CSV_SHA:raise ValueError('current named CSV differs from inspected/pinned A30 snapshot')
    rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig'))));header,selected=select_rows(rows)
    keys=[r['key'] for r in selected]
    if len(keys)!=len(set(keys)):raise ValueError('duplicate selected localization key')
    # Record every selected key before any candidate decision. This script has no
    # Eye scorer or Eye-packet read; it cannot promote an invented name ordering.
    write_json(gen/'selected_keys.json',{'query':QUERY,'selected_records':selected})
    w=WAK.read_bytes()
    if sha(w)!=WAK_SHA:raise ValueError('wrong October WAK')
    count,loc=exact_index(w);member={'member':MEMBER,'exists':loc is not None}
    member_text=None
    if loc is not None:
        off,n=loc;b=w[off:off+n];member_text=b.decode('utf8')
        member.update({'bytes':n,'sha256':sha(b)})
        write_json(gen/'exact_sampo_member.txt',member_text)
    else:
        member['outcome']='Exact requested member missing. No member/path search expanded; no other WAK member content opened.'
    requested={r['key']:r for r in selected if r['requested_mcguffin_key']}
    missing=[k for k in REQUESTED if k not in requested]
    inventory=[r for r in selected if r['literal_inventory_matches']]
    source_orders={'mcguffin_csv_declaration_order':[r['key'] for r in selected if r['requested_mcguffin_key']],
                   'requested_numeric_suffix_order':[k for k in REQUESTED if k in requested],
                   'mcguffin_english_names_in_csv_order':[r['english_column_literal'] for r in selected if r['requested_mcguffin_key']],
                   'literal_inventory_csv_order':[r['key'] for r in inventory],
                   'provenance':'Current CSV record order and explicit numeric localization-key suffixes only. This does not establish runtime selection order. Prior root lore note reports 14 orb-count-clamped slots in a different October member; that member is outside this preflight allowlist and was not opened.',
                   'eye_indexing_statement':None,'source_selected_myth_name_plaintext_sequence':None}
    write_json(gen/'source_orders.json',source_orders)
    write_json(gen/'exact_member_preflight.json',member)
    generated=[gen/'selected_keys.json',gen/'source_orders.json',gen/'exact_member_preflight.json']
    if member_text is not None:generated.append(gen/'exact_sampo_member.txt')
    manifest=[{'path':p.relative_to(out).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in generated]
    inputs={'screen':'A30','date':'2026-10-10','tier':1,'owned_paths':['scripts/tier1_mythology_sources.py','results/tier1_mythology_sources_20261010/**'],
            'exact_read_allowlist':[str(p) for p in paths]+[str(CSV),str(WAK)+' [index plus exact '+MEMBER+' only if present]'],
            'source_documents':[{'path':p,'bytes':len(b),'sha256':sha(b)} for p,b in docs.items()],
            'current_csv':{'path':str(CSV),'bytes':len(raw),'sha256':sha(raw),'version_scope':'Current installed localization, not October; authoring/install release date not inferred.','header':header,'finnish_column_present':'fi' in header},
            'october_archive':{'path':str(WAK),'bytes':len(w),'sha256':sha(w),'index_entries':count,'only_member_candidate':member},
            'query_predeclared':QUERY,'script_sha256':sha(Path(__file__).read_bytes()),'generated_manifest':manifest,
            'dependency':'Python 3.12 standard library only','regenerate':'python scripts/tier1_mythology_sources.py --run',
            'seed':None,'eye_input_opened':False,'eye_transforms':0,'nulls':0,
            'duplicate_check':{'exact_mythology_map_nodes':map_hits,'prior_scope':'Root lore note already records Sampo internal naming and14 ordered display-key slots, without an83-codebook/Eye rule. Historical Kalevala source-window tests and A17 tablet acrostics are distinct; neither repeated here.'}}
    result={'screen':'A30','date':'2026-10-10','tier':1,'status':'UNCLEAR',
            'reason':'No inspected allowed source statement connects a specified mythology-name sequence to Eye indexing/83 labels; exact October sampo.lua member is missing.',
            'current_csv_data_records_including_blank':len(rows)-1,'requested_mcguffin_keys':len(REQUESTED),'requested_keys_found':len(requested),'missing_requested_keys':missing,
            'literal_inventory_records':len(inventory),'distinct_inventory_english_values':len(set(r['english_column_literal'] for r in inventory)),
            'selected_unique_keys':len(selected),'selected_keys':keys,'finnish_column_present':'fi' in header,
            'missing_english_selected_keys':[r['key'] for r in selected if not r['english_column_literal']],
            'english_mcguffin_names_in_declared_csv_order':source_orders['mcguffin_english_names_in_csv_order'],
            'literal_inventory':[{k:r[k] for k in ('csv_record_number','key','english_column_literal','notes')} for r in inventory],
            'october_exact_member':member,'source_defined_eye_sequences':0,'eye_transforms':0,'null_replicates':0,'signal_claims':0,
            'source_order_findings':['McGuffin keys0..13 are consecutive selected entries in current CSV;14 and33 occur later. Their suffix order agrees with this relative CSV order but does not establish a cipher or runtime selector.',
                                     'item_mcguffin_12 has the English-column literal Sampo;33 is Amulet of Yendor, explicitly noted as a reference to Nethack or Rogue.',
                                     'Three current enemy keys have the same English-column literal Ukko; a fourth has Suur-Ukko. Copy/death-message notes are preserved; duplicates are not an authored mythology progression.',
                                     'Kantele and Kantele hauen leukaluusta are literal current item display values. Finnish spelling in the English column is not a Finnish localization column.'],
            'local_checks':checks,'elapsed_seconds':time.perf_counter()-started,
            'limits':['Bounded named-source preflight only; absence of a rule in these inputs does not exclude mythology plaintext/codebooks or game-wide clues.',
                      'Current CSV names are not promoted to an October translation list. No Finnish column or alternate localized/edition source was retrieved.',
                      'Literal query terms are an inventory aid, not an invented Kalevala subset/order or fitted dictionary; no ranking/concatenation/index transform was selected.',
                      'Exact October requested member absent; other similarly named or referenced members were not opened.',
                      'No Eye input/scoring, generic acrostic retest, key recovery, game/Lua execution, downloads, nulls, freeze, reviewer or map/ledger edit.']}
    write_json(out/'INPUTS.json',inputs);write_json(out/'RESULT.json',result)
    print(json.dumps({k:result[k] for k in ('status','requested_keys_found','literal_inventory_records','distinct_inventory_english_values','selected_unique_keys','finnish_column_present','source_defined_eye_sequences','eye_transforms','null_replicates','elapsed_seconds')},ensure_ascii=True))


if __name__=='__main__':main()