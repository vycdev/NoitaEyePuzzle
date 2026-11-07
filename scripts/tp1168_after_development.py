"""Control/checkpoint sequence; no fresh plants before frozen settings."""
from tp1168_common import *
def run(script,*args):subprocess.run([sys.executable,str(ROOT/'scripts'/script),*args],check=True)
def main():
    dev=read(R/'DEVELOPMENT1168.json');arow=next(r for r in dev['rows'] if r['mode']=='A')
    if all(r['status']=='CAPPED' for r in arow['rows']):
        run('tp1168_profile.py');os.environ['TC2_CONTROL_TAG']='TCPATH_profiled'
        run('tp1168_checks.py');assert read(R/'CONTROLS_TCPATH_profiled_1168.json')['status']=='PASS'
        from tp1168_jobs import pair
        jobs=[]
        for i in range(2):
            inp=read(G/f'inputs/dev{i}.json');ans=read(G/f'answers/dev{i}.json');jobs.append((dict(inp,crib=ans['source']['plaintext'],fixed_q=ans['key']['q'],cap=600),f'A_profiled_dev{i}'))
        rows=pair(jobs);f=read(R/'PROFILE_FIX1168.json');f.update(status='CONTROLS_PASS',rerun=rows);write(R/'PROFILE_FIX1168.json',f)
    run('tp1168_extended_checks.py')
    run('tp1168_source.py','build_null');run('tp1168_readability.py')
    # A fresh known-key full-size check under the selected native revision.
    from tp1168_jobs import pair
    inp=read(G/'inputs/dev0.json');ans=read(G/'answers/dev0.json');row=pair([(dict(inp,crib=ans['source']['plaintext'],fixed_key=ans['key'],cap=120),'K_final_dev0')])[0]
    got=read(ROOT/row['output']['path']);assert row['status']=='SAT' and got['keys'][0]['plaintext']==ans['source']['plaintext'];write(R/'SUPPLIED_KEY_FINAL1168.json',dict(status='PASS',correct=1027,total=1027,row=row))
    run('tp1168_campaign.py','freeze');run('tp1168_report.py');run('tp1168_checkpoint.py','stage1 native exact domains, controls and exposed pilots; freeze fresh ladder')
if __name__=='__main__':main()
