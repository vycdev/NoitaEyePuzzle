"""Controlled negative test: restore only v3's lost-rejection bug and trace it.

Uses the failing supplied base, with independent brute-force nogood assertion.
This is an expected failure of historical v3, never a v4 control failure.
"""
import hashlib,json,re,subprocess
from common import ROOT,save,clock,digest
from controls349 import HARNESS,exact_domain

def main():
    source=(ROOT/'search349.cpp').read_text().split('int main(')[0]
    source=source.replace('unsigned conflicts=selected_rejected;','unsigned conflicts=base;')
    source=source.replace('return ((conflicts|fail)&~(1u<<letter))|base;','return fail;')
    source=source.replace('return any?0:((conflicts&~(1u<<letter))|base);', 'if(!any&&(selected_rejected&~conflicts))cerr<<"DROPPED endpoint="<<selected_rejected<<" visited="<<conflicts<<" eliminated="<<letter<<" bad="<<((conflicts&~(1u<<letter))|base)<<" retained="<<(((conflicts|selected_rejected)&~(1u<<letter))|base)<<"\\n";\n return any?0:((conflicts&~(1u<<letter))|base);')
    # Keep the first independent physical completion as a constructive witness.
    source=source.replace('if(brute_completion(assignments,j+1)){assignments[j]=-1;return true;}','if(brute_completion(assignments,j+1))return true;')
    source=source.replace('cerr<<"UNSOUND NOGOOD mask="<<why<<" chosen="<<join(chosen)<<"\\n";', 'cerr<<"UNSOUND NOGOOD mask="<<why<<" chosen="<<join(chosen)<<" witness="<<join(fixed)<<"\\n";')
    source=source.replace('throw runtime_error("brute-force nogood assertion failed");','exit(42);')
    path=ROOT/'generated/historical_v3_trace.cpp';path.write_text(source+HARNESS.replace('SET_ORDER','prepare_order(mode);'))
    subprocess.run(['clang++','-O3','-std=c++17','-DCONTROL_EXACT','-DASSERT_NOGOOD',str(path),'-o',str(path.with_suffix(''))],check=True,capture_output=True)
    child=subprocess.run([str(path.with_suffix('')),str(ROOT/'generated/historical_failure.input'),str(ROOT/'generated/historical_v3_trace.tsv'),'1'],capture_output=True,text=True,timeout=120)
    (ROOT/'generated/historical_v3_trace.stderr').write_text(child.stderr)
    constructive=None
    match=re.search(r'UNSOUND NOGOOD mask=(\d+) chosen=([\d,-]+) witness=([\d,-]+)',child.stderr)
    if match:
        mask=int(match[1]);chosen=list(map(int,match[2].split(',')));witness=list(map(int,match[3].split(',')))
        packet=json.loads((ROOT/'generated/solver/packet316100002.input.json').read_text());answer=json.loads((ROOT/'generated/evaluator/packet316100002.answer.json').read_text());key=answer['key'];S=key['S'].copy();S[0],S[1]=S[1],S[0];p=packet['params'];dom=exact_domain(p['n'],p['f'],p['m'],key['F']);text=[];reencrypted=[]
        for j in range(p['a']):
            assert not(mask&(1<<j)) or chosen[j]==witness[j]
            assert all(S[dom[witness[j]][0][r]]!=key['read'][j] for r in key['read'])
        for row in packet['ciphertext']:
            deck=list(range(p['n']));plain=[];out=[]
            for label in row:
                j=next(j for j,r in enumerate(key['read']) if deck[r]==label);plain.append(j);out.append(deck[key['read'][j]])
                t=dom[witness[j]][0];deck=[deck[S[t[x]]] for x in range(p['n'])]
            text+=plain;reencrypted.append(out)
        assert reencrypted==packet['ciphertext']
        constructive=dict(mask=mask,chosen=chosen,legal_completion=witness,all_cited_assignments_preserved=True,full_physical_reencryption=True,plaintext_sha256=hashlib.sha256(bytes(text)).hexdigest())
    save('V3_CAUSAL_TRACE.json',dict(status='EXPECTED HISTORICAL V3 FAILURE' if child.returncode==42 else 'TRACE INCONCLUSIVE',returncode=child.returncode,trace=child.stderr[-6000:],source_sha256=digest(path),historical_v3_exit_rules_restored=True,constructive_witness=constructive,full_trace_sha256=digest(ROOT/'generated/historical_v3_trace.stderr'),checkpoint=clock('historical_trace_checkpoint')))
    assert child.returncode==42,child.stderr

if __name__=='__main__':main()
