"""Independent integer constructions for every public clock table."""
from m107_1211_clock import *

def main():
 prime=[True]*289;prime[0]=prime[1]=False
 for p in range(2,18):
  if prime[p]:
   for j in range(p*p,289,p):prime[j]=False
 pc=list(itertools.accumulate(map(int,prime)));f=[1,2,3,5,8,13,21,34,55,89,144,233];tri={sum(a*3**i for i,a in enumerate(t)):sum(t)for t in itertools.product(range(3),repeat=6)};lattice=[sum(i*i+j*j<=z for i in range(18)for j in range(18))for z in range(289)]
 def weight(z):
  # Exhaustive nonadjacent Fibonacci digit representations, not greedy.
  for mask in range(1<<len(f)):
   if mask&(mask<<1):continue
   if sum(v for i,v in enumerate(f)if mask>>i&1)==z:return mask.bit_count()
  raise AssertionError(z)
 fw={z:weight(z)for z in range(289)}
 def gray(z):
  b=list(map(int,bin(z)[2:]));g=[b[0]]+[b[i-1]^b[i]for i in range(1,len(b))];return sum(v*2**i for i,v in enumerate(g[::-1]))
 rows=[]
 for d in designs():
  name=d['name'];checks=0
  for n in range(-32,257):
   z=n+32
   if name=='PRIME_BEAT':v=n+pc[z]-pc[32]
   elif name=='SQUARE_BEAT':v=n+sum(i*i<=z for i in range(1,18))-sum(i*i<=32 for i in range(1,18))
   elif name=='FIBONACCI_BEAT':v=n+sum(q<=z for q in f)-sum(q<=32 for q in f)
   elif name=='TERNARY_FOLD':v=n+tri[z]-tri[32]
   elif name=='GRAY_FOLD':v=n+gray(z)%7-gray(32)%7
   elif name=='BINARY_RUN':v=n+(gray(z).bit_count()-1 if z else 0)-(gray(32).bit_count()-1)
   elif name=='ZECKENDORF_BEAT':v=n+fw[z]-fw[32]
   elif name=='LATTICE_DISK':v=n+lattice[z]-lattice[32]
   elif name=='STAIR7':v=n+math.floor(n/7)
   elif name=='STAIR11':v=n+math.floor(n/11)
   elif name=='TWO_RATE':v=n+math.floor(n/5)+math.floor(n/17)
   elif name=='QUADRATIC_STAIR':v=pow(n,2)+math.floor(n/7)
   elif name=='CUBIC_STAIR':v=pow(n,3)+math.floor(n/11)
   elif name=='TRIANGULAR_STAIR':q=math.floor(n/7);v=n+(sum(range(q+1))if q>=0 else sum(range(-q)))
   else:raise AssertionError(name)
   assert v==d['warp_table'][n+32],(name,n,v,d['warp_table'][n+32]);checks+=1
  rows.append(dict(name=name,checked_integer_coordinates=checks,pass_all=True))
 dump('WARP_COORDINATE_AUDIT1211',dict(utc=utc(),status='PASS',rows=rows,independent_constructions='Sieve; enumerated square thresholds; explicit Fibonacci thresholds; all6trit vectors; binary Gray-string construction; Gray bit-count identity for runs; exhaustive nonadjacent Fibonacci representations; enumerated quarter-disk pairs; literal floor/powers/sums.'))
if __name__=='__main__':main()
