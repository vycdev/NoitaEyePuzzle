"""Reconcile independent displacement candidates with decompiler SSA provenance.
Game classifications are witnessed contexts, not universal proofs over indirect calls.
Unknown expressions, missing functions and failed decompilations remain explicit.
"""
from pathlib import Path
from collections import defaultdict
import argparse,bisect,json,re
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'results/eye_counter_trace_20261103';GEN=OUT/'generated'
def split(s):
    ans=[];level=0;last=0
    for i,c in enumerate(s):
        if c=='(':level+=1
        elif c==')':level-=1
        elif c==',' and level==0:ans.append(s[last:i]);last=i+1
    ans.append(s[last:]);return ans
def run(build):
    folder=GEN/(build+'_ghidra');field=0xb8 if build=='october' else 0xc0
    flows={}
    if (folder/'flow.jsonl').exists():
        for line in (folder/'flow.jsonl').read_text().splitlines():
            row=json.loads(line);flows[int(row['function'],16)]=row
    ctx=defaultdict(lambda:defaultdict(set));witness={};ctor=0x5bc6d0 if build=='october' else 0x635c20
    ctx[ctor][0].add(0);witness[(ctor,0,0)]='constructor this, independently verified allocation'
    returns={f:[op['inputs'][1] for op in r.get('ops',[]) if op['op']=='RETURN' and len(op['inputs'])>1] for f,r in flows.items()}
    def evaluate(s,f,args=None,depth=0):
        if depth>35:return set()
        if s=='GAME':return {0}
        if s.startswith('P:'):
            try:i=int(s[2:])
            except ValueError:return set()
            return args.get(i,set()) if args is not None else ctx[f].get(i,set())
        m=re.fullmatch(r'([A-Z]+)\((.*)\)',s)
        if not m:return set()
        op=m[1];parts=split(m[2])
        if op in ('ADD','SUB'):
            a,b=parts
            if b.startswith('C:'):
                off=int(b[2:],16);off=off if off<2**31 else off-2**32
                return {x+(off if op=='ADD' else -off) for x in evaluate(a,f,args,depth+1)}
            if op=='ADD' and a.startswith('C:'):
                return {x+int(a[2:],16) for x in evaluate(b,f,args,depth+1)}
        elif op=='PTRADD' and parts[1].startswith('C:') and parts[2].startswith('C:'):
            return {x+int(parts[1][2:],16)*int(parts[2][2:],16) for x in evaluate(parts[0],f,args,depth+1)}
        elif op=='RET':
            try:target=int(parts[0],16)
            except ValueError:return set()
            values={i:evaluate(x,f,args,depth+1) for i,x in enumerate(parts[1:])};out=set()
            for expr in returns.get(target,[]):out.update(evaluate(expr,target,values,depth+1))
            return out
        # PHI needs all branch alternatives separately: unsupported joins stay UNKNOWN.
        return set()
    for iteration in range(64):
        changed=False
        for f,row in flows.items():
            for op in row.get('ops',[]):
                if op['op']=='CALL' and op['inputs'][0].startswith('C:'):
                    callee=int(op['inputs'][0][2:],16)
                    for i,expr in enumerate(op['inputs'][1:]):
                        for delta in evaluate(expr,f):
                            if delta not in ctx[callee][i]:
                                ctx[callee][i].add(delta);witness[(callee,i,delta)]={'caller':hex(f),'site':op['address'],'expr':expr};changed=True
        if not changed:break
    accesses=[];passes=[];new=set();indirect=[]
    for f,row in flows.items():
        for op in row.get('ops',[]):
            if op['op'] in ('LOAD','STORE'):
                expr=op['inputs'][1];deltas=evaluate(expr,f)
                if any(delta<=field<delta+op.get('memory_size',1) for delta in deltas):
                    accesses.append({'address':op['address'],'function':hex(f),'kind':('INC' if op.get('asm','').upper().startswith('INC') else 'DEC' if op.get('asm','').upper().startswith('DEC') else 'ZERO' if op['inputs'][2]=='C:0' else 'WRITE') if op['op']=='STORE' else 'READ','value':op['inputs'][2] if op['op']=='STORE' else None,'pointer_expression':expr,'asm':op.get('asm'),'game_offsets':sorted(deltas),'memory_size':op.get('memory_size'),'status':'GAME_CONTEXT_PROVED','qualification':'Witnessed Game context; unsupported paths are not disproved.'})
            if op['op']=='CALL':
                for i,expr in enumerate(op['inputs'][1:]):
                    deltas=evaluate(expr,f)
                    if deltas:
                        callee=int(op['inputs'][0][2:],16) if op['inputs'][0].startswith('C:') else None
                        passes.append({'caller':hex(f),'address':op['address'],'callee':None if callee is None else hex(callee),'argument':i,'game_offsets':sorted(deltas),'expression':expr})
                        if callee is not None and callee not in flows:new.add(callee)
            elif op['op']=='CALLIND' and (ctx[f] or any('GAME' in v for v in op['inputs'])):indirect.append({'function':hex(f),**op})
    # Separate linear sweep was produced without Ghidra boundaries.
    scan=json.loads((GEN/(build+'_capstone.json')).read_text());intervals=[]
    for line in (folder/'functions.tsv').read_text().splitlines()[1:]:
        cols=line.split('\t');ent=int(cols[0],16)
        for lo,hi in re.findall(r'([0-9a-fA-F]{6,})\s*,\s*([0-9a-fA-F]{6,})',cols[2]):intervals.append((int(lo,16),int(hi,16),ent))
    intervals.sort();starts=[x[0] for x in intervals];at=defaultdict(list)
    for a in accesses:at[int(a['address'],16)].append(a)
    for row in scan['candidates']:
        va=int(row['address'],16);idx=bisect.bisect_right(starts,va)-1
        ent=intervals[idx][2] if idx>=0 and va<=intervals[idx][1] else None;row['function']=None if ent is None else hex(ent)
        if at[va]:row['classification']='GAME';row['reason']='Decompiler SSA proves this access in a witnessed Game-pointer context';row['ssa']=at[va]
        else:
            row['classification']='UNKNOWN';row['reason']='No proved Game or other-object base; not omitted'
            if ent is not None and ent not in flows:new.add(ent)
    req=folder/'flow_requests.txt';prev=set(req.read_text().splitlines()) if req.exists() else set();prev.update(hex(x) for x in new);req.write_text('\n'.join(sorted(prev,key=lambda x:int(x,16)))+'\n')
    result={'build':build,'decompiled_functions':len(flows),'context_iterations':iteration+1,'contexts':{hex(f):{str(k):sorted(v) for k,v in ps.items()} for f,ps in ctx.items() if ps},'witnesses':[{ 'callee':hex(f),'argument':i,'delta':delta,'source':v} for (f,i,delta),v in witness.items()],'field_accesses':accesses,'game_pointer_calls':passes,'new_requested_functions':len(new),'indirect_calls_in_context_functions':indirect,'linear_scan':scan,'limits':'Positive witnessed contexts only; all other bases remain UNKNOWN. PHI, indirect calls, dynamic pointer arithmetic, missing summaries and generic memory/serialization operations require separate review. No complete-writer absence claim.'}
    (GEN/(build+'_reconciliation.json')).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'functions':len(flows),'accesses':accesses,'new_functions':len(new),'capstone_candidates':len(scan['candidates'])},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('build');run(p.parse_args().build)
