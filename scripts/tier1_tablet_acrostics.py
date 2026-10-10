"""Tier 1 A17: fixed shipped-tablet acrostic equality patterns.

This matches fixed source prefixes under injective substitution consistency.
It does not infer words or recover a cipher key. --run is required.
"""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import random
import re
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
REPOSITORY=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
HELPER=REPOSITORY/'scripts/tier1_orb_plan.py'
HEADER=16
MIN_RANDOM_POSITIONS=8
MIN_REPEAT_CONSTRAINTS=2
SEED=2026101017
ORB_ORDER=[7,3,0,1,4,10,8,9,6,5,2]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',
                    encoding='utf-8',newline='\n')


def helper():
    sys.dont_write_bytecode=True
    spec=importlib.util.spec_from_file_location('a17_orb_extraction',HELPER)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def protocol(nulls=199):
    return dict(
        id='A17',tier=1,
        hypothesis='Initial strings from the authored October orb quotations form fixed plaintext acrostics whose repeat patterns occur in canonical Eye messages under an injective substitution.',
        expected='A fixed source acrostic prefix has multiple repeated-letter equalities beyond the fixed headers, with stronger maximum consistency than structure-matched random messages.',
        source_member='data/scripts/biomes/orbrooms/orb_plan.txt',
        source_status='Pinned shipped draft plan; not verified final localized tablet text.',
        orb_order=ORB_ORDER,
        extraction='Exactly the11 labeled blocks in file order. Each ends at first separator of3+ hyphens. Exclude blank lines, /,[,* metadata, standalone n), Teksti? draft note and numeric coordinate pairs. Preserve remaining authored line boundaries. Orb7 primary and explicitly marked alternative are separate. Unassigned prelude/appendix omitted. Join lines only for word tokenization, exactly matching A05 quotation extraction.',
        source_variants=['primary','explicit_alternative_orb7'],
        acrostic_types=['text_initial: first ASCII-folded letter of each quotation',
                        'line_initial: first ASCII-folded letter of each preserved quotation line',
                        'word_initial: first letter of each apostrophe-preserving A05 ASCII word token'],
        scopes=['concatenate all11 blocks in declared file order',
                'each individual labeled block; text-initial singleton candidates are too short'],
        source_menu='2variants x3types x12scopes=72 raw strings. Keep source strings of length>=8 and deduplicate identical strings with all provenance aliases retained.',
        matching='At every canonical Eye offset, compare only a source string prefix starting at source offset0. Require both plaintext equality=>ciphertext equality and inequality=>inequality. Stop at first conflicting equality or at either sequence end; no deletion, resynchronization, source-offset search, fitted words or emitted substitution key.',
        searched_lengths='Every consistent source-prefix length through that first conflict/end. Minimum8 positions at canonical index>=16 and at least2 repeated-letter constraints at those randomized positions. No tuned length cap. Full fixed-acrostic matches also reported as a diagnostic.',
        information_score='For qualifying prefix, sum over positions at canonical index>=16: log82 for a repeated source letter; log(82/(83-d)) for a newly seen letter when d distinct source letters have already appeared in this alignment. First aligned letter contributes0. d is counted before adding current letter. Header comparisons constrain consistency but earn no score. This is a fixed rank statistic, not an exact probability for the trie null.',
        primary='Maximum information score over all actual source candidates, all nine canonical messages, all ciphertext offsets, and all consistent prefix lengths. No eligible match gives0. The same entire menu/statistic is evaluated in each null.',
        headers='Canonical labels0..15 per message are fixed in the null. Matches contained in this fixed region are diagnostic only. Primary requires>=8 randomized body positions and>=2 repeated-letter constraints involving randomized positions.',
        shared_starts='Ciphertext offsets0 and16 are included in the full-position menu and separately summarized diagnostically. Shared copies do not multiply the primary maximum.',
        null='Keep each first canonical label as its fixed message marker, and build the prefix trie from labels at index1 onward. Keep every trie edge at depth<=15 fixed, preserving canonical indices0..15. At later nodes assign child edge labels uniformly without replacement from0..82 excluding the assigned parent label. Distinct siblings preserve every original pairwise shared-prefix length; shared trie edges keep copied prefixes identical. Reject only nulls missing any of the83 labels. This changes body equality patterns, unlike common global label relabeling.',
        null_preserved=['Every canonical message length','Exact first16 header labels/equality',
                        'Every pairwise post-marker longest common prefix length and all shared trie paths',
                        'No adjacent canonical repeat','83-symbol global support'],
        null_not_preserved=['Exact body symbol frequencies','Nonprefix within/cross-message repeat placements'],
        null_replicates=nulls,seed=SEED,
        p_rule='(1+null whole-menu maximum >= observed maximum)/(1+nulls), conservative1e-12 tie tolerance.',
        decision='SIGNAL only if observed score>0 and whole-menu empirical p<=.01; NOTHING otherwise. Incomplete acrostic matches are leads only, never recovered plaintext.',
        prior_check='Root IDEAS lists A17 as planned; no completed acrostic-pattern test in current exact map. A05 tested48 fixed direct character/word-initial lookup maps with language scoring, not source equality patterns. Earlier manuscript/Kalevala scans are not rerun.',
        dependency='Python3.12 standard library and exact root tier1_orb_plan.py extraction definitions only; no main execution.',
        command='python scripts/tier1_tablet_acrostics.py --run --nulls '+str(nulls),
        historical_audit='Optional pre_marker_fix files preserve the initial flawed-null run and exact old source. They are historical receipts, not required to regenerate the final screen.',
        limits=['Fixed source-prefix/menu screen, not an exclusion of acrostic or tablet ciphers.',
                'Strict injective substitution assumption excludes homophonic and stateful encoders.',
                'Draft line wraps are authored in this file but unverified as final tablet lineation.',
                'Shared headers and all-nine data are already known; no blind or held-out claim.',
                'Uniform trie null is a structural baseline, not a validated Eye encoder.',
                'Pattern consistency does not recover a key or establish readable plaintext.'])


def extract_lines(source,h):
    text=source.replace('\r','')
    headings=list(re.finditer(r'^Orb(?:room)?\s+0?(\d+)\s*\(([^\n]*)\)\s*:?\s*$',text,re.M))
    assert [int(m[1]) for m in headings]==ORB_ORDER
    variants=dict(primary=[],explicit_alternative_orb7=[])
    for i,match in enumerate(headings):
        chunk=text[match.end():headings[i+1].start() if i+1<len(headings) else len(text)]
        chunk=re.split(r'^\s*-{3,}\s*$',chunk,maxsplit=1,flags=re.M)[0]
        pieces=[chunk,chunk]
        if int(match[1])==7:
            split=re.split(r'^\s*\*\)\s*vaihtoehto[^\n]*',chunk,maxsplit=1,flags=re.M)
            assert len(split)==2
            pieces=split
        for (name,blocks),part in zip(variants.items(),pieces):
            lines=[]
            for line in part.splitlines():
                line=line.strip()
                if not line:
                    continue
                if (re.match(r'^(?:[/\[\*]|\d+\)\s*$|Teksti\?|\d+\s*,\s*\d+)',line)
                    or re.fullmatch(r'-{3,}',line)):
                    continue
                assert h.letters(line)
                lines.append(line)
            assert lines
            blocks.append(dict(orb_id=int(match[1]),lines=lines))
    old=h.extract_blocks(source)
    for name,blocks in variants.items():
        assert [' '.join(b['lines']) for b in blocks]==[b['text'] for b in old[name]]
    return variants


def candidates(blocks,h):
    raw=[]
    for variant,quotes in blocks.items():
        units=dict(
            text_initial=[h.letters(' '.join(q['lines']))[:1] for q in quotes],
            line_initial=[''.join(h.letters(line)[0] for line in q['lines']) for q in quotes],
            word_initial=[''.join(word[0] for word in h.words(' '.join(q['lines']))) for q in quotes])
        for kind,strings in units.items():
            raw.append(dict(variant=variant,type=kind,scope='all11_file_order',
                            orb_id=None,acrostic=''.join(strings)))
            raw.extend(dict(variant=variant,type=kind,scope='individual_orb',
                            orb_id=q['orb_id'],acrostic=s) for q,s in zip(quotes,strings))
    assert len(raw)==72
    unique={}
    for candidate in raw:
        s=candidate['acrostic']
        if len(s)<MIN_RANDOM_POSITIONS:
            continue
        if s not in unique:
            unique[s]=dict(id=len(unique),acrostic=s,length=len(s),aliases=[],
                           adjacent_source_repeats=sum(a==b for a,b in zip(s,s[1:])))
        unique[s]['aliases'].append({k:v for k,v in candidate.items() if k!='acrostic'})
    return list(unique.values()),raw


def lcp(a,b):
    for i,(x,y) in enumerate(zip(a,b)):
        if x!=y:
            return i
    return min(len(a),len(b))


def build_trie(messages):
    nodes=[dict(depth=0,label=None,children={})]
    paths=[]
    markers=[body[0] for body in messages]
    for body in messages:
        assert all(a!=b for a,b in zip(body,body[1:]))
        cursor=0
        path=[]
        for value in body[1:]:
            children=nodes[cursor]['children']
            if value not in children:
                children[value]=len(nodes)
                nodes.append(dict(depth=nodes[cursor]['depth']+1,label=value,children={}))
            cursor=children[value]
            path.append(cursor)
        paths.append(path)
    prefixes=[[lcp(a[1:],b[1:]) for b in messages] for a in messages]
    return nodes,paths,prefixes,markers


def random_messages(trie,rng):
    nodes,paths,prefixes,markers=trie
    attempts=0
    while True:
        attempts+=1
        assigned=[None]*len(nodes)
        assigned[0]=-1
        for parent,node in enumerate(nodes):
            children=list(node['children'].values())
            if not children:
                continue
            if node['depth']<HEADER-1:
                for child in children:
                    assigned[child]=nodes[child]['label']
            else:
                choices=[v for v in range(83) if v!=assigned[parent]]
                assert len(children)<=len(choices)
                rng.shuffle(choices)
                for child,value in zip(children,choices):
                    assigned[child]=value
        sampled=[[marker]+[assigned[index] for index in path] for marker,path in zip(markers,paths)]
        if set(value for body in sampled for value in body)==set(range(83)):
            break
        if attempts>1000:
            raise ValueError('global-support rejection unexpectedly capped')
    assert all(all(a!=b for a,b in zip(body,body[1:])) for body in sampled)
    assert all(body[:HEADER]==[marker]+[nodes[index]['label'] for index in path[:HEADER-1]]
               for body,marker,path in zip(sampled,markers,paths))
    assert [[lcp(a[1:],b[1:]) for b in sampled] for a in sampled]==prefixes
    return sampled,attempts


def pattern_prefix(plain,cipher,start):
    plaintext_to_cipher={}
    cipher_to_plaintext={}
    score=0.
    body_positions=repeat_constraints=0
    best=None
    matched=0
    for index,char in enumerate(plain):
        position=start+index
        if position>=len(cipher):
            break
        value=cipher[position]
        repeated=char in plaintext_to_cipher
        distinct_before=len(plaintext_to_cipher)
        if repeated:
            if plaintext_to_cipher[char]!=value:
                break
        else:
            if value in cipher_to_plaintext:
                break
            plaintext_to_cipher[char]=value
            cipher_to_plaintext[value]=char
        matched=index+1
        if position>=HEADER:
            body_positions+=1
            if repeated:
                score+=math.log(82)
                repeat_constraints+=1
            elif index>0:
                score+=math.log(82/(83-distinct_before))
        if body_positions>=MIN_RANDOM_POSITIONS and repeat_constraints>=MIN_REPEAT_CONSTRAINTS:
            best=dict(score=score,matched_length=matched,body_positions=body_positions,
                      repeated_body_constraints=repeat_constraints,
                      distinct_source_letters=len(plaintext_to_cipher))
    return best,matched==len(plain),matched


def evaluate(messages,names,source_candidates,keep=False):
    maximum=0.
    winner=None
    rows=[]
    full_matches=header_only_full_matches=0
    attempts=0
    anchored={'canonical_start0':0.,'body_start16':0.}
    for candidate in source_candidates:
        local_best=0.
        local_winner=None
        full_count=header_count=0
        for name,body in zip(names,messages):
            for offset in range(max(0,len(body)-MIN_RANDOM_POSITIONS+1)):
                attempts+=1
                match,full,length=pattern_prefix(candidate['acrostic'],body,offset)
                if full:
                    full_count+=1
                    full_matches+=1
                    if offset+length<=HEADER:
                        header_count+=1
                        header_only_full_matches+=1
                if match is None:
                    continue
                item=match | dict(candidate_id=candidate['id'],aliases=candidate['aliases'],
                                  source_length=candidate['length'],message=name,
                                  canonical_offset=offset,full_source_match=full,
                                  source_acrostic_prefix=candidate['acrostic'][:match['matched_length']])
                if offset==0:
                    anchored['canonical_start0']=max(anchored['canonical_start0'],match['score'])
                if offset==HEADER:
                    anchored['body_start16']=max(anchored['body_start16'],match['score'])
                if match['score']>local_best:
                    local_best=match['score']
                    local_winner=item
                if match['score']>maximum:
                    maximum=match['score']
                    winner=item
        if keep:
            rows.append(dict(candidate_id=candidate['id'],length=candidate['length'],
                             adjacent_source_repeats=candidate['adjacent_source_repeats'],
                             maximum=local_best,winner=local_winner,
                             full_pattern_matches=full_count,header_only_full_matches=header_count))
    return maximum,winner,dict(alignment_starts=attempts,full_pattern_matches=full_matches,
                               header_only_full_matches=header_only_full_matches,
                               anchored_maxima=anchored),rows


def self_test():
    assert pattern_prefix('abca',[0,1,2,0],0)[2]==4
    assert pattern_prefix('abca',[0,1,2,3],0)[2]==3
    assert pattern_prefix('abcd',[0,1,2,0],0)[2]==3
    assert pattern_prefix('abba',[0,1,2,0],0)[2]==2
    # Synthetic header/body alignment:2 repeat constraints after body entry.
    cipher=list(range(16))+[1,2,3,4,1,5,2,6]
    match,full,length=pattern_prefix('abcdefab',[1,2,3,4,5,6,1,2],0)
    assert match is None and full and length==8
    match,full,length=pattern_prefix('abcd aebf'.replace(' ',''),cipher,16)
    assert match and full and match['body_positions']==8 and match['repeated_body_constraints']==2
    assert abs(match['score']-(2*math.log(82)+sum(math.log(82/(83-d)) for d in [1,2,3,4,5])))<1e-12
    a=list(range(83))*12
    b=[82]+a[1:20]+[81,1,3,5,7,9,11,13]
    c=[81]+a[1:10]+[82,1,3,5,7,9,11,13]
    messages=[a,b,c]
    trie=build_trie(messages)
    assert trie[2][0][1]==19 and trie[2][0][2]==9
    sampled,_=random_messages(trie,random.Random(17))
    assert sampled!=messages and [len(x) for x in sampled]==[len(x) for x in messages]
    assert [body[0] for body in sampled]==[0,82,81]
    assert lcp(sampled[0][1:],sampled[1][1:])==19
    # Label relabelings preserve every equality pattern; trie randomization does not.
    p=list(reversed(range(83)))
    small=a[:83]
    assert [[x==y for y in small] for x in small]==[[p[x]==p[y] for y in small] for x in small]
    return dict(injective_pattern_fixtures=True,header_only_score_suppressed=True,
                minimum_body_repeat_constraints=True,
                trie_lengths_headers_lcp_no_adj_support_preserved=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',action='store_true')
    parser.add_argument('--self-test',action='store_true')
    parser.add_argument('--nulls',type=int,default=199)
    parser.add_argument('--out',type=Path,default=Path('results/tier1_tablet_acrostics_20261010'))
    args=parser.parse_args()
    if args.self_test:
        print(json.dumps(self_test(),ensure_ascii=True))
        return
    if not args.run:
        print(json.dumps(protocol(args.nulls),indent=2,ensure_ascii=True))
        return
    if args.nulls<199:
        raise ValueError('at least199 structure-matched nulls')
    started=time.monotonic()
    tests=self_test()
    h=helper()
    archive=h.WAK.read_bytes()
    assert sha(archive)==h.WAK_SHA
    source,entries=h.exact_member(archive,h.ASSET)
    assert sha(source)==h.ASSET_SHA
    blocks=extract_lines(source.decode('utf-8-sig'),h)
    fixed,raw_candidates=candidates(blocks,h)
    message_path=ROOT/'data/derived/messages.json'
    raw=message_path.read_bytes()
    packet=json.loads(raw)
    names=list(packet['messages'])
    messages=[m['values'] for m in packet['messages'].values()]
    assert set(v for body in messages for v in body)==set(range(83))
    trie=build_trie(messages)
    observed,winner,diagnostics,scores=evaluate(messages,names,fixed,True)
    null_scores=[]
    null_diagnostics=[]
    attempts=0
    rng=random.Random(SEED)
    for trial in range(args.nulls):
        randomized,count=random_messages(trie,rng)
        attempts+=count
        value,_,diag,_=evaluate(randomized,names,fixed)
        null_scores.append(value)
        null_diagnostics.append(diag)
        if (trial+1)%25==0:
            print('A17 nulls %d/%d'%(trial+1,args.nulls),flush=True)
    exceed=sum(value>=observed-1e-12 for value in null_scores)
    p=(1+exceed)/(1+args.nulls)
    status='SIGNAL' if observed>0 and p<=.01 else 'NOTHING'
    result=dict(id='A17',date='2026-10-10',tier=1,status=status,
                maximum_pattern_information=observed,whole_menu_max_null_p=p,
                exceedances=exceed,winner=winner,diagnostics=diagnostics,
                null_replicates=args.nulls,null_mean=sum(null_scores)/args.nulls,
                null_minimum=min(null_scores),null_maximum=max(null_scores),
                distinct_null_maxima=len(set(null_scores)),
                support_sampling_attempts=attempts,raw_source_strings=len(raw_candidates),
                retained_distinct_source_candidates=len(fixed),
                source_variants=2,acrostic_types=3,orb_order=ORB_ORDER,
                canonical_labels=sum(map(len,messages)),
                conditioned_header_labels_per_message=HEADER,
                trie_nodes=len(trie[0]),pairwise_post_marker_lcp=trie[2],
                quote_line_counts={name:[len(q['lines']) for q in qs] for name,qs in blocks.items()},
                elapsed_seconds=time.monotonic()-started,self_tests=tests,
                limits=protocol(args.nulls)['limits'])
    out=ROOT/args.out
    generated=out/'generated'
    write_json(generated/'acrostics.json',dict(raw_candidates=raw_candidates,distinct_candidates=fixed,
                quote_provenance={name:[dict(orb_id=q['orb_id'],preserved_lines=len(q['lines']),
                    joined_quote_sha256=sha(' '.join(q['lines']).encode()),
                    preserved_lines_sha256=sha('\n'.join(q['lines']).encode())) for q in qs]
                                  for name,qs in blocks.items()}))
    write_json(generated/'candidate_scores.json',scores)
    write_json(generated/'null_maxima.json',dict(primary=null_scores,diagnostics=null_diagnostics))
    manifest=[]
    for path in [generated/'acrostics.json',generated/'candidate_scores.json',generated/'null_maxima.json',
                 generated/'pre_marker_fix_receipt.json',generated/'pre_marker_fix_script.py']:
        if not path.exists():
            continue  # Optional historical audit files; final screen regenerates without them.
        data=path.read_bytes()
        manifest.append(dict(path=path.relative_to(out).as_posix(),bytes=len(data),sha256=sha(data)))
    prior=[REPOSITORY/'notes/IDEAS.md',REPOSITORY/'data/research-map.json',HELPER,
           REPOSITORY/'results/tier1_orb_plan_20261010/INPUTS.json',
           REPOSITORY/'results/tier1_orb_plan_20261010/RESULT.json']
    inputs=dict(archive=dict(path=str(h.WAK),bytes=len(archive),sha256=h.WAK_SHA),
                asset=dict(member=h.ASSET,bytes=len(source),sha256=h.ASSET_SHA,index_entries=entries),
                messages=dict(path='data/derived/messages.json',bytes=len(raw),sha256=sha(raw),
                              names=names,all_nine_previously_exposed=True),
                prior_sources=[dict(path=str(path),bytes=len(path.read_bytes()),sha256=sha(path.read_bytes()))
                               for path in prior],
                null_correction='After the initial run, corrected null trie to start after fixed per-message marker. Initial source/script/result/control receipts retained in manifested generated files; same candidate and statistic menu. Actual score remains0.',
                script_sha256=sha(Path(__file__).read_bytes()),
                protocol=protocol(args.nulls),generated_manifest=manifest)
    write_json(out/'INPUTS.json',inputs)
    write_json(out/'RESULT.json',result)
    print(json.dumps(result,indent=2,ensure_ascii=True))


if __name__=='__main__':
    main()
