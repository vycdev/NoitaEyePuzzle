"""Two traversals over the unrolled PM stream. Index d is d calls before the deal."""
from model import P,M,LIMIT,rewind,holds


class Invert:
    """Inverse images of finish intervals by two shortest suffixes."""
    def __init__(self,end,w=82,p=P,mult=M):
        self.x = [end]
        self.w,self.p,self.inv = w,p,pow(mult,-1,p)
        self.memo = {}
        self.max_scan = self.queries = 0

    def threshold(self,t,n,r,h,need):
        key = (t,n,r,h,need)
        if key in self.memo:
            return self.memo[key]
        p,x = self.p,self.x
        marked = bytearray(n)
        if h is not None:
            marked[h] = 1
        for u in range(t,t+min(LIMIT,p-1)):
            if len(x)<=u:
                for _ in range(u-len(x)+1):
                    x.append(x[-1]*self.inv%p)
            j = ((n-r)*x[u]+r*(p//2))//p
            if not marked[j]:
                marked[j] = 1
                need -= 1
                if not need:
                    self.memo[key] = u+1
                    self.max_scan = max(self.max_scan,u+1-t)
                    return u+1
        if p-1<=LIMIT:
            return None
        raise TimeoutError('suffix cap')

    def step(self,lo,hi,r,f,h):
        self.queries += 1
        n = self.w+int(h is not None)
        left = self.threshold(lo,n,r,h,self.w-f)
        if left is None:
            return None
        stop = self.threshold(hi+1,n,r,h,self.w-f)
        assert left<=stop
        if left==stop:
            return None
        return left,stop-1

    def trace(self,cell):
        a,k,policy,r,f,m,s = cell
        lo = hi = m-1+s
        layers = []
        for h in reversed(holds(k,policy,self.w)):
            pair = self.step(lo,hi,r,f,h)
            if pair is None:
                break
            lo,hi = pair
            layers.append(pair)
        return layers


class Sliding:
    """Move a chronological first-completion window one earlier start at a time."""
    def __init__(self,end,w=82,p=P,mult=M):
        self.x = [end]
        self.p,self.w,self.mult = p,w,mult
        self.labels = {}
        self.memo = {}
        self.max_scan = self.queries = 0

    def grow(self,seq,n,r,i):
        # Extend only up to the requested point. Different recurrence and rounding.
        p = self.p
        while len(self.x)<=i:
            t = self.x[-1]
            self.x.append(rewind(t) if p==P else t*pow(self.mult,-1,p)%p)
        while len(seq)<=i:
            q,rem = divmod((n-r)*self.x[len(seq)],p)
            seq.append(q+int(r and rem*2>=p))

    def slide(self,lo,hi,r,f,h):
        n = self.w+(h is not None)
        labels = self.labels.setdefault((n,r),bytearray())
        freq = [0]*n
        need = self.w-f
        finish = lo
        first = None
        for j in range(lo,hi+min(self.p-1,LIMIT)+1):
            if j>=len(labels):
                self.grow(labels,n,r,j)
            b = labels[j]
            if b!=h:
                need -= freq[b]==0
                freq[b] += 1
            if need>0:
                if j-lo+1==min(self.p-1,LIMIT):
                    if self.p-1<=LIMIT:
                        return None
                    raise TimeoutError('initial window cap')
                continue
            # Add the older draw, slide out the newest until one removal
            # would lose coverage. finish is now the true first completion.
            while finish<=hi:
                b = labels[finish]
                if b!=h:
                    if freq[b]==1 and need==0:
                        break
                    freq[b] -= 1
                    need += freq[b]==0
                finish += 1
            if finish>hi:
                return None if first is None else (first,j)
            if j-finish+1>LIMIT:
                raise TimeoutError('sliding window cap')
            self.max_scan = max(self.max_scan,j-finish+1)
            if first is None:
                first = j+1
        raise TimeoutError('upper boundary cap')

    def trace(self,cell):
        a,k,policy,r,f,m,s = cell
        lo = hi = len(range(m,1-s,-1))
        layers = []
        for j in range(k-1,-1,-1):
            h = {'zero':0,'top':self.w,'row':j,'reflected':self.w-j,'plain':None}[policy]
            key = lo,hi,r,f,h
            self.queries += 1
            if key not in self.memo:
                self.memo[key] = self.slide(*key)
            v = self.memo[key]
            if v is None:
                break
            layers.append(v)
            lo,hi = v
        return layers
