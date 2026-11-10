"""Resumable enumeration of necessary Noita copy repairs, no decoder or key fit."""
from ec1267_model import *
import argparse, base64

def seed_state(tag):
    state=read(R/f'EYE_{tag}.json');proof=read(R/f'PROOF_{tag}.json')
    state['cut_supports']=[]
    for encoded in proof['support_bitsets']:
        bits=int.from_bytes(base64.b64decode(encoded),'little')
        state['cut_supports'].append([a for a in range(proof['atoms']) if bits>>a&1])
    return state
def run():
    ap=argparse.ArgumentParser();ap.add_argument('--resume',action='store_true');ap.add_argument('--tag',default='U',choices=['S3','U'])
    ap.add_argument('--state-dir',default='results/editcells_1267/generated');ap.add_argument('--session-seconds',type=float,default=23.5*3600)
    ap.add_argument('--checkpoint-seconds',type=float,default=30);args=ap.parse_args()
    workers=int(os.environ.get('LONGJOB_WORKERS','1'));assert workers in (1,2)
    dest=ROOT/args.state_dir;assert dest.resolve().is_relative_to(ROOT);dest.mkdir(parents=True,exist_ok=True)
    (dest/'.gitignore').write_text('*\n')
    checkpoint=dest/'CHECKPOINT.json';progress=dest/'PROGRESS.json';result=dest/'RESULT.json'
    if result.exists():print('Already complete',flush=True);return
    if not (G/'oracle.dylib').exists():subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/ec1267_oracle.cpp','-o',str(G/'oracle.dylib')],check=True)
    state=read(checkpoint) if checkpoint.exists() else seed_state(args.tag)
    resumed=len(state['optimal_sets']);print(json.dumps(dict(event='resume',finished_optima=resumed,iterations=state['iterations'],minimum=state['minimum'],workers_used=1,worker_limit=workers)),flush=True)
    if state['enumeration']=='COMPLETE':write(result,state);return
    ws,c=geometry();ww=ws[:18 if args.tag=='S3' else 29];inst=Instance(eye(),ww,c[args.tag]['background'])
    # All stored optima remain blocked. Supports are rebuilt/replayed once on
    # each restart; completed search candidates themselves are not rerun.
    out=inst.solve(cap=args.session_seconds,enumerate_cap=10**9,known_upper=state['minimum'],save=checkpoint,
                   resume_state=state,progress_path=progress,checkpoint_interval=args.checkpoint_seconds)
    if out['enumeration']=='COMPLETE':
        write(result,out);print(json.dumps(dict(event='complete',optima=len(out['optimal_sets']),minimum=out['minimum'])),flush=True)
    else:print(json.dumps(dict(event='session_capped',optima=len(out['optimal_sets']),initial_finished_optima=resumed)),flush=True)
if __name__=='__main__':run()
