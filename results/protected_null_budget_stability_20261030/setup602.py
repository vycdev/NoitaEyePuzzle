"""Copy only the named completed dependency closure into owned ignored storage."""
import hashlib,json,pathlib,shutil,datetime
D=pathlib.Path(__file__).resolve().parent
ROOT=D.parents[1]
LANE1=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
def pin(p):
    b=p.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def setup():
    target=D/'generated/deps';target.mkdir(parents=True,exist_ok=True)
    card=LANE1/'results/queued_reader_tape_grid_20261030/INPUTS.json'
    files=json.loads(card.read_text())['files'];receipts=[]
    extra=['INPUTS.json','PROTOCOL.json','REPRODUCE.md','worker582.cjs','machines582.cjs','second582.py']
    for name in extra:
        p=LANE1/'results/queued_reader_tape_grid_20261030'/name
        files.append(dict(path=str(p.relative_to(LANE1)),**pin(p)))
    for q in files:
        p=LANE1/q['path'];assert pin(p)=={k:q[k] for k in ('bytes','sha256')},q['path']
        dst=target/q['path'];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
        receipts.append(dict(source=str(p),destination=str(dst.relative_to(D)),**pin(dst)))
    archive=ROOT/'results/protected_block_null_complete_audit_20261030'
    pins=json.loads((archive/'PRODUCT_PINS.json').read_text())['main']
    for name in ('pairs.jsonl','traces.jsonl'):
        src=archive/'generated/main444'/name;assert pin(src)==pins[name]
        dst=D/'generated/archive'/name;dst.parent.mkdir(parents=True,exist_ok=True)
        # One complete archived call path, not another 64-packet replay.
        with src.open() as f:line=next(f)
        dst.write_text(line);receipts.append(dict(source=str(src),full_source_pin=pins[name],projection='first serialized row',destination=str(dst.relative_to(D)),**pin(dst)))
    save(D/'INPUTS.json',dict(start_utc='2026-10-30T08:45:45Z',deadline_utc='2026-10-30T11:45:45Z',files=receipts,
      allowlist='Named completed582 closure;444 first archived S/H+call path and static tiny specifications;588 note context only. No running599/600/597/598 or Eye input.',
      owned=['results/protected_null_budget_stability_20261030/','notes/PROTECTED_NULL_BUDGET_STABILITY_20261030.md','notes/pending/step602_IDEAS_ROWS.md']))
if __name__=='__main__':setup()
