"""Export each view's surviving passages while preserving the full mask separately."""
import hashlib,json,sys
from pathlib import Path
count=0
with open(sys.argv[1]) as src,open(sys.argv[2],'x') as dst:
    for line in src:
        row=json.loads(line)['payload'];windows=row['original']['windows']
        views=[[w for w in windows if drop not in w[:2]] for drop in range(-1,9)]
        assert all(all(drop not in w[:2] for w in views[drop+1]) for drop in range(9))
        dst.write(json.dumps({'id':row['id'],'windows':views},separators=(',',':'))+'\n');count+=1
print(json.dumps({'packets':count,'views':10*count,'sha256':hashlib.sha256(Path(sys.argv[2]).read_bytes()).hexdigest()}))
