"""A85: complete gzip/BZip2/XZ under the unchanged A45 literal byte menu.

Only guarded AST definitions integer/digits/width/pack/menu are loaded from the
named predecessor; no original main or language model is executed.
"""
from __future__ import annotations
import argparse
import ast
import bz2
from collections import Counter
import hashlib
import json
import lzma
from pathlib import Path
import random
import sys
import time
import zlib

ROOT=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK=Path(__file__).resolve().parents[1]
OUT=WORK/'results/tier1_containers_20261010'
PRIOR_SCRIPT=ROOT/'scripts/tier1_radix_bytes.py'
PRIORS=['AGENTS.md','notes/IDEAS.md','data/research-map.json','scripts/tier1_radix_bytes.py',
        'results/tier1_radix_bytes_20261010/INPUTS.json','results/tier1_radix_bytes_20261010/RESULT.json']
CAP=65536; MEMLIMIT=64*1024*1024; SEED=202610100085; NULLS=199
CODECS=['gzip','bzip2','xz']
SOURCES=[dict(title='Python3.12 zlib incremental decoder',url='https://docs.python.org/3.12/library/zlib.html'),
         dict(title='Python3.12 BZ2Decompressor',url='https://docs.python.org/3.12/library/bz2.html'),
         dict(title='Python3.12 LZMADecompressor',url='https://docs.python.org/3.12/library/lzma.html'),
         dict(title='RFC1952 gzip member format',url='https://www.rfc-editor.org/rfc/rfc1952'),
         dict(title='XZ file format1.2.1',url='https://tukaani.org/xz/xz-file-format.txt')]


def receipt(path):
    data=path.read_bytes();return dict(path=str(path),bytes=len(data),sha256=hashlib.sha256(data).hexdigest())


def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=True)+'\n',encoding='utf-8',newline='\n')


def helpers():
    tree=ast.parse(PRIOR_SCRIPT.read_text('utf-8'));needed=['integer','digits','width','pack','menu']
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in needed]
    assert {n.name for n in nodes}==set(needed)
    ns={'RADIX':83}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(PRIOR_SCRIPT)+' [guarded selected definitions]','exec'),ns)
    return ns


def protocol():
    return dict(id='A85',tier=1,byte_cases=48,codecs=CODECS,shared_setting_cases=144,
                packing='Unchanged A45 integer/digits/width/pack/menu guarded AST definitions. Full canonical/body16, forward/reverse, big/little;5-label4-byte phases0..4 or fixed-width whole-frame radix83 integer.',
                unknown_exclusion='Any skipped prefix or incomplete-tail label disqualifies complete literal decoding and stays UNKNOWN; no deletion/padding/resynchronization.',
                magic='Literal byte0 only: gzip1f8b08 with standard flags, BZip2 BZh1..BZh9, XZ fd377a585a00. No injected headers/raw deflate/scans/byte offsets.',
                success='One complete standard member/stream, validated format and all defined checks, EOF, no unused/unconsumed/trailing bytes, output<=65536. Payload is retained only on true positive, bounded and never executed.',
                gzip='zlib.decompressobj(wbits31); CRC32/ISIZE and standard gzip metadata validated by zlib.',
                bzip2='BZ2Decompressor, checksum/EOF validated; no multiple-stream convenience API.',
                xz='LZMADecompressor FORMAT_XZ, memory limit64MiB. Header CRC and reserved flags prechecked; unsupported integrity-check IDs UNKNOWN. CHECK_NONE has structural CRCs but no payload checksum; any positive records check ID. Other supported checks verified by liblzma.',
                caps='Each decoder max_length65537 sentinel: >65536 UNKNOWN. Memory/dictionary/unsupported-check uncertainty UNKNOWN, never success.',
                fixtures='Pre-Eye valid/corrupt checksum/truncated/trailing/concatenated/output-cap/UNKNOWN-label cases for all3, packing inverses/leadingzeros/both endians and every phase. XZ checkNone and memory-limit cases explicit.',
                primary='Maximum number of valid message frames among nine under one shared A45 packing plus codec. Full144-setting maximum in every null.',
                null='199 common label0..82 permutations across all9 messages before unchanged packing; preserves lengths, equality, shared headers and no adjacent repeats.',
                nulls=NULLS,null_seed=SEED,signal='Nonzero valid frame count and full-menu add-one p<=.01; format output alone is a lead, not language/solution.',
                empty_success_menu='Conservative count0; ties count as exceedances, p1. No language score or secondary metrics.',
                limits=['Only complete literal single gzip/BZip2/XZ members under this48-case packing menu.',
                        'Unknown tails/caps/unsupported formats are not codec-family exclusions.',
                        'No arbitrary offset, magic scan, added header, padding, concatenation or external dictionary.',
                        'CRC-32/BZIP2 naming in earlier hash work supplies no proof of container use.',
                        'All9 messages known, no blind or held-out claim.'],
                dependencies=['Python3.12 standard library'],regenerate='python scripts/tier1_containers.py --run')


def validate(data,prefix,tail,codec,memlimit=MEMLIMIT):
    if prefix or tail:return dict(status='UNKNOWN_skipped_or_tail_labels',success=False),None
    if codec=='gzip':
        if len(data)<18 or data[:3]!=b'\x1f\x8b\x08' or data[3]&0xe0:
            return dict(status='invalid_magic_or_header',success=False),None
        decoder=zlib.decompressobj(wbits=31)
    elif codec=='bzip2':
        if len(data)<14 or data[:3]!=b'BZh' or data[3:4] not in [bytes([i]) for i in range(49,58)]:
            return dict(status='invalid_magic_or_header',success=False),None
        decoder=bz2.BZ2Decompressor()
    else:
        assert codec=='xz'
        if len(data)<12 or data[:6]!=b'\xfd7zXZ\x00' or data[6]!=0 or data[7]&0xf0:
            return dict(status='invalid_magic_or_header',success=False),None
        if int.from_bytes(data[8:12],'little')!=zlib.crc32(data[6:8]):
            return dict(status='invalid_header_checksum',success=False),None
        check=data[7]&15
        if not lzma.is_check_supported(check):return dict(status='UNKNOWN_unsupported_integrity_check',success=False,check=check),None
        decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=memlimit)
    try:payload=decoder.decompress(data,max_length=CAP+1)
    except MemoryError:return dict(status='UNKNOWN_memory_or_dictionary_capacity',success=False),None
    except (zlib.error,OSError,lzma.LZMAError) as exc:
        reason=str(exc)
        unknown=codec=='xz' and ('memory' in reason.lower() or 'unsupported' in reason.lower())
        return dict(status='UNKNOWN_memory_dictionary_or_unsupported' if unknown else 'invalid_stream_or_checksum',success=False),None
    size=len(payload)
    if size>CAP:return dict(status='UNKNOWN_output_cap',success=False,output_bytes_at_least=size),None
    if not decoder.eof:
        if codec!='gzip' and not decoder.needs_input:
            return dict(status='UNKNOWN_buffered_output_or_cap',success=False,output_bytes=size),None
        return dict(status='invalid_no_EOF',success=False,output_bytes=size),None
    if decoder.unused_data or (codec=='gzip' and decoder.unconsumed_tail):
        return dict(status='invalid_trailing_or_unconsumed',success=False,output_bytes=size),None
    info=dict(status='valid_format_checks_EOF',success=True,output_bytes=size,
              payload_sha256=hashlib.sha256(payload).hexdigest())
    if codec=='xz':info.update(check=decoder.check,payload_integrity_check_present=decoder.check!=lzma.CHECK_NONE)
    return info,payload


def compressed(payload,codec,check=lzma.CHECK_CRC32):
    if codec=='gzip':
        obj=zlib.compressobj(wbits=31);return obj.compress(payload)+obj.flush()
    if codec=='bzip2':return bz2.compress(payload)
    return lzma.compress(payload,format=lzma.FORMAT_XZ,check=check,preset=0)


def fixture_checks(h):
    packs=0
    for n in [1,2,5,16,83,137]:
        for value in [0,1,83**n-1]:
            labels=h['digits'](value,n)
            for endian in ['big','little']:
                data,pre,tail=h['pack'](labels,'whole_frame_integer',None,endian)
                assert pre==tail==0 and len(data)==h['width'](n) and int.from_bytes(data,endian)==value
                assert h['digits'](int.from_bytes(data,endian),n)==labels;packs+=1
    for endian,expected in [('big',b'\x00\x00\x00\x01'),('little',b'\x01\x00\x00\x00')]:
        assert h['pack']([0,0,0,0,1],'five_labels_four_bytes',0,endian)==(expected,0,0)
    for phase in range(5):
        data,pre,tail=h['pack'](list(range(12)),'five_labels_four_bytes',phase,'big')
        assert pre==phase and pre+tail+len(data)//4*5==12
        assert [h['digits'](int.from_bytes(data[j:j+4],'big'),5) for j in range(0,len(data),4)]==[tuple(range(12))[phase+j:phase+j+5] for j in range(0,12-phase-tail,5)]
    summary=[];payload=b'literal bounded container fixture'
    for codec in CODECS:
        raw=compressed(payload,codec);good,out=validate(raw,0,0,codec);assert good['success'] and out==payload
        broken=bytearray(raw)
        if codec=='gzip':broken[-8]^=1
        elif codec=='bzip2':
            assert raw[4:10]==b'1AY&SY';broken[10]^=1
        else:
            crc=zlib.crc32(payload).to_bytes(4,'little');loc=raw.index(crc,12);broken[loc]^=1
        tests={'valid':good}
        for name,data in [('corrupt_checksum',bytes(broken)),('truncated',raw[:-1]),('trailing',raw+b'X'),('concatenated',raw+raw)]:
            info,out=validate(data,0,0,codec);assert not info['success'] and not info['status'].startswith('UNKNOWN') and out is None;tests[name]=info
        for pre,tail in [(1,0),(0,1),(2,3)]:
            info,out=validate(raw,pre,tail,codec);assert info['status']=='UNKNOWN_skipped_or_tail_labels' and out is None
        cap_raw=compressed(b'X'*(CAP+1),codec);cap_info,out=validate(cap_raw,0,0,codec);assert cap_info['status']=='UNKNOWN_output_cap' and out is None
        exact_info,out=validate(compressed(b'X'*CAP,codec),0,0,codec);assert exact_info['success'] and len(out)==CAP
        empty_info,out=validate(compressed(b'',codec),0,0,codec);assert empty_info['success'] and out==b''
        tests.update(output_cap=cap_info,exact_cap_success=exact_info,empty_payload_success=empty_info,UNKNOWN_prefix_tail_cases=3)
        if codec=='xz':
            none_info,out=validate(compressed(payload,codec,lzma.CHECK_NONE),0,0,codec);assert none_info['success'] and none_info['check']==0 and not none_info['payload_integrity_check_present']
            low_mem,out=validate(raw,0,0,codec,memlimit=1);assert low_mem['status'].startswith('UNKNOWN') and out is None
            tests.update(check_none_structural_CRCs=none_info,memory_limit=low_mem)
        summary.append(dict(codec=codec,checks=tests,result='PASS'))
    assert len(h['menu']())==48
    return dict(result='PASS',whole_frame_inverse_cases=packs,five_group_endian_vectors=2,all_phase_accounting_cases=5,containers=summary,
                no_original_main_or_model_called=True,scope='Implementation fixtures only; not hidden recovery or source decoder evidence.')


def evaluate(bodies,names,permutation,h,save_payloads=False):
    menu_records=[];totals=[];all_counts=Counter();true_payloads=[]
    for setting in h['menu']():
        frames=[]
        for n,original in zip(names,bodies):
            labels=[permutation[v] for v in original]
            if setting['frame']=='header16_body':labels=labels[16:]
            if setting['reverse_labels']:labels=labels[::-1]
            raw,pre,tail=h['pack'](labels,setting['packing'],setting['phase'],setting['byte_order'])
            frames.append((n,raw,pre,tail))
        for codec in CODECS:
            count=0;states=Counter();details=[]
            for n,raw,pre,tail in frames:
                info,payload=validate(raw,pre,tail,codec);states[info['status']]+=1;all_counts[info['status']]+=1;count+=info['success']
                if save_payloads:
                    details.append(dict(message=n,packed_bytes=len(raw),prefix_UNKNOWN_labels=pre,tail_UNKNOWN_labels=tail,**info))
                    if info['success']:
                        target=OUT/'generated'/f'payload_case{setting["id"]}_{codec}_{n}.bin';target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(payload);true_payloads.append(target)
            totals.append(count)
            if save_payloads:menu_records.append(dict(packing=setting,codec=codec,valid_frames=count,status_counts=dict(states),messages=details))
    return max(totals),dict(all_counts),menu_records,true_payloads,totals


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--run',action='store_true');args=ap.parse_args()
    if not args.run:print(json.dumps(protocol(),indent=2));return
    start=time.monotonic();priors={name:receipt(ROOT/name) for name in PRIORS}
    assert 'A85' in (ROOT/'notes/IDEAS.md').read_text('utf-8')
    old=json.loads((ROOT/'results/tier1_radix_bytes_20261010/RESULT.json').read_text('utf-8'))
    assert old['packing']['byte_cases']==48 and 'gzip' in old['zlib']['rule']
    h=helpers();checks=fixture_checks(h)
    inputs=dict(id='A85',date='2026-10-10',protocol=protocol(),prior_receipts=priors,source_references=SOURCES,
                guarded_AST_definitions=['integer','digits','width','pack','menu'],original_main_executed=False,
                duplicate_check='A45 RFC1950 zlib only; gzip/BZip2/XZ single-member validation is a distinct codec predicate under its unchanged packing menu.',
                exact_read_allowlist=[str(ROOT/x) for x in PRIORS]+[str(ROOT/'data/derived/messages.json')],
                Eye_input_read=False,fixtures=checks,phase='All local container and literal packing fixtures PASS before Eye access.',
                dependencies=dict(python=sys.version,zlib_runtime=zlib.ZLIB_RUNTIME_VERSION,bz2='stdlib',lzma='stdlib'),script=receipt(Path(__file__)))
    write(OUT/'INPUTS.json',inputs)
    print('Pre-Eye container/checksum/truncation/trailing/cap/UNKNOWN and literal packing fixtures PASS.',flush=True)
    msg=ROOT/'data/derived/messages.json';packet=json.loads(msg.read_text('utf-8'));names=list(packet['messages']);assert len(names)==9
    bodies=[packet['messages'][n]['values'] for n in names]
    observed,counts,actual,payloads,actual_totals=evaluate(bodies,names,list(range(83)),h,True)
    null=[];null_status=[];null_totals=[];rng=random.Random(SEED);perms=[]
    for trial in range(NULLS):
        perm=list(range(83));rng.shuffle(perm);perms.append(perm)
        score,status,records,_,totals=evaluate(bodies,names,perm,h);null.append(score);null_status.append(status);null_totals.append(totals)
    exceed=sum(x>=observed for x in null);p=(1+exceed)/200
    status='SIGNAL' if observed>0 and p<=.01 else 'NOTHING'
    gen=OUT/'generated';gen.mkdir(parents=True,exist_ok=True)
    write(gen/'ACTUAL.json',actual);write(gen/'NULL.json',dict(seed=SEED,permutations=perms,max_valid_frames=null,status_counts=null_status,menu_valid_counts=null_totals))
    files=[gen/'ACTUAL.json',gen/'NULL.json']+payloads
    manifest={str(path.relative_to(OUT)).replace('\\','/'):receipt(path) for path in files}
    result=dict(id='A85',tier=1,date='2026-10-10',status=status,primary_max_valid_frames=observed,primary_max_null_p=p,exceedances=exceed,
                nulls=199,null_seed=SEED,byte_cases=48,codecs=CODECS,shared_settings=144,messages=9,
                actual_frame_codec_cases=1296,null_frame_codec_cases=199*1296,actual_status_counts=counts,
                successes_by_codec={codec:sum(x['valid_frames'] for x in actual if x['codec']==codec) for codec in CODECS},
                unknown_by_codec={codec:sum(n for x in actual if x['codec']==codec for key,n in x['status_counts'].items() if key.startswith('UNKNOWN')) for codec in CODECS},
                eligible_complete_packed_frames=sum(1 for x in actual if x['codec']=='gzip' for m in x['messages'] if not(m['prefix_UNKNOWN_labels'] or m['tail_UNKNOWN_labels'])),
                true_positive_payloads=[receipt(path) for path in payloads],fixtures=checks,
                null_summary=dict(min=min(null),max=max(null),nonzero_nulls=sum(x>0 for x in null)),
                packing_source_sha256=priors['scripts/tier1_radix_bytes.py']['sha256'],sources=SOURCES,limits=protocol()['limits'],
                generated_manifest=manifest,regenerate=protocol()['regenerate'],seconds=time.monotonic()-start)
    result['numeric_line']=f'A85 {status}:48 byte cases x3 codecs x9 messages; {observed} valid frames maximum; p={p:.3f} ({exceed}/199); gzip/BZip2/XZ successes='+str(list(result['successes_by_codec'].values()))+';0 decoded payloads saved.' if not payloads else f'A85 {status}:valid max{observed};p{p:.3f};payloads{len(payloads)}'
    inputs.update(Eye_input_read=True,messages=receipt(msg),phase='Actual and199 matched-null complete; no language scoring.',generated_manifest=manifest,script=receipt(Path(__file__)),
                  regeneration_command=protocol()['regenerate'],owned_paths=['scripts/tier1_containers.py','results/tier1_containers_20261010/**'])
    write(OUT/'INPUTS.json',inputs);write(OUT/'RESULT.json',result)
    print(json.dumps(dict(numeric_line=result['numeric_line'],seconds=result['seconds']),ensure_ascii=True),flush=True)


if __name__=='__main__':main()
