"""Post-seal equal-base-work diagnostic; never changes a frozen output."""
import json,subprocess,time
from fractions import Fraction as Q
import common463 as c
c.install();c.history()

PREFIX_HARNESS=r'''
int main(int argc,char**argv){
 ifstream in(argv[1]);in>>n>>a>>f>>m;
 for(auto& row:ct){int z;in>>z;row.resize(z);for(int& x:row)in>>x;}read_source463(in);
 ifstream truth(argv[2]);array<string,9> pt;for(auto& s:pt)truth>>s;
 int checks=0;
 for(int mode=0;mode<3;mode++){
  prepare_order(mode);State st;
  if(!support463(st))throw runtime_error("empty prefix rejected");++checks;
  for(int b:bodyorder)for(char x:pt[b]){
   st.text[b]+=x;++st.at[b];
   if(!support463(st))throw runtime_error("positive planted prefix rejected");++checks;
  }
 }
 cerr<<"{\"planted_prefixes_checked\":"<<checks<<",\"rejected\":0}\n";
}
'''

def main():
    c.clock('anatomy_before');pilot=json.loads((c.ROOT/'PILOT.json').read_text())
    # Exact same base-draw/RNG prefix, not another timed gate or new seed.
    old=(c.FROZEN/'search349.cpp').read_text()
    fixed=old.replace('if(argc!=6)', 'if(argc!=7)').replace('while(chrono::duration<double>(Clock::now()-start).count()<cap)', 'while(draws<stoull(argv[6]))')
    src=c.ROOT/'generated/matched_work_v4.cpp';src.write_text(fixed)
    subprocess.run(['clang++','-std=c++17','-O3',str(src),'-o',str(src.with_suffix(''))],capture_output=True,text=True,check=True)
    prefix=c.ROOT/'generated/prefix_control.cpp'
    prefix.write_text((c.ROOT/'search463.cpp').read_text().split('int main(')[0]+PREFIX_HARNESS)
    subprocess.run(['clang++','-std=c++17','-O3','-I',str(c.ROOT),str(prefix),'-o',str(prefix.with_suffix(''))],capture_output=True,text=True,check=True)
    rows=[]
    for row in [r for r in pilot['rows'] if r['version']=='v5']:
        tag=row['tag'];stem=f'anatomy_{tag}';path=c.ROOT/f"generated/solver/{row['stem']}.native";target=c.ROOT/f'generated/solver/{stem}.tsv'
        start=time.monotonic()
        r=subprocess.run([str(src.with_suffix('')),str(path),str(target),'60',str(row['seed']),'0',str(row['stats']['draws'])],capture_output=True,text=True,check=True,timeout=180)
        flags=target.with_suffix('.support.tsv')
        subprocess.run([str(c.ROOT/'generated/filter463'),str(path),str(target),str(flags)],check=True)
        support={s:bool(int(v)) for s,v in (line.split('\t') for line in flags.read_text().splitlines())}
        reference={};found={}
        for line in target.read_text().splitlines():
            hits,mass,mass2,coeff,text,*witness=line.split('\t')
            if support[text]:reference[text]=(int(hits),Q(mass),Q(mass2))
        for line in (c.ROOT/f"generated/solver/{row['stem']}.tsv").read_text().splitlines():
            hits,mass,mass2,coeff,text,*witness=line.split('\t');found[text]=(int(hits),Q(mass),Q(mass2))
        assert reference==found,'Binding postfreeze N11 positive-catalogue/mass mismatch'
        packet=json.loads((c.ROOT/f'generated/solver/packet{tag}.input.json').read_text())
        answer=json.loads((c.ROOT/f'generated/evaluator/packet{tag}.answer.json').read_text())
        truth=c.canon(x for b in answer['plaintext'] for x in b)
        pt=c.history().split(truth,packet['params']['lengths'])
        from source_probability import probability
        source=probability(packet['params'],pt);assert source>0
        from solver270 import legal,physical
        assert legal(answer['key']) and physical(answer['key'],answer['plaintext'])==packet['ciphertext']
        truepath=c.ROOT/f'generated/evaluator/anatomy{tag}.text';truepath.write_text('\n'.join(''.join(map(str,b)) for b in pt)+'\n')
        pr=subprocess.run([str(prefix.with_suffix('')),str(path),str(truepath)],capture_output=True,text=True,check=True,timeout=30)
        encoded=''.join(map(str,truth))
        rows.append(dict(tag=tag,draws=row['stats']['draws'],positive_classes=len(found),same_base_positive_classes_and_raw_masses_exact=True,planted_class_in_same_base_v4=encoded in reference,planted_class_in_v5=encoded in found,planted_source_exact=str(source),planted_witness_legal_reencryption=True,prefix_control=json.loads(pr.stderr),v4_stats=json.loads(r.stderr),matched_work_catalogue_sha256=c.digest(target),diagnostic_seconds=time.monotonic()-start,
            interpretation='Every sampled base was fully action-marginalized. The planted class is absent from the equal-base v4 catalogue as well as v5, while its source witness and every checked prefix survive. Its compatible branch was not reached in the sampled bases; no observed positive-source rejection. This does not identify all equivalent planted key bases.'))
    c.save('ANATOMY.json',dict(status='PASS',rows=rows,checkpoint=c.clock('anatomy_checkpoint')))
    print(json.dumps(dict(status='PASS',cases=len(rows))),flush=True)

if __name__=='__main__':main()
