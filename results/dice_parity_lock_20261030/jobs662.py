from common662 import *
ARMS=('DICE24','DP24','K0','R_6_3','LF4-TC6','QT_TC6_3','HARP83','LOCK18','DUET83','R_BATCH_SUM')
def trials(start,n):
    # Alternate languages, cycle books within each; preserve the frozen trial%9 book convention.
    cursors={'en':start,'fi':start};out=[]
    for i in range(n):
        lang=('en','fi')[i%2];t=cursors[lang]
        while (t%9<3)!=(lang=='en'):t+=1
        out.append(t);cursors[lang]=t+1
    assert len(set(out))==n
    return out

def jobs(start,n,arms,stage):
    out=[];ordinal={'en':0,'fi':0}
    for t in trials(start,n):
        lang='en' if t%9<3 else 'fi';i=ordinal[lang];ordinal[lang]+=1
        r=t%9;rot=(r+1)%3 if r<3 else 3+(r-3+1)%6
        for arm in arms:out.append(dict(id=arm,trial=t,source_trial=t-r+rot,replica=i%4,stage=stage,block=i*2+(lang=='fi')))
    return out
if __name__=='__main__':
    save(P/'REFERENCE_JOBS.json',jobs(662010000,64,ARMS,'reference'))
    save(P/'PILOT_JOBS.json',jobs(662020000,16,('DICE24','DP24','K0'),'pilot'))
    save(P/'MAIN_JOBS_1024.json',jobs(662100000,1024,('DICE24','DP24','K0'),'main'))
    save(P/'MAIN_JOBS_512.json',jobs(662100000,512,('DICE24','DP24','K0'),'main'))
