"""Sharp length bound and tight examples."""
import time
import json
from selection import construct, permitted, replay_selection
from screen import OUT, menu, token


def run():
    start=time.monotonic()
    report={}
    for key,pair in menu():
        d=3+int(key[-3])
        fragment=[]
        for word,k in pair:
            fragment.append([token(word)[k+h] for h in (-d,0,d)])
        assert sorted(fragment)==sorted([[('I',False)]*3,
                                         [('A',False),('I',False),('E',False)]])
        a=max(h for word,h in pair)
        b=max(len(word)-h-1 for word,h in pair)
        positives=[]
        for left in range(a+1):
            for right in range(b+1):
                n=left+right+1
                sig=list(range(n))
                possible=permitted(pair,left,sig)[0]
                assert possible==replay_selection(pair,right,sig)[0]
                assert possible==(left<d and right<d)
                if possible:
                    construct(pair,left,n)
                    positives.append([n,left,right])
        assert max(positives)==[2*d-1,d-1,d-1]
        report[key]=dict(margins=(a+1)*(b+1),possible=positives,impossible_from=2*d)
    report['seconds']=time.monotonic()-start
    print(report)
    (OUT/'certificate.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    run()
