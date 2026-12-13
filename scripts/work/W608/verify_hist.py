from draws import *
ws=read(OUT/'witnesses.json')
path=BULK/'partial.json'
assert ws['bulk']==pin(path)
count=exact=0
for short,long,panels in zip(ws['records'],read(OUT/'fast.json')['rows'],read(path)):
    assert short['key']==long['key']
    for nodes,full,partial in zip(short['nodes'],long['panels'],panels):
        assert nodes==[min(100001,x) for x in full['nodes']]
        if not full['hist']:continue
        for d in range(2):
            count+=1
            if nodes[d]<=100000:
                exact+=1
                assert partial[d]==full['hist']
            for a,h in enumerate(partial[d]):
                assert all(full['hist'][a][k]>=v for k,v in h.items())
print('Comparable directions',count,'complete partial',exact)
