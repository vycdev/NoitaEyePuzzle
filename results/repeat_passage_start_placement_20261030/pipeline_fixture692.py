def h(a,b,length=1):return dict(i=0,j=1,start=a,end=a+length,other_start=b,other_end=b+length,length=length)
def fixture(t,arm,x=10,wide=False,empty=False,flag=True):
 book=dict(id=(t%3)+1,language=('en' if t%2==0 else 'fi'),start=t)
 p=dict(id=arm,trial=t,language=book['language'],book=book,H=[] if empty else [h(x-2 if wide else x,x+2 if wide else x)])
 r=dict(id=arm,trial=t,language=book['language'],book=book,passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,lag_counts=[1]*32+[0]*32,opportunities=[36]*64,group_corner=flag)
 # 32 hits is outside the corner. Use 2 in each bin; first bin <=6, next >=8.
 r['lag_counts']=[1]*4+[2]*28+[0]*32
 if not flag:r['passages']=0
 return p,r
