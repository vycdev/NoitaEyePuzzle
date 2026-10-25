"""Bounded read-only PE/WAK trace. Never loads or executes game code."""
import argparse
import datetime as dt
import hashlib
import json
import re
import struct
import subprocess
import time
from pathlib import Path

from game_assets import pe_sections, wak_index

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/eye_placement_trace_20261025'
GEN = OUT / 'generated'
START = '2026-10-25T10:11:12+00:00'
DEADLINE = dt.datetime.fromisoformat(START).timestamp() + 10800
LLVM = Path('C:/Program Files/LLVM/bin/llvm-objdump.exe')
SOURCES = {
    'october': (ROOT / 'results/historical_first_release_v1/generated/payload-2326595580679356504/noita.exe', 'c3c7d0c132033a8282ef4a6106f6f53e8bbf59cb991298eb309969b126c4e965'),
    'current': (Path('C:/Program Files (x86)/Steam/steamapps/common/Noita/noita.exe'), '808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd'),
}


def sha(b): return hashlib.sha256(b).hexdigest()


def clock(stage):
    now = dt.datetime.now(dt.timezone.utc)
    assert now.timestamp() < DEADLINE, 'Expired research window'
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / 'CLOCK.jsonl').open('a', encoding='utf8') as f:
        f.write(json.dumps({'stage': stage, 'utc': now.isoformat(), 'remaining_seconds': round(DEADLINE-now.timestamp(), 3)})+'\n')


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    assert not path.exists(), str(path)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False)+'\n', encoding='utf8')


class PE:
    def __init__(self, name):
        self.path, expected = SOURCES[name]
        self.b = self.path.read_bytes()
        assert sha(self.b) == expected, (name, 'pin mismatch')
        self.base, self.sections = pe_sections(self.b)

    def off(self, va):
        for s in self.sections:
            start = self.base+s['rva']
            if start <= va < start+s['raw_size']:
                return s['raw_offset']+va-start
        raise ValueError(hex(va))

    def data(self, va, n): return self.b[self.off(va):self.off(va)+n]
    def u32(self, va): return struct.unpack('<I', self.data(va, 4))[0]
    def text(self):
        s = next(x for x in self.sections if x['name']=='.text')
        return self.base+s['rva'], self.b[s['raw_offset']:s['raw_offset']+s['virtual_size']]

    def refs(self, target):
        base, b = self.text()
        rel = []
        for m in re.finditer(b'[\xe8\xe9]', b):
            i = m.start()
            if i+5 <= len(b) and (base+i+5+struct.unpack_from('<i',b,i+1)[0])&0xffffffff == target:
                rel.append({'address':hex(base+i), 'opcode':hex(b[i])})
        absolute = []
        needle = struct.pack('<I', target)
        for s in self.sections:
            buf=self.b[s['raw_offset']:s['raw_offset']+s['raw_size']]
            pos=0
            while (pos:=buf.find(needle,pos)) >= 0:
                absolute.append({'section':s['name'],'address':hex(self.base+s['rva']+pos)})
                pos+=1
        return {'target':hex(target),'relative_byte_candidates':rel,'absolute_byte_candidates':absolute,
                'limits':'All E8/E9 byte candidates and literal address references; instructions checked separately. Computed/indirect callers remain UNKNOWN.'}


def disasm(name, lo, hi, label):
    clock('disassemble '+name+' '+label)
    pe=PE(name)
    assert 0 < hi-lo <= 0x18000
    assert sha(LLVM.read_bytes())=='a3be577fb4ce2267477af45614d011c4b12a1e968aee4c8651ea22a3dc55091a'
    args=[str(LLVM),'--disassemble','--x86-asm-syntax=intel',f'--start-address={hex(lo)}',f'--stop-address={hex(hi)}',str(pe.path)]
    p=subprocess.run(args,capture_output=True,timeout=min(60,max(1,DEADLINE-time.time())),check=True)
    dest=GEN/(name+'_'+label+'.asm'); dest.parent.mkdir(parents=True,exist_ok=True)
    assert not dest.exists(); dest.write_bytes(p.stdout)
    count=nb=0
    for line in p.stdout.decode('utf8').splitlines():
        m=re.match(r'^\s*([0-9a-f]+):\s+((?:[0-9a-f]{2}\s+)+)\t',line)
        if m:
            va=int(m[1],16); b=bytes.fromhex(m[2]); assert pe.data(va,len(b))==b
            count+=1;nb+=len(b)
    result={'binary':name,'start':hex(lo),'stop':hex(hi),'path':dest.relative_to(ROOT).as_posix(),'bytes':dest.stat().st_size,'sha256':sha(p.stdout),'instruction_rows':count,'instruction_bytes_rebound':nb,'command':args}
    save(OUT/(name+'_'+label+'_DISASSEMBLY.json'),result)
    print(json.dumps(result))


def scope():
    clock('scope and baseline')
    files=['AGENTS.md','README.md','REPORT.md','notes/IDEAS.md','notes/MECHANISM_SOURCES.md','notes/TYPOGRAPHY_AND_RENDER_TRACE_20261024.md','notes/RAPID_FIRE_MARATHON_20261025.md','notes/MAGICIAN_PROCEDURES_20261024.md','scripts/magician_procedures_20261024.py','scripts/eye_render_slice.py','data/derived/messages.json','results/historical_eye_callers_v1/REVIEW.json','results/historical_eye_callers_v1/generated/october_caller.asm','results/game_assets.json']
    save(OUT/'SCOPE.json',{'start_utc':START,'deadline_utc':dt.datetime.fromtimestamp(DEADLINE,dt.timezone.utc).isoformat(),'tier':1,'authorization':'Owner/orchestrator prompt: trace native/Lua Eye placement and conditional literal carried-state check; commit/push; no other research.', 'owned_paths':['scripts/eye_placement_trace_20261025.py','notes/EYE_PLACEMENT_TRACE_20261025.md','results/eye_placement_trace_20261025/','notes/IDEAS.md','AGENTS.md','README.md','REPORT.md','data/research-map.json','research-map.html'],'input_allowlist':['The two exactly pinned retail PE files','October and installed data/data.wak: archive index, Lua/XML/text members for biome/world generation and Eye placement','Exact historical reference receipts/scripts named here or cited by these source reports','Public-derived data/derived/messages.json for conditional literal framing check only','Repository notes, scripts, map and tests; no recursive scratch/results/raw/truth scan'],'forbidden':['Private Finnish fixture and historical answer artifacts','Game execution, saves, Steam login, login-dependent download, contact, external posting','Writes outside repository/authorized scratchpad; other process changes; system/tool/power settings and event-log access'],'baseline':{p:{'sha256':sha((ROOT/p).read_bytes()),'bytes':(ROOT/p).stat().st_size} for p in files},'binaries':{n:{'path':str(p),'sha256':s,'bytes':p.stat().st_size} for n,(p,s) in SOURCES.items()},'xref_limits':'Direct/literal address references can be enumerated; computed indirect callers must remain UNKNOWN.'})


def neighborhoods(name, target, label):
    import capstone
    clock('reference neighborhoods '+name+' '+label)
    pe=PE(name); cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    base,code=pe.text();refs=pe.refs(target);lines=[]
    for hit in refs['absolute_byte_candidates']+refs['relative_byte_candidates']:
        if hit.get('section','.text')!='.text':continue
        addr=int(hit['address'],16);i=addr-base
        lo=code.rfind(b'\x55\x8b\xec',max(0,i-384),i)
        if lo<0:lo=max(0,i-64)
        rows=[f'{x.address:x}: {x.mnemonic} {x.op_str}' for x in cs.disasm(code[lo:i+180],base+lo)]
        lines += ['\nREFERENCE '+hex(addr),*rows]
    p=GEN/(name+'_'+label+'_neighborhoods.txt');p.parent.mkdir(parents=True,exist_ok=True);assert not p.exists();p.write_text('\n'.join(lines),encoding='utf8')
    save(OUT/(name+'_'+label+'_NEIGHBORHOODS.json'),{'references':refs,'generated':{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size},'capstone_api':capstone.__version__,'limit':'Neighborhood starts are heuristic, not claimed function boundaries; only aligned/control-flow-reviewed instructions support conclusions.'})
    print(str(p))


def strings(name):
    clock('native field-name anchors '+name)
    pe=PE(name);rows=[]
    pattern=re.compile(r'new.?game|world.?seed|seed.?world|mods?.?(active|enabled|used)|mods_have|active.?mods|disable.*(eye|secret)|biome.?map|orb.?count',re.I)
    for s in pe.sections:
        if s['name'] not in ('.rdata','.data'):continue
        buf=pe.b[s['raw_offset']:s['raw_offset']+s['raw_size']]
        for m in re.finditer(rb'[\x20-\x7e]{5,}\x00',buf):
            text=m[0][:-1].decode('ascii')
            if pattern.search(text):
                a=pe.base+s['rva']+m.start();refs=pe.refs(a)
                rows.append({'address':hex(a),'string':text,'references':refs})
    save(OUT/(name+'_FIELD_ANCHORS.json'),rows)
    for r in rows:print(r['address'],r['string'][:120],len(r['references']['absolute_byte_candidates']))


def fields(name):
    import capstone
    clock('singleton field reads '+name)
    pe=PE(name);cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
    base,code=pe.text();target=0x4371e0 if name=='october' else 0x439bb0
    rows=[]
    for hit in pe.refs(target)['relative_byte_candidates']:
        va=int(hit['address'],16);i=va-base
        ins=list(cs.disasm(code[i:i+96],va))
        if not ins or ins[0].mnemonic!='call':continue
        seq=ins[1:];found=[]
        for x in seq[:12]:
            if 'call' in x.mnemonic or x.mnemonic.startswith('j') or x.mnemonic=='ret':break
            if any(t in x.op_str for t in ['[eax + 0xb8]','[eax + 0xc0]']):found.append(hex(x.address))
        if found:rows.append({'call':hex(va),'field_instructions':found,'context':[f'{x.address:x}: {x.mnemonic} {x.op_str}' for x in ins]})
    save(OUT/(name+'_COUNT_FIELD_READS.json'),rows)
    for r in rows:print('\n'.join(r['context'][:9]))


def displacement_scan(name):
    import capstone, collections
    clock('bounded whole-text count displacement scan '+name)
    pe=PE(name);cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);cs.skipdata=True
    base,code=pe.text();before=collections.deque(maxlen=12);rows=[];pending=0;count=0
    for a,size,op,args in cs.disasm_lite(code,base):
        count+=1
        if count%100000==0: assert time.time()<DEADLINE
        line=f'{a:x}: {op} {args}'
        hit=re.search(r'\[(?:eax|ebx|ecx|edx|esi|edi) \+ 0xb8\]',args)
        if hit:
            rows += ['\nHIT '+hex(a),*before,line];pending=8
        elif pending:rows.append(line);pending-=1
        before.append(line)
    p=GEN/(name+'_count_displacements.txt');assert not p.exists();p.write_text('\n'.join(rows),encoding='utf8')
    save(OUT/(name+'_COUNT_DISPLACEMENTS.json'),{'rows':count,'hits':sum(x.startswith('\nHIT ') for x in rows),'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size,'limits':'Linear disassembly with skipdata; selected matches require separate alignment/control-flow checks. Not a whole-program proof.'})
    print(p)


def lua_xml():
    clock('Lua XML placement and biome dependencies')
    pins=json.loads((ROOT/'results/altar_glyph_identification_20261023/EXTRACTION.json').read_bytes())['archives']
    result=[];inventory=[]
    terms=['background_cave_02','eye_message','eyemessage','weird_eye','BiomeMapSetSize','BiomeMapGetSize','NEW_GAME_PLUS_COUNT','BIOME_MAP','mods_have_been_active_during_this_run']
    for label,pin in pins.items():
        b=Path(pin['path']).read_bytes();assert sha(b)==pin['sha256'];idx=wak_index(b);hits=[];count=0
        for name,(off,n) in sorted(idx.items()):
            if not name.endswith(('.lua','.xml')):continue
            count+=1;raw=b[off:off+n];text=raw.decode('utf-8-sig');matched=[]
            for ln,line in enumerate(text.splitlines(),1):
                ts=[t for t in terms if t.lower() in line.lower()]
                if ts:matched.append({'line':ln,'terms':ts,'text':line.strip()})
            inventory.append({'archive':label,'name':name,'bytes':n,'sha256':sha(raw)})
            if matched:
                hits.append({'name':name,'bytes':n,'sha256':sha(raw),'matches':matched})
                p=GEN/'source'/label/name;p.parent.mkdir(parents=True,exist_ok=True);assert not p.exists();p.write_bytes(raw)
        maps=[]
        for name,(off,n) in sorted(idx.items()):
            if ('biome_map' in name or 'biomemap' in name) and name.endswith('.png'):
                raw=b[off:off+n];assert raw[:8]==b'\x89PNG\r\n\x1a\n';w,h=struct.unpack_from('>II',raw,16);maps.append({'name':name,'width':w,'height':h,'bytes':n,'sha256':sha(raw)})
        result.append({'archive':label,'sha256':pin['sha256'],'files_scanned':count,'terms':terms,'hit_files':hits,'map_dimensions':maps})
    ip=GEN/'LUA_XML_INVENTORY.json';save(ip,inventory)
    save(OUT/'LUA_XML.json',{'archives':result,'inventory':{'path':ip.relative_to(ROOT).as_posix(),'sha256':sha(ip.read_bytes()),'bytes':ip.stat().st_size},'limits':'Literal source scan of archive Lua/XML. Dynamic/computed/native calls and loose mod files outside scope; no broad private source scan.'})
    print(json.dumps([{'archive':r['archive'],'files':r['files_scanned'],'hits':len(r['hit_files']),'maps':r['map_dimensions']} for r in result],indent=2))


def preflight():
    clock('first-hour boundedness decision')
    control=json.loads((OUT/'EMULATION.json').read_bytes())
    assert control['status']=='PASS'
    save(OUT/'PREFLIGHT.json',{'status':'BOUNDED_PASS','completed_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'first_hour_deadline_utc':'2026-10-25T11:11:12+00:00','native_replay_cases':control['case_count'],'native_instruction_steps':control['instruction_steps'],'boundedness':'At most 1000 cell tests per selected ID; five east/four west IDs. Two finite native placement callers per build, plus unresolved computed caller completeness. Isolated RNG, string equality and placement loop fit the bounded replay; packed initializer is a stop boundary.','next_stages':['Reconcile default biome mask and cached community locations','Trace remaining native count/NG+ and caller flags within bounded windows; keep unresolved semantics UNKNOWN','One literal carried-state magician opening-filter check','Documentation/map/artifact budget/commit/push'],'corrections_so_far':['Lua/XML setup initially used unsupported spelling utf8-sig; corrected to utf-8-sig before any member body was written.','Initial 1,000,000 instruction cap was insufficient for the deliberate all-ineligible synthetic case; raised to a declared 3,000,000. No target cipher was involved.','Initial visit-manifest serializer tried to map the synthetic return sentinel to PE bytes; corrected by excluding modeled entries and sentinel. All 94 semantic controls had already passed.','Heuristic disassembly neighborhoods can start inside instructions. Only explicitly aligned/reviewed instruction windows are used as semantic evidence; aligned mod-field receipt replaces the misaligned exploratory window.'],'unresolved':['Semantic name and complete writers of Game+0xb8 / current Game+0xc0','Whole-engine reachability, state restore, virtual graphics/cache and computed/indirect callers']})


def alias_count_audit():
    """Heuristic candidate finder only; selected instructions need source review."""
    import capstone
    from capstone import x86_const as cx
    clock('bounded Game count alias candidate audit')
    pe=PE('october');cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);cs.detail=True
    base,code=pe.text();starts=[]
    for h in pe.refs(0xe5371c)['absolute_byte_candidates']:
        if h['section']!='.text':continue
        i=int(h['address'],16)-base
        if code[i-1]==0xa1:starts.append(base+i-1)
        elif code[i-2]==0x8b and code[i-1]&0xc7==5:starts.append(base+i-2)
    starts.extend(int(h['address'],16) for h in pe.refs(0x4371e0)['relative_byte_candidates'] if h['opcode']=='0xe8')
    todo=[(a,{}) for a in starts];seen=set();hits={};methods=set();end=time.monotonic()+60
    while todo:
        assert time.monotonic()<end and time.time()<DEADLINE
        addr,initial=todo.pop();sig=(addr,tuple(initial.items()))
        if sig in seen:continue
        seen.add(sig);state=dict(initial);rows=list(cs.disasm(pe.data(addr,1200),addr))
        for i,ins in enumerate(rows):
            ops=ins.operands
            def val(o):
                if o.type==cx.X86_OP_REG:return state.get(o.reg)
                if o.type==cx.X86_OP_MEM:
                    m=o.mem
                    if m.base==m.index==0 and m.disp==0xe5371c:return ('game',0)
                return None
            for o in ops:
                if o.type==cx.X86_OP_MEM and o.mem.base in state and not o.mem.index:
                    tag,off=state[o.mem.base];offset=off+o.mem.disp
                    if tag=='game' and offset==0xb8:
                        hits[ins.address]=[f'{z.address:x}: {z.mnemonic} {z.op_str}' for z in rows[max(0,i-10):i+11]]
            if ins.mnemonic=='mov' and len(ops)==2 and ops[0].type==cx.X86_OP_REG:
                v=val(ops[1]);state.pop(ops[0].reg,None)
                if v:state[ops[0].reg]=v
            elif ins.mnemonic=='lea' and len(ops)==2 and ops[0].type==cx.X86_OP_REG:
                m=ops[1].mem;v=state.get(m.base);state.pop(ops[0].reg,None)
                if v and not m.index:state[ops[0].reg]=(v[0],v[1]+m.disp)
            elif ins.mnemonic in ('add','sub') and len(ops)==2 and ops[0].type==cx.X86_OP_REG:
                v=state.pop(ops[0].reg,None)
                if v and ops[1].type==cx.X86_OP_IMM:state[ops[0].reg]=(v[0],v[1]+ops[1].imm*(1 if ins.mnemonic=='add' else -1))
            elif ins.mnemonic=='call':
                target=ops[0].imm if ops[0].type==cx.X86_OP_IMM else None
                if state.get(cx.X86_REG_ECX)==('game',0) and target and base<=target<base+len(code):
                    methods.add(target);todo.append((target,{cx.X86_REG_ECX:('game',0)}))
                for r in (cx.X86_REG_EAX,cx.X86_REG_ECX,cx.X86_REG_EDX):state.pop(r,None)
                if target in (0x4371e0,0x5bc6d0):state[cx.X86_REG_EAX]=('game',0)
            elif ins.mnemonic=='ret' or ins.mnemonic=='int3':break
            elif ops and ops[0].type==cx.X86_OP_REG and ins.mnemonic not in ('test','cmp','push','nop') and not ins.mnemonic.startswith('j'):state.pop(ops[0].reg,None)
    result={'status':'HEURISTIC_CANDIDATES_NOT_COMPLETENESS','global_load_starts':len(starts),'windows':len(seen),'inferred_method_entries':list(map(hex,sorted(methods))),'hits':{hex(a):r for a,r in sorted(hits.items())},'limits':'Linear windows with approximate register aliases; branches, stack aliases, indirect stores, full state restore and unknown calls are not solved. Candidate function alignment/semantics must be checked independently; no absence claim.'}
    save(OUT/'COUNT_GATE_ALIAS_AUDIT_WITH_GETTER.json',result);print(json.dumps({'windows':len(seen),'hits':{hex(a):r for a,r in hits.items()}},indent=2))


def summarize():
    clock('documentation and compact receipt summary')
    em=json.loads((OUT/'EMULATION.json').read_bytes());mc=json.loads((OUT/'MAP_AND_COMMUNITY.json').read_bytes());lit=json.loads((OUT/'CARRIED_RESULT.json').read_bytes())
    scripts=['scripts/eye_placement_trace_20261025.py','scripts/eye_placement_emulate_20261025.py','scripts/eye_placement_compare_20261025.py','scripts/eye_placement_literal_20261025.py']
    save(OUT/'SUMMARY.json',{'status':'PLACEMENT_MECHANISM_VERIFIED_WITH_EXPLICIT_UNKNOWNS_NO_PLAINTEXT','start_utc':START,'hard_deadline_utc':dt.datetime.fromtimestamp(DEADLINE,dt.timezone.utc).isoformat(),'summary_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'baseline_commit':'788449fcbf6e9cd7b68be0d328490e3e1bed8d0c','builds':{n:{'path':str(p),'sha256':s} for n,(p,s) in SOURCES.items()},'native_direct_placement_calls_per_build':2,'message_ID_names':[r for r in mc['message_names_and_c0']],'location_rule':'Slot k in seeded eligible-cell search; ID2k-2 east at(+512*w+512*i-ox+48,512*j-oy+64), ID2k-1 west at(-512*w+512*i-ox+48,512*j-oy+64). West k1..4, east k1..5; native float-rounding/truncation contract is in replay source.','pairing':'First four search slots pair E_k/W_k under identical map and seed, separated by2*512*w horizontally. Existing community observation, now native checked.','runtime':'Player side/entry done flags and two suppression gates control attempts; seed/map control positions. No resolved content/orientation/reading-direction change. ID selects hardcoded content including c0.','unknowns':['Game+0xb8/current+0xc0 integer suppression field semantic name/complete writers and relation to New Game+','Computed/indirect caller completeness and full component/scheduler/save/reset dispatch','Special neighbor branch of player-biome query, translation/notification helpers and startup allocation/failure paths','Final sprite/cache/virtual graphics and complete live on-screen behavior','Authoring cipher, authorial global reading order, offline c0 meaning'],'source_scan_counts':[{'archive':a['archive'],'files':a['files_scanned'],'matching_files':len(a['hit_files'])} for a in json.loads((OUT/'LUA_XML.json').read_bytes())['archives']],'controls':{'synthetic_native_cases':em['case_count'],'synthetic_instruction_events':em['instruction_steps'],'paired_rank_checks':em['paired_rank_checks'],'static_map_and_fractional_cases':len(mc['native_model_comparison_cases']),'extra_float_cases':12,'literal_scalar_comparisons':332},'literal':{'settings':lit['native']['result']['configurations'],'caps':0,'complete_joined_streams':0,'longest_prefix':14,'first_boundary':98,'boundaries_reached':0,'new_independent_negative_coverage':0},'unknown_key_fits':0,'original_key_gate_credit_or_change':0,'sources':{p:{'sha256':sha((ROOT/p).read_bytes()),'bytes':(ROOT/p).stat().st_size} for p in scripts},'safety_exception':'Initial venv ensurepip bootstrap used inherited system TEMP outside authorized write roots; disclosed, no external cleanup attempted. Subsequent pip/research writes directed into repository. No global installation.','next':'Bounded def-use audit of the unresolved native Game count gate and save/reset/New Game+ lifecycle; requires new owner/orchestrator direction.'})
    save(OUT/'SETUP_EXCEPTION.json',{'status':'WRITE_ROOT_RESTRICTION_EXCEPTION','description':'The initial python -B -m venv command preceded TEMP/TMP redirection. Inherited values were C:/Users/Vycto/AppData/Local/Temp; Python312 ensurepip source at Lib/ensurepip/__init__.py lines167..190 uses TemporaryDirectory and writes bundled wheels there. Transient bootstrap writes therefore occurred outside the authorized repository/scratchpad roots.','disclosure':'Explicitly disclosed in user commentary and the report. No manual outside-root cleanup or filesystem audit was attempted.','correction':'Subsequent pip command set TEMP/TMP to results/eye_placement_trace_20261025/generated/tmp, used --no-cache-dir and --disable-pip-version-check, installed capstone5.0.9 and unicorn2.1.4 only in local ignored venv. No persistent/global package or setting change.','read_only_setup_evidence':'Inspected inherited TEMP/TMP environment variables and the exact installed Python ensurepip source, not power/event logs or private data.'})
    files=[]
    for p in sorted(GEN.rglob('*')):
        if p.is_file():files.append({'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())})
    index=GEN/'GENERATED_MANIFEST.json';save(index,files)
    groups={}
    for row in files:
        part=Path(row['path']).relative_to(GEN.relative_to(ROOT)).parts[0]
        g=groups.setdefault(part,{'files':0,'bytes':0});g['files']+=1;g['bytes']+=row['bytes']
    save(OUT/'MANIFEST.json',{'generated_manifest':{'path':index.relative_to(ROOT).as_posix(),'bytes':index.stat().st_size,'sha256':sha(index.read_bytes())},'generated_files':len(files),'generated_bytes':sum(r['bytes'] for r in files),'groups':groups,'source_pins':{p:sha((ROOT/p).read_bytes()) for p in scripts},'dependencies':{'python':'3.12','LLVM':'21.1.8 / a3be577fb4ce2267477af45614d011c4b12a1e968aee4c8651ea22a3dc55091a','capstone_distribution':'5.0.9','capstone_API':'5.0.7','unicorn':'2.1.4'},'commands':'Every LLVM command is in its *_DISASSEMBLY.json receipt. Initial producers and controlled replay instructions are in notes/EYE_PLACEMENT_TRACE_20261025.md. Timed literal native commands are in CARRIED_CONTROLS/CARRIED_RESULT; their binary/source pins are mandatory.','random_seeds':{'native_synthetic':2026102501,'literal_control':2026102507},'policy':'No generated body, executable, native instruction bytes, WAK member contents, package cache or bulk wire is committed. Only compact metadata and regeneration scripts.'})


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('action',choices=['scope','refs','disasm','neighborhoods','strings']);ap.add_argument('--binary',choices=SOURCES,default='october');ap.add_argument('--address',type=lambda x:int(x,0));ap.add_argument('--stop',type=lambda x:int(x,0));ap.add_argument('--label');a=ap.parse_args()
    if a.action=='scope':scope()
    elif a.action=='refs':
        clock('refs '+a.binary+' '+hex(a.address));pe=PE(a.binary);r=pe.refs(a.address);save(OUT/(a.binary+'_'+(a.label or hex(a.address))+'_REFS.json'),r);print(json.dumps(r,indent=2))
    elif a.action=='disasm':disasm(a.binary,a.address,a.stop,a.label)
    elif a.action=='neighborhoods':neighborhoods(a.binary,a.address,a.label)
    elif a.action=='strings':strings(a.binary)
