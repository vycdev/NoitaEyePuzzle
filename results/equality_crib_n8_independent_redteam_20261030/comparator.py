"""Compare producer count metadata to independently sealed outputs."""
def compare(ours,producer):
 assert ours['status'] in ('EXHAUSTED','TIMEOUT','CAP')
 assert producer['status'] in ('EXHAUSTED','TIMEOUT','CAP')
 assert ours['count']>=0 and producer['count']>=0
 if ours['status']==producer['status']=='EXHAUSTED':return 'MATCH' if ours['count']==producer['count'] else 'MISMATCH'
 if ours['status']=='EXHAUSTED' and ours['count']<producer['count']:return 'MISMATCH'
 if producer['status']=='EXHAUSTED' and producer['count']<ours['count']:return 'MISMATCH'
 return 'INCOMPLETE'
if __name__=='__main__':
 assert compare({'status':'EXHAUSTED','count':2},{'status':'EXHAUSTED','count':2})=='MATCH'
 assert compare({'status':'EXHAUSTED','count':2},{'status':'EXHAUSTED','count':3})=='MISMATCH'
 assert compare({'status':'TIMEOUT','count':0},{'status':'EXHAUSTED','count':0})=='INCOMPLETE'
 assert compare({'status':'CAP','count':3},{'status':'EXHAUSTED','count':2})=='MISMATCH'
