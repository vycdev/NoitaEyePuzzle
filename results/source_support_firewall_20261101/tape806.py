"""Execute only the allowed generator source on a finite prescribed draw tape."""
class Tape:
    def __init__(self,p,w):
        calls=[]
        for v in w['base']:calls.append(('randrange',(p['a'],),v))
        for (_,_,ch),v in zip(p['forks'],w['forks']):calls.append(('sample',(tuple(range(p['a'])),len(ch)),v))
        for events in w['noise']:
            for t,flag,v in events:
                calls.append(('random',(),0.0 if flag else 0.5))
                if flag:calls.append(('randrange',(p['a']-1,),v))
        calls.append(('randint',(p['motif_min'],p['motif_max']),w['M']))
        for v in w['motif']:calls.append(('randrange',(p['a'],),v))
        for i,at,off in zip((1,2),w['starts'],p['motif_offsets']):calls.append(('randint',(6,p['lengths'][i]-w['M']-off),at))
        if w['with_blocks']:
            for (_,_,ch),c,tokens in zip(p['forks'],w['children'],w['edit_tokens']):
                calls.append(('randrange',(len(ch),),c))
                for v in tokens:calls.append(('randrange',(p['a'],),v))
        self.calls=calls;self.index=0
    def take(self,name,args):
        entry=self.calls[self.index];self.index+=1
        assert entry[:2]==(name,args),(self.index,entry,(name,args))
        return entry[2]
    def randrange(self,a):return self.take('randrange',(a,))
    def randint(self,a,b):return self.take('randint',(a,b))
    def sample(self,xs,k):return self.take('sample',(tuple(xs),k))
    def random(self):return self.take('random',())

def replay(source,p,text,w,accepted):
    tape=Tape(p,w);out=source(p,tape,with_blocks=w['with_blocks'])
    assert tape.index==len(tape.calls)
    assert (out is not None)==accepted
    if accepted:assert out['pt']==text
    return len(tape.calls)
