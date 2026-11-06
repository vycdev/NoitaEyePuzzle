"""Resume a pre-null adapter binding failure, without a second raw Eye read."""
from m90_1108_stage3 import *
if __name__=='__main__':
 source=(ROOT/'scripts/m90_1108_stage3.py').read_text();node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)and n.name=='main');lines=source.splitlines();body='\n'.join(lines[node.lineno-1:node.end_lineno])+'\n'
 start=body.index(" assert not(G/'Eye.json').exists()")
 end=body.index(' init_metrics();members=',start)
 body=body[:start]+" packet=read(G/'Eye.json')['ciphertext'];assert sha(G/'Eye.json')==read(R/'PINS1108.json')['packet_sha256'];assert packet==read(G/'curve_Eye.json')['ciphertext']\n"+body[end:]
 body=body.replace(' init_metrics();members='," globals()['make_null']=init_metrics()['make_null'];members=")
 assert not (R/'EYE_INPUT_SEAL1108.json').exists(),'NO_CENSUS_RESTART'
 assert not list(G.glob('Eye_null*.json')),'FAILURE_WAS_BEFORE_NULL_GENERATION'
 write(R/'ADAPTER_CORRECTION1108.json',dict(original=pin(ROOT/'scripts/m90_1108_stage3.py'),resume=pin(Path(__file__)),failure='NameError: make_null was rebound in stage2 module but not copied into already-imported stage3 globals. Error preceded every null or family call.',correction='Rebind only make_null from init_metrics return namespace; reuse the already sealed cached933packet; no second raw read.',rules_seeds_members_checker_unchanged=True,raw_reads_so_far=1,null_calls_before_failure=0,family_calls_before_failure=0))
 checkpoint('stage3 correct pre-null adapter binding and reuse sealed packet')
 exec(compile(body,'m90_1108_cached_resume','exec'),globals());main()
