"""Formatting-only canonical dictionary display; no numerical/source edits."""
from common685 import *
import ast,shutil
def canonical_markdown(path):
    p=pathlib.Path(path);old=p.read_text();out=[];values=[]
    for line in old.splitlines():
        cells=line.split('|')
        if len(cells)>3 and cells[1] in ('all','en','fi') and cells[-2].startswith('{'):
            value=ast.literal_eval(cells[-2]);new=json.dumps(value,sort_keys=True,separators=(',',':'));assert ast.literal_eval(new)==value
            values.append(value);cells[-2]=new;line='|'.join(cells)
        out.append(line)
    new='\n'.join(out)+'\n';p.write_text(new)
    return dict(file=str(p.relative_to(ROOT)),dictionary_cells=len(values),numeric_digest=hashlib.sha256(json.dumps(values,sort_keys=True).encode()).hexdigest(),changed=old!=new)
def main():
    g=G/'pre_formatting';g.mkdir(exist_ok=False);receipt=[]
    for p in [D/'PILOT_EXTENDED.md',G/'writer_rehearsal/CONTROL_EXTENDED.md']:
        shutil.copy2(p,g/p.name);receipt.append(canonical_markdown(p))
    for name in ('seed_replay','empty_rebuild'):
        shutil.move(G/name,g/name)
    save('FORMATTING_REPAIR_1.json',dict(status='FORMAT_ONLY',failure='Empty rebuild had equal canonical JSON but a different insertion order in displayed passage-length dictionaries. No count, threshold, row, statistic, seed or finalizer value changed.',method='Parse and canonically serialize only the passage-length dictionary column; leave all other columns byte-identical.',files=receipt,logic_repairs=1,formatting_repairs=1,scientific_code_unchanged=True))
    x=load(D/'REPAIR.json');x['formatting_repairs']=1;save('REPAIR.json',x)
if __name__=='__main__':main()
