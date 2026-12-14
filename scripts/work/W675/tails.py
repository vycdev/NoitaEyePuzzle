"""Generate the actual 81-draw tail shuffles for the rank GAK test."""
import replay as r
import screen as s
from timing import generate

def tails(audit):
    if audit:
        for sched,state in r.schedules():
            yield sched,0,[bytes([0]+r.shuffled(state(i,i*81),r.X[1:])) for i in range(83)],[]
    else:
        for sched in s.SCHEDULES:
            yield sched,0,[b'\0'+row for row in s.rows(sched,[s.I[1:]]*83)],[]

if __name__=='__main__':
    generate('tails',tails)
