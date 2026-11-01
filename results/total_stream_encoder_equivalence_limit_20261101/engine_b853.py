"""B: independent zipper tape and candidate-enumerating inverse."""
class Zipper:
    def __init__(self,m):
        self.left=[];self.right=[];self.bit=0;self.position=0
        self.control=m['start'];self.stopped=self.control<0;self.last=0
    def tick(self,table):
        if self.stopped:return
        instruction=table[self.control][self.bit]
        self.bit=instruction[0]
        if instruction[1]>0:
            self.left.append(self.bit);self.bit=self.right.pop() if self.right else 0;self.position+=1
        else:
            self.right.append(self.bit);self.bit=self.left.pop() if self.left else 0;self.position-=1
        self.control=instruction[2];self.stopped=self.control<0
    def state(self):
        cells=[]
        for offset,value in enumerate(reversed(self.left),1):
            if value:cells.append([self.position-offset,value])
        if self.bit:cells.append([self.position,self.bit])
        for offset,value in enumerate(reversed(self.right),1):
            if value:cells.append([self.position+offset,value])
        return dict(q=self.control,h=self.position,l=self.stopped,p=self.last,t=sorted(cells))

def forward(source,description,A,N,mode='law',base=False):
    z=Zipper(description); result=[]; states=[z.state()]
    for symbol in source:
        if not base:z.tick(description['table'])
        transformed=symbol
        if not base and z.stopped and symbol in (0,1):transformed=symbol^1
        z.last=(z.last+transformed+1)%N
        result.append(z.last);states.append(z.state())
    return result,states

def inverse(labels,description,A,N,mode='law',base=False):
    z=Zipper(description);result=[];possibilities=[];states=[z.state()]
    for label in labels:
        if not base:z.tick(description['table'])
        allowed=[]
        for source in range(A):
            transformed=(source^1) if not base and z.stopped and source<2 else source
            if (z.last+1+transformed)%N==label:allowed.append(source)
        result.append(allowed[0] if allowed else 0);possibilities.append(allowed)
        z.last=label;states.append(z.state())
    return result,possibilities,states

def classify(t):
    key=t['id']
    if t['start']<0: time=0;why='initial halt'
    elif key[0]=='T':
        time=1 if t['table'][0][0][2]<0 else None;why='blank halt' if time else 'fresh blanks'
    else:
        times=[('H2',2,'two-step chain'),('H4',4,'four-step chain'),('PERIOD2',None,'two-step cycle'),('DRIFT2',None,'right drift')]
        time,why=next((time,why) for name,time,why in times if key==name)
    return dict(verdict=('EQUIVALENT' if time is None else 'DIFFERENT'),halt=time,proof=why)

def observe(row,m):
    decision=classify(m['machine']); when=decision['halt']; normal=[];changed=[];ls=[]
    prev=[0,0]
    for index,symbol in enumerate(row['canonical']):
        stopped=when is not None and index+1>=max(when,1)
        target=symbol^1 if stopped and symbol<=1 else symbol
        prev=[(prev[0]+symbol+1)%m['N'],(prev[1]+target+1)%m['N']]
        normal.append(prev[0]);changed.append(prev[1]);ls.append(stopped)
    return normal,changed,ls,decision
