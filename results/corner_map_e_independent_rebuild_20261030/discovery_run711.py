#!/Users/vycdev/eyeloop/venv/bin/python
import json,pathlib,subprocess,time,sys
D=pathlib.Path(__file__).resolve().parent;G=D/'generated'; mode=sys.argv[1]; timings={}
for cohort in ('661','680'):
    inp=G/(f'pilot_{cohort}_packets.jsonl' if mode in ('pilot','slow') else f'{cohort}_packets.jsonl'); out=G/f'{mode}_{cohort}_discovery.jsonl'
    t=time.monotonic();cmd=['node',str(D/'discover711.cjs'),str(inp),str(out)]+(['slow'] if mode=='slow' else [])
    r=subprocess.run(cmd,check=True,capture_output=True,text=True);timings[cohort]={'seconds':time.monotonic()-t,'output':json.loads(r.stdout)};print(cohort,timings[cohort],flush=True)
(G/f'{mode.upper()}_DISCOVERY_TIMING.json').write_text(json.dumps(timings,indent=2)+'\n')
