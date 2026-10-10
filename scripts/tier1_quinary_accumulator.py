"""A69 differential Z5 glyph integration, fixed literal ASCII menu.

Stdlib orchestration; generated local C++ scorer under ignored generated/.
No downloaded/game code, fitted alphabet/offset, or corpus modification.
"""
from collections import Counter
from itertools import permutations
from pathlib import Path
import argparse
import ast
import hashlib
import json
import math
import random
import shutil
import struct
import subprocess
import time
import unicodedata

ROOT_INPUTS=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
SEED=202610100069
ALPHABET=' ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'
UNKNOWN=30
MAPS=tuple((0,)+p for p in permutations((1,2,3,4)))
MODES=tuple({'id':j,'trim':trim,'frame':frame}
            for j,(trim,frame) in enumerate((trim,frame) for trim in (0,16)
                                            for frame in ('canonical','physical_rows')))

NATIVE=r'''#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>
struct Frame {uint32_t message;std::vector<uint8_t> digits;};
template<class T>T read(std::ifstream& in){T x;in.read(reinterpret_cast<char*>(&x),sizeof(x));if(!in)throw std::runtime_error("truncated input");return x;}
int symbol(int v){if(v==32)return 0;if(v>=65&&v<=90)return v-64;if(v>=97&&v<=122)return v-96;return 30;}
int main(int argc,char** argv){try{
 if(argc!=2)throw std::runtime_error("one prepared-input path required");
 std::ifstream in(argv[1],std::ios::binary);char magic[8];in.read(magic,8);
 if(std::string(magic,8)!="A69Q5001")throw std::runtime_error("bad magic");
 uint32_t trials=read<uint32_t>(in),modes=read<uint32_t>(in),messages=read<uint32_t>(in);
 if(trials>10000||modes>4||messages>100||!modes||!messages)throw std::runtime_error("bad dimensions");
 std::array<std::array<double,31*31>,2> models;
 for(auto& model:models)for(auto& value:model)value=read<double>(in);
 std::vector<std::array<int,5>> maps;std::array<int,4> p={1,2,3,4};
 do{maps.push_back({0,p[0],p[1],p[2],p[3]});}while(std::next_permutation(p.begin(),p.end()));
 for(uint32_t trial=0;trial<trials;trial++){
  double best=-std::numeric_limits<double>::infinity();long bestcase=-1;uint64_t eligible=0;
  for(uint32_t mode=0;mode<modes;mode++){
   uint32_t n=read<uint32_t>(in);if(n>100000)throw std::runtime_error("too many frames");
   std::vector<Frame> frames(n);
   for(auto& f:frames){f.message=read<uint32_t>(in);uint32_t count=read<uint32_t>(in);
    if(f.message>=messages||count>1000000)throw std::runtime_error("bad frame");
    f.digits.resize(count);in.read(reinterpret_cast<char*>(f.digits.data()),count);
    if(!in)throw std::runtime_error("truncated digits");for(auto d:f.digits)if(d>4)throw std::runtime_error("not quinary");}
   for(int map=0;map<24;map++)for(int reverse=0;reverse<2;reverse++){
    std::vector<std::vector<int>> states;states.reserve(n);
    for(const auto& f:frames){std::vector<int> s;s.reserve(f.digits.size());int current=0;
     for(size_t j=0;j<f.digits.size();j++){auto d=f.digits[reverse?f.digits.size()-1-j:j];current=(current+maps[map][d])%5;s.push_back(current);}states.push_back(std::move(s));}
    for(int initial=0;initial<5;initial++)for(int phase=0;phase<3;phase++){
     std::array<double,2> total={0,0};uint64_t pairs=0;std::vector<int> letters(messages,0);uint32_t distinct=0;
     for(size_t fi=0;fi<frames.size();fi++){
      int previous=0;auto emit=[&](int token){for(int lang=0;lang<2;lang++)total[lang]+=models[lang][previous*31+token];pairs++;previous=token;if(token>=1&&token<=26){letters[frames[fi].message]++;distinct|=uint32_t(1)<<(token-1);}};
      const auto& s=states[fi];size_t prefix=std::min(size_t(phase),s.size());
      if(s.empty())emit(30);else{
       for(size_t j=0;j<prefix;j++)emit(30);
       size_t j=prefix;
       for(;j+2<s.size();j+=3){int a=(s[j]+initial)%5,b=(s[j+1]+initial)%5,c=(s[j+2]+initial)%5;emit(symbol(25*a+5*b+c));}
       for(;j<s.size();j++)emit(30);
      }
      emit(0); // fixed closing virtual-space edge; not a letter.
     }
     bool valid=pairs>0 && (distinct&(distinct-1))!=0;
     for(auto count:letters)valid=valid&&count>=2;
     if(!valid)continue;eligible+=2;
     for(int lang=0;lang<2;lang++){
      double value=total[lang]/pairs;
      long index=(((((long(mode)*24+map)*5+initial)*2+reverse)*3+phase)*2+lang);
      if(value>best+1e-12||(std::abs(value-best)<=1e-12&&(bestcase<0||index<bestcase))){best=value;bestcase=index;}
     }
    }
   }
  }
  std::cout<<"{\"trial\":"<<trial<<",\"best_score\":";
  if(bestcase<0)std::cout<<"null";else std::cout<<std::setprecision(17)<<best;
  std::cout<<",\"case_index\":"<<bestcase<<",\"eligible_language_cases\":"<<eligible<<"}"<<std::endl;
 }
 char extra;if(in.read(&extra,1))throw std::runtime_error("trailing prepared-input bytes");
 return 0;
}catch(const std::exception& e){std::cerr<<e.what()<<std::endl;return 1;}}
'''


def receipt(path):
    raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}


def guarded_model(path):
    tree=ast.parse(path.read_text(encoding='utf8'))
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='model']
    assert len(nodes)==1 and not nodes[0].decorator_list
    assert not any(isinstance(n,(ast.Import,ast.ImportFrom,ast.Global,ast.Nonlocal)) for n in ast.walk(nodes[0]))
    scope={'unicodedata':unicodedata,'Counter':Counter,'math':math}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),scope)
    return scope['model']


def matrices(models):
    out=[]
    for scores,floor in models:
        out.append([scores.get((ALPHABET[a],ALPHABET[b]),floor)
                    if a<30 and b<30 else floor for a in range(31) for b in range(31)])
    return out


def frames(messages,labels,mode):
    out=[];trim=mode['trim']
    for msg,(name,message) in enumerate(messages.items()):
        rows=[[None]*len(row) for row in message['rows']];flat=[];seen=set()
        for j,t in enumerate(message['trigrams']):
            value=labels[t['value']];digits=(value//25,value//5%5,value%5)
            for rc,d in zip(t['coordinates'],digits):
                r,c=rc;assert (r,c) not in seen;seen.add((r,c))
                if labels==list(range(83)):assert d==int(message['rows'][r][c])
                if j>=trim:rows[r][c]=d
            if j>=trim:flat.extend(digits)
        assert len(seen)==sum(map(len,message['rows']))==3*len(message['trigrams'])
        if mode['frame']=='canonical':out.append((msg,flat))
        else:
            for row in rows:
                fragments=[];current=[]
                for d in row:
                    if d is None:
                        if current:fragments.append(current);current=[]
                    else:current.append(d)
                if current:fragments.append(current)
                if fragments:out.extend((msg,f) for f in fragments)
                else:out.append((msg,[])) # source-defined empty row, floor penalized.
        assert sum(len(f) for m,f in out if m==msg)==3*(len(message['trigrams'])-trim)
    return out


def tokens(frame,mapping,initial,reverse,phase,retain=False):
    ordered=frame[::-1] if reverse else frame;current=initial;states=[]
    for d in ordered:current=(current+mapping[d])%5;states.append(current)
    prefix=min(phase,len(states));result=[UNKNOWN]*prefix;values=[]
    pos=prefix
    while pos+2<len(states):
        value=25*states[pos]+5*states[pos+1]+states[pos+2];values.append(value)
        if value==32:index=0
        elif 65<=value<=90:index=value-64
        elif 97<=value<=122:index=value-96
        else:index=UNKNOWN
        result.append(index);pos+=3
    tail=len(states)-pos;result.extend([UNKNOWN]*tail)
    empty=int(not states)
    if empty:result=[UNKNOWN]
    assert 3*len(values)+prefix+tail==len(frame)
    return result,{'raw_glyphs':len(frame),'complete_triples':len(values),'prefix_UNKNOWN_trits':prefix,
                   'tail_UNKNOWN_trits':tail,'empty_frame_UNKNOWN_slots':empty,
                   'invalid_ASCII_group_slots':sum(v==UNKNOWN for v in result)-prefix-tail-empty,
                   **({'postupdate_states':states,'packed_values':values,'tokens':result} if retain else {})}


def decode_index(index):
    lang=index%2;index//=2;phase=index%3;index//=3;reverse=bool(index%2);index//=2
    initial=index%5;index//=5;mapping=index%24;mode=index//24
    return {'mode':MODES[mode],'mapping_index':mapping,'increments':MAPS[mapping],
            'initial':initial,'reverse':reverse,'phase':phase,'language_index':lang}


def score_frames(parts,choice,models,message_count,retain=False):
    totals=[0.0,0.0];pair_count=0;letter_counts=[0]*message_count;distinct=set();floor_pairs=[0,0];unknown_pairs=0
    diagnostics=[]
    for message,frame in parts:
        seq,accounting=tokens(frame,choice['increments'],choice['initial'],choice['reverse'],choice['phase'],retain)
        previous=0;letters=0;space=0
        for token in seq+[0]:
            for lang in range(2):
                value=models[lang][previous*31+token];totals[lang]+=value
                if value==models[lang][UNKNOWN*31+UNKNOWN]:floor_pairs[lang]+=1
            if previous==UNKNOWN or token==UNKNOWN:unknown_pairs+=1
            pair_count+=1;previous=token
        for token in seq:
            if 1<=token<=26:letter_counts[message]+=1;letters+=1;distinct.add(token)
            elif token==0:space+=1
        diagnostics.append({'message_index':message,**accounting,'output_slots':len(seq),
                            'modeled_letters':letters,'spaces':space,'UNKNOWN_slots':seq.count(UNKNOWN)})
    eligible=pair_count>0 and all(n>=2 for n in letter_counts) and len(distinct)>=2
    return {'scores':[v/pair_count if eligible else None for v in totals],
            'pairs':pair_count,'modeled_letters_by_message':letter_counts,
            'distinct_global_letters':''.join(ALPHABET[x] for x in sorted(distinct)),
            'eligible':eligible,'floor_pairs_by_language':floor_pairs,
            'UNKNOWN_touching_pairs':unknown_pairs,
            'frames':diagnostics}


def literal_best(mode_parts,models,message_count):
    best=None;eligible=0
    for mode,parts in enumerate(mode_parts):
        for m,mapping in enumerate(MAPS):
            for initial in range(5):
                for reverse in (False,True):
                    for phase in range(3):
                        choice={'increments':mapping,'initial':initial,'reverse':reverse,'phase':phase}
                        result=score_frames(parts,choice,models,message_count)
                        if not result['eligible']:continue
                        eligible+=2
                        for lang,value in enumerate(result['scores']):
                            index=(((((mode*24+m)*5+initial)*2+int(reverse))*3+phase)*2+lang)
                            if best is None or value>best['best_score']+1e-12 or (abs(value-best['best_score'])<=1e-12 and index<best['case_index']):
                                best={'best_score':value,'case_index':index}
    return {**(best or {'best_score':None,'case_index':-1}), 'eligible_language_cases':eligible}


def write_packet(path,trials,models,message_count):
    with path.open('wb') as f:
        f.write(b'A69Q5001');f.write(struct.pack('<III',len(trials),len(trials[0]),message_count))
        for model in models:f.write(struct.pack('<961d',*model))
        for trial in trials:
            for parts in trial:
                f.write(struct.pack('<I',len(parts)))
                for message,frame in parts:
                    f.write(struct.pack('<II',message,len(frame)));f.write(bytes(frame))


def run_native(binary,packet,progress=False):
    proc=subprocess.Popen([str(binary),str(packet)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    rows=[]
    for line in proc.stdout:
        rows.append(json.loads(line))
        if progress and (len(rows)-1)%25==0:print(f'native evaluated{len(rows)-1} null controls',flush=True)
    error=proc.stderr.read();code=proc.wait()
    if code:raise RuntimeError('Owned native helper failed: '+error)
    return rows


def inverse_ascii(text,mapping,initial):
    inverse={increment:glyph for glyph,increment in enumerate(mapping)};state=initial;commands=[]
    for char in text:
        v=ord(char);assert 0<=v<125
        for target in (v//25,v//5%5,v%5):
            commands.append(inverse[(target-state)%5]);state=target
    return commands


def fixtures():
    checked=0
    for mapping in MAPS:
        for initial in range(5):
            commands=inverse_ascii('HELLO WORLD',mapping,initial)
            result,detail=tokens(commands,mapping,initial,False,0,True)
            assert detail['packed_values']==list(map(ord,'HELLO WORLD'))
            assert ''.join(ALPHABET[x] for x in result)=='HELLO WORLD';checked+=1
    mapping=MAPS[7];a=inverse_ascii('AB',mapping,3);b=inverse_ascii('CD',mapping,3)
    assert tokens(a,mapping,3,False,0,True)[1]['packed_values']==list(map(ord,'AB'))
    assert tokens(b,mapping,3,False,0,True)[1]['packed_values']==list(map(ord,'CD'))
    assert tokens(a+b,mapping,3,False,0,True)[1]['packed_values']!=list(map(ord,'ABCD'))
    accounting=0
    for n in range(13):
        for phase in range(3):
            seq,info=tokens([1]*n,MAPS[0],0,False,phase)
            assert 3*info['complete_triples']+info['prefix_UNKNOWN_trits']+info['tail_UNKNOWN_trits']==n
            if n<=2:assert all(x==UNKNOWN for x in seq)
            accounting+=1
    # Literal scoring/gate boundaries, independent of any Eye/corpus values.
    synthetic_models=[[-2.0]*961,[-3.0]*961]
    singleton=score_frames([(0,[1])],{'increments':MAPS[0],'initial':0,'reverse':False,'phase':0},synthetic_models,1,True)
    empty=score_frames([(0,[])],{'increments':MAPS[0],'initial':0,'reverse':False,'phase':0},synthetic_models,1,True)
    assert singleton['pairs']==empty['pairs']==2 and singleton['floor_pairs_by_language']==empty['floor_pairs_by_language']==[2,2]
    repeated=score_frames([(0,inverse_ascii('AAAA',MAPS[0],0))],{'increments':MAPS[0],'initial':0,'reverse':False,'phase':0},synthetic_models,1)
    assert not repeated['eligible'] and repeated['modeled_letters_by_message']==[4]
    weak=score_frames([(0,inverse_ascii('A ',MAPS[0],0)),(1,inverse_ascii('BC',MAPS[0],0))],{'increments':MAPS[0],'initial':0,'reverse':False,'phase':0},synthetic_models,2)
    assert not weak['eligible'] and weak['modeled_letters_by_message']==[1,2]
    # Coordinate reconstruction ownership/header fragmentation, synthetic only.
    synthetic={'rows':['000000']*10,'trigrams':[]}
    for j in range(20):synthetic['trigrams'].append({'value':(j*7)%83,'coordinates':[[(3*j+k)//6,(3*j+k)%6] for k in range(3)]})
    synthetic_rows=[[0]*6 for _ in range(10)]
    for t in synthetic['trigrams']:
        v=t['value']
        for (r,c),d in zip(t['coordinates'],(v//25,v//5%5,v%5)):synthetic_rows[r][c]=d
    synthetic['rows']=[''.join(map(str,row)) for row in synthetic_rows]
    for mode in MODES:
        parts=frames({'synthetic':synthetic},list(range(83)),mode)
        assert sum(len(f) for _,f in parts)==3*(20-mode['trim'])
        if mode['trim']==16 and mode['frame']=='physical_rows':assert sum(not f for _,f in parts)==8
    return {'known_ASCII_inverse':f'{checked}/{checked} HELLO WORLD roundtrips across all24 increment maps and5 initial states',
            'context_reset':'Two independently encoded frames reset at initial3; carried state changes second frame, checked',
            'prefix_tail_accounting':f'{accounting}/{accounting} lengths0..12 xphases0..2 account every digit; skipped prefix still integrated',
            'empty_singleton_penalty':'Each empty frame retains oneUNKNOWN slot; singleton incomplete group retains its oneUNKNOWN trit; both give2 floor transitions with virtual spaces',
            'eligibility':'AAAA fails global2-distinct-letter gate; one-letter message fails per-message2-letter gate even when another message qualifies',
            'ownership_fragmentation':'Synthetic complete coordinate ownership and48 header cells checked;8 fully removed physical rows remain empty penalized frames',
            'scope':'Independent synthetic implementation fixtures before Eye evaluation, no planted key-recovery gate or heldout Eye prediction'}


def compile_helper(gen):
    source=gen/'scorer.cpp';binary=gen/'scorer.exe';source.write_text(NATIVE,encoding='utf8',newline='\n')
    compiler=shutil.which('clang++')
    if not compiler:raise RuntimeError('Installed clang++ unavailable; no install/source download authorized')
    command=[compiler,'-O3','-std=c++17',str(source),'-o',str(binary)]
    run=subprocess.run(command,capture_output=True,text=True,timeout=120)
    if run.returncode:raise RuntimeError('Owned native helper compile failed: '+run.stderr)
    version=subprocess.run([compiler,'--version'],capture_output=True,text=True,check=True).stdout.splitlines()[0]
    return binary,{'compiler':compiler,'version':version,'command':command,'flags':'-O3, no fast-math','source':receipt(source),'binary':receipt(binary)}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root-inputs',type=Path,default=ROOT_INPUTS)
    ap.add_argument('--nulls',type=int,default=199);ap.add_argument('--seed',type=int,default=SEED)
    args=ap.parse_args();assert args.nulls>=199;start=time.monotonic()
    work=Path(__file__).resolve().parents[1];root=args.root_inputs.resolve()
    paths=[root/'notes/IDEAS.md',root/'data/research-map.json',root/'scripts/tier1_themes.py',
           root/'data/reference_texts/kalevala_english_pg5186.txt',root/'data/reference_texts/kalevala_finnish_pg7000.txt']
    meta=[receipt(path) for path in paths];ledger=paths[0].read_text(encoding='utf8');assert 'A69' in ledger
    checks=fixtures();model=guarded_model(paths[2]);models=matrices([model(p) for p in paths[3:]])
    output=work/'results/tier1_quinary_accumulator_20261010';gen=output/'generated';gen.mkdir(parents=True,exist_ok=True)
    binary,native=compile_helper(gen)
    toy=[(0,inverse_ascii('ABCD EFG',MAPS[3],2)),(1,inverse_ascii('HIJK LMN',MAPS[3],2)),(0,[1]),(1,[])]
    toy2=[(0,[2,1]+inverse_ascii('OPQR',MAPS[12],4)+[0]),(1,inverse_ascii('STUV',MAPS[12],4)+[3,4])]
    trial_fixtures=[[toy,toy2],[toy2,toy]]
    write_packet(gen/'FIXTURE_INPUT.bin',trial_fixtures,models,2)
    compiled=run_native(binary,gen/'FIXTURE_INPUT.bin')
    literal=[literal_best(parts,models,2) for parts in trial_fixtures]
    for a,b in zip(compiled,literal):
        assert a['case_index']==b['case_index'] and a['eligible_language_cases']==b['eligible_language_cases']
        assert a['best_score'] is None and b['best_score'] is None or abs(a['best_score']-b['best_score'])<1e-11
    checks['native_vs_literal_Python']={'synthetic_rows':len(literal),'language_cases_per_row':2*24*5*2*3*2,
                                      'exact_winner_indices_and_eligibility':True,'score_tolerance':1e-11,'rows':compiled}
    print('A69 inverse/reset/accounting/gate/framing fixtures and native-vs-literalPython complete-menu checks passed BEFORE Eyes',flush=True)
    packet=root/'data/derived/messages.json';meta.append(receipt(packet));messages=json.loads(packet.read_text(encoding='utf8'))['messages']
    labels=[list(range(83))];rng=random.Random(args.seed)
    for _ in range(args.nulls):
        p=list(range(83));rng.shuffle(p);labels.append(p)
    trials=[[frames(messages,p,mode) for mode in MODES] for p in labels]
    # Rebuilt physical digits for identity reproduce original row positions;
    # frames share retained raw-glyph counts with every common83 control.
    support=[[sum(len(f) for _,f in parts),len(parts),sum(not f for _,f in parts)] for parts in trials[0]]
    assert all([[sum(len(f) for _,f in parts),len(parts),sum(not f for _,f in parts)] for parts in trial]==support for trial in trials)
    write_packet(gen/'MENU_INPUT.bin',trials,models,len(messages));native_rows=run_native(binary,gen/'MENU_INPUT.bin',True)
    assert len(native_rows)==args.nulls+1
    observed=native_rows[0];actual_score=observed['best_score']
    value=lambda row:float('-inf') if row['best_score'] is None else row['best_score']
    exceed=sum(value(row)>=value(observed)-1e-12 for row in native_rows[1:]);p=(exceed+1)/(args.nulls+1)
    chosen=None;diagnostics=None
    if observed['case_index']>=0:
        chosen=decode_index(observed['case_index']);diagnostics=score_frames(trials[0][chosen['mode']['id']],chosen,models,len(messages),True)
        assert diagnostics['eligible'] and abs(diagnostics['scores'][chosen['language_index']]-actual_score)<1e-11
    (gen/'WINNER.json').write_text(json.dumps({'choice':chosen,'diagnostics':diagnostics},indent=2)+'\n',encoding='utf8')
    (gen/'NULL.json').write_text(json.dumps({'rows':native_rows,'common_labels':labels},separators=(',',':'))+'\n',encoding='utf8')
    manifest={path.name:receipt(path) for path in sorted(gen.iterdir()) if path.is_file()}
    compact_diag=None
    if diagnostics:
        compact_diag={k:v for k,v in diagnostics.items() if k!='frames'}
        compact_diag['totals']={k:sum(f[k] for f in diagnostics['frames']) for k in ('raw_glyphs','complete_triples','prefix_UNKNOWN_trits','tail_UNKNOWN_trits','empty_frame_UNKNOWN_slots','invalid_ASCII_group_slots','output_slots','modeled_letters','spaces','UNKNOWN_slots')}
        compact_diag['selected_language_floor_pair_fraction']=diagnostics['floor_pairs_by_language'][chosen['language_index']]/diagnostics['pairs']
    status='SIGNAL' if actual_score is not None and p<=.01 else 'NOTHING'
    line=f'A69 {status}:2880 fixed byte cases x2 S07models=5760 language cases; best={actual_score};null{exceed}/{args.nulls},p={p:.3f}; no offsets/moduli/codebook fit.'
    result={'idea':'A69','tier':1,'date':'2026-10-10','status':status,
            'hypothesis':'Raw glyphs are increments in Z5; postupdate states, grouped in three quinary digits, encode literal ASCII letters/space.',
            'method_declared_before_Eye':True,
            'duplicate_check':'Named ledger/map have no exact raw mod5 accumulator screen. Static two-character affineF5, cumulative cube orientations, affineF83 feedback, relative Morse, centre-base4 runs and literal radix83 are different models. A69 RUNNING before data evaluation.',
            'menu':{'increment_maps':list(MAPS),'initial_states':list(range(5)),'modes':list(MODES),'reverse_each_frame':[False,True],'group_phases':[0,1,2],
                    'byte_cases':2880,'language_models':2,'language_cases':5760,
                    'integration':'Centre increment0; state=(state+increment[glyph])mod5 for every glyph. Emit POSTupdate state. Common selected initial resets per source-defined frame; phase-prefix states still advance accumulator.',
                    'grouping':'Standard big-endian3quinary digits 25a+5b+c, exact0..124. No offset, other modulus, endian choices or codebook.',
                    'masks':'Full/header16 original canonical ownership; physical original rows split at actual masked gaps, no joined fragments. Fully empty physical row is retained as oneUNKNOWN frame.',
                    'invalid':'Only ASCII A-Z/a-z casefolded to uppercase letters and ASCII space modeled. Every control/punctuation/nonmodeled value is UNKNOWN; each skipped prefix/tail trit contributes its ownUNKNOWN; empty frame contributes oneUNKNOWN.',
                    'score':'Unchanged guarded S07 NFCuppercase letters+space Kalevala joint-bigram tables/floors. Fixed virtual spaces around EVERY frame; all UNKNOWN-touching transitions get floor. Sum/mean over all frame pairs, no joins. Singleton/empty frame floor units retained.',
                    'eligibility':'>=2 modeled LETTERS per original message, summed across its frames, and>=2distinct global modeled letters. Same gate on complete menu in every trial; spaces do not satisfy it.'},
            'frame_support':support,'observed':observed,'winning_choice':chosen,'winning_output_accounting':compact_diag,
            'null':{'trials':args.nulls,'seed':args.seed,'policy':'Common uniform0..82 bijection of original labels across all9messages; newlabel gets its own canonical3quinary digits before physical coordinate reconstruction. Equality/noadjacent-label/shared-header/lengths/ownership retained.',
                    'whole_menu':'Same maximum eligible language score across all5760 cases per trial. Conservative>=ties within1e-12; no independent-setting assumption or alternative null selection.',
                    'exceedances':exceed,'p_add_one_menu':p,'signal_rule':'Potential Tier1 lead only if primaryp<=.01 and observed has eligible output; no printable-only signal.',
                    'null_min':min(value(row) for row in native_rows[1:]),'null_max':max(value(row) for row in native_rows[1:])},
            'implementation_checks':checks,'native_helper':native,'numerical_line':line,
            'limitations':['Finite differential-quinary/ASCII menu only, not all accumulator/stateful encodings or an exclusion/key/plaintext result.',
                           'No authored rule supplies Z5 increments, initial state or ASCII packing; this is a creative Tier1 hypothesis.',
                           'Corpora/bigram heuristic and virtual frame boundaries are declared scoring assumptions. UNKNOWN coverage and minimum-letter gate prevent purely imposed byte validity/empty output from qualifying.',
                           'All9 data already exposed/reused. Independent synthetic fixtures check implementation, not heldout Eye prediction or Tier2 recovery gates.',
                           '199 controls give1/200 resolution; entire5760-case menu corrected, accumulated idea-search selection uncorrected.'],
            'elapsed_seconds':time.monotonic()-start}
    (output/'RESULT.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    inputs={'idea':'A69','inputs':meta,'owned_paths':['scripts/tier1_quinary_accumulator.py','results/tier1_quinary_accumulator_20261010/**'],
            'script':receipt(Path(__file__).resolve()),'generated':manifest,'seed':args.seed,
            'dependencies':{'Python':'stdlib only','scorer':'AST-guarded unchanged roottier1_themes.model only, root module/main never imported','native':native},
            'regeneration_command_powershell':f"python '{Path(__file__).resolve()}' --root-inputs '{root}' --nulls {args.nulls} --seed {args.seed}"}
    (output/'INPUTS.json').write_text(json.dumps(inputs,indent=2)+'\n',encoding='utf8')
    print(line,flush=True);print(f'elapsed_seconds={result["elapsed_seconds"]:.3f}',flush=True)


if __name__=='__main__':main()
