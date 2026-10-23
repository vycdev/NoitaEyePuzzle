"""Supplemental original-source runtime and compact inspection/provenance receipts."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import purho_card_magic as p


def cpp17():
    compiler=shutil.which('clang++');source=p.GEN/'public/MemoBinTester/source/main.cpp'
    exe=p.GEN/'MemoBinTester_cxx17.exe'
    cmd=[compiler,'-O2','-std=c++17',str(source),'-o',str(exe)]
    build=subprocess.run(cmd,capture_output=True,timeout=60)
    (p.GEN/'CPP17_BUILD_STDERR.txt').write_bytes(build.stderr)
    receipt=dict(command=cmd,compiler_version=subprocess.run([compiler,'--version'],capture_output=True).stdout.decode().splitlines()[0],
        returncode=build.returncode,source_sha256=p.sha(source.read_bytes()),
        previous='C++11 compile failure retained in INDEPENDENT_CONTROLS.json; installed modern MSVC headers require a newer language mode. Original source is unchanged.',cases=[])
    if build.returncode:
        receipt['status']='BUILD_UNAVAILABLE';p.save('CPP17_CONTROL.json',receipt);return
    for name in ('mnemonica.txt','mnemonica_orig.txt','mnemonica_test.txt'):
        d=p.GEN/'cpp_cases'/name.replace('.txt','');d.mkdir(parents=True,exist_ok=True)
        raw=(p.GEN/'public/MemoBinTester/workdir'/name).read_bytes()
        (d/'mnemonica.txt').write_bytes(raw)
        run=subprocess.run([str(exe)],cwd=d,capture_output=True,timeout=30);assert run.returncode==0
        (d/'stdout.txt').write_bytes(run.stdout)
        lines=run.stdout.decode().splitlines();demo=list(map(int,lines[:8]));helpers=[]
        for line in lines[8:]:
            values=list(map(int,re.findall(r'\d+',line)));assert values[0]==0
            helpers.append(dict(offsets_zero_based=[x-1 for x in values[1:4]],codes=values[4:]))
        expected=p.load('MEMOBIN.json')['decks'][name]
        assert demo==expected['example_0_7_15']
        assert helpers==json.loads((p.GEN/('helpers_'+name+'.json')).read_bytes())
        receipt['cases'].append(dict(input=name,input_sha256=p.sha(raw),demo=demo,helpers=len(helpers),
            exact_Python_match=True,stdout_sha256=p.sha(run.stdout),stdout_bytes=len(run.stdout)))
    receipt['status']='PASS';p.save('CPP17_CONTROL.json',receipt)


def main():
    if not (p.OUT/'CPP17_CONTROL.json').exists():cpp17()
    else:
        # Resume after attachment-byte validation, preserving completed C++ work.
        cpp=p.load('CPP17_CONTROL.json')
        assert cpp['status']=='PASS'
        assert cpp['source_sha256']==p.sha((p.GEN/'public/MemoBinTester/source/main.cpp').read_bytes())
    records=p.load('COMMUNITY_ATTACHMENT_URLS.json')
    for r in records:
        b=(p.GEN/'community'/Path(r['path']).name).read_bytes()
        blob=hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
        r.update(bytes=len(b),sha256=p.sha(b),exact_blob_match=blob==r['git_blob'])
        assert r['exact_blob_match']
    helpers=json.loads((p.GEN/'helpers_mnemonica.txt.json').read_bytes())
    p.save('COMMUNITY_ATTACHMENTS.json',dict(files=records,
        findings=['July10 MEMOBINTESTER.md explicitly reports prior direct-key attempts using deck order, red/black word and file hashes, without reproducible cipher/framing/budget tables.',
          'The20 helpers and shared stack position39 (AD) reproduce. Its claim that the fixed demo is a helper is false for mnemonica.txt: demo=[2,5,1,6,7,1,2,5].',
          'Three bits distinguish at most8 candidate positions, not an arbitrary52-way cut. Circular indexing alone does not remove that information bound.',
          'July11 repository field notes are explicitly AI-generated/caveated. They report71200 RNG alphabets and4000000 seeds with no result, but give no complete source/configuration receipt here. No broad exclusion adopted.'],
        all20_use_position39=all(38 in h['offsets_zero_based'] for h in helpers),
        attachment_location_correction='Initially only thread paths were inspected and commentary incorrectly said the attachment contents were absent. The separate corpus/files tree supplied both attachments; they were read fully before finalization.'))
    result=p.load('RESULT.json');reading=p.load('generated/READING.json')
    p.save('INSPECTION.json',dict(completed_utc=p.utc(),predeclared_selections=result['selected_items'],
        distinct_full_strings=len(reading),items_read=list(range(1,len(reading)+1)),
        reading_json_sha256=p.sha((p.GEN/'READING.json').read_bytes()),
        reading_text_sha256=p.sha((p.GEN/'READING.txt').read_bytes()),
        verdict='NOTHING: all111 selected full strings read in order; no sustained Finnish or English. Isolated short word-like fragments are unsupported and remain surrounded by UNKNOWN.',
        complete_valid_messages=result['complete_valid_messages'],complete_nine_settings=result['complete_nine_settings'],
        longest_valid_fragment=result['longest_valid_run'],ordinary_full_text_reencryptions=0,
        internal_token_replays=result['internal_token_replays'],
        limits='No claim every invalid fragment in all105840 trials was manually read. Every complete valid text would have been selected; there were none. UNKNOWN positions and halted class states were retained. Numeric replay is not readable text or original-key recovery.'))
    p.save('WEB_SOURCES.json',dict(accessed_date='2026-10-23',sources=[
        dict(url='https://hypercombofinish.com/post.php?id=85',date='2009-03-31 12:41 EDT',kind='primary interview',finding='Purho describes lifelong magic and early performances. No stack, faro or cipher rule in the checked interview.'),
        dict(url='https://hypercombofinish.com/post.php?id=89',date='2009-04-22 12:33 EDT',kind='primary interview',finding='Cactus describes Purho as a magician; no card algorithm supplied.'),
        dict(url='https://www.killscreen.com/profile-petri-purho/',date='2011 profile; exact day not verified',kind='reported profile with direct quotations',finding='Observed card performances and paid magic work support serious card practice; no Mnemonica/faro/83-card rule supplied.'),
        dict(url='https://2015.ropecon.fi/en/program-2015/index.html',date='2015 event program',kind='primary program',finding='Purho describes making12 board games in2014; talk listing gives no magic cipher procedure.'),
        dict(url='https://eggplant.show/website/into-the-depths-noita-part-5',date='2020-05-29',kind='primary publisher description; search-readable, direct open timeout',finding='Names Purho/Harjola, influence of magic and The Magic Way. Existing local ASR remains unverified speech; no new audio analysis.'),
        dict(url='https://www.theseus.fi/bitstream/handle/10024/858125/Koste_Boris.pdf?isAllowed=y&sequence=2',date='2024; interview dated2024-02-27 in indexed text',kind='primary interviewer thesis; indexed excerpts, full PDF403',finding='Attributes Tamariz performance/persona discussion and a spectator-led card-effect example to Purho. No machine-readable stack/action rule obtained; not treated as a fully read PDF.'),
        dict(url='https://kloonigames.com/blog/',kind='direct access failed',finding='No complete live-blog census claim. Public gummiblog source files were separately inspected.'),
        dict(url='https://www.gummikana.org/',kind='direct access failed',finding='No content or negative inference from inaccessible page.')],
        github_index_queries=[dict(owner='gummikana',query='mnemonica',returned_files=1),dict(owner='gummikana',query='faro',returned_files=0),dict(owner='gummikana',query='cipher',returned_files=0),dict(owner='gummikana',query='magic',returned_files=30,cap=30)],
        limitations='Current default-branch indexed search plus29 public trees and27 exact captured source files. Not a full-history/private-code/web/audio census. Search absence is not author-practice absence.'))
    print(json.dumps(dict(cpp=p.load('CPP17_CONTROL.json')['status'],attachments=len(records),read_strings=len(reading))))


if __name__=='__main__':main()
