import json
import time
from panelcheck import OUT, data, tests, inputs, run

if __name__=='__main__':
    tests('stream')
    d=[b[1:] for b in data()]
    out={}
    for name,ws in inputs().items():
        target=json.loads((OUT/'edges.json').read_text())[name]
        start=time.monotonic()
        row,=run([(target['best'],ws,d)],'stream')
        out[name]=dict(answer=row,seconds=time.monotonic()-start)
        print(name,out[name],flush=True)
        (OUT/'stream.json').write_text(json.dumps(out,indent=2)+'\n')
        assert row[:2]==[target['best'],target['ties']]
