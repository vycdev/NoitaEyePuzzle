"""Re-establish the prefix menu via the alternate W572 backend."""
from link import save, replay
from transport import load
from project import solve
from collections import Counter
p=load('inputs.json')
text=[r[:30] for r in p['text']]
wire=p['wire']
expected=set(map(tuple,p['offers']+p['off']))
out=solve(dict(crib=text,glyphs=wire),False,600,105)
found=set()
for item in out.pop('rows'):
    m=item['move']
    replay(text,wire,[],m,item['witness'])
    found.add(tuple(m))
out.update(count=len(found),extra=sorted(found-expected),missing=len(expected-found),
           widths=Counter(sum(j!=v for j,v in enumerate(m)) for m in found))
print(out)
save('prefix.json',out)
