"""Spend the unused W4 allowance on the same exact crib formula after the pilot closes."""
from collections import deque
from pathlib import Path
import sys
from time import process_time, sleep

from cc2123_chain import SHEET_CPU, JUDGE_CPU, repair, seeded_deck, try_read
from cc2123_common import OUT, ROOT, WORK, awake, begin, launch, pin, prepare, python_worker, read, reap, stamp, stop, verify, write
from cc2123_continue import board_proofs
from cc2123_opening import Census, Cutoff, make_case
from dr2012_model import CELLS, N, SPACE
from ft1578_runtime import interruptible


def worker(packet, directory, width, cap, end):
    case = read(packet)
    form = make_case(case['glyphs'], case['crib'], N, SPACE+1, width)
    census = Census(form, end, cap)
    begun = census.start
    used = 0.0
    status, witness, score = 'UNRESOLVED', None, None
    try:
        first = census.solve()
        if first is None:
            status = 'UNSAT'
        else:
            move = first[2]
            starter = seeded_deck(board_proofs(form)['cards'], case['ticket'], width)
            left = cap - (process_time() - begun) - .5
            if left >= JUDGE_CPU:
                short = repair(case,directory,'judge',starter,move,JUDGE_CPU,end)
                used += short['cpu_s']
                score = short['score']
                left = cap - (process_time() - begun) - used - .5
                if short['depth'] != CELLS and left > 61:
                    short = repair(case,directory,'repair',short['deck'],move,left-60,end)
                    used += short['cpu_s']
                    score = short['score']
                left = cap - (process_time() - begun) - used - .5
                witness, cost = try_read(case,directory,short,move,left,end)
                used += cost
            status = 'LEGAL_KEY' if witness else 'SAT_NO_FULL_KEY'
    except Cutoff:
        pass
    finally:
        census.close()
    write(directory/'receipt.json',dict(status=status, exact_S=score, width=width,
                                         cpu_s=round(process_time()-begun+used,6), witness=witness))


def continued_budget():
    previous = read(OUT/'STAGE2.json')
    w4 = previous['rows']['W4']
    if w4['legal_key'] or w4['status']=='PROVED_KEYLESS_AT_OPENING':
        return
    end = begin('W4_BUDGET',2400)
    p = read(OUT/'STAGE2_PACKETS.json')['jobs']['W4']['packet']
    packet = ROOT/verify(p)['path']
    spec = read(OUT/'STAGE2_SEAL.json')['receipts']['W4']['result']
    original = read(ROOT/verify(spec)['path'])
    pending = deque(int(width) for width,row in original['widths'].items() if row['status'] != 'UNSAT')
    previous_closed = set(map(int,original['widths'])) - set(pending)
    folder = WORK/'w4_budget'
    folder.mkdir(exist_ok=True)
    receipts, active, spent = {}, {}, w4['cpu_s']
    stamp('W4_BUDGET_PLAN',status='FROZEN',frozen_pilot_cpu_s=spent,ceiling_cpu_s=SHEET_CPU,
          widths=list(pending),rule='Equal remaining CPU per unresolved width. Use the same exact opening formula, short repair and independent S score on a new witness, then try full replay. The pilot output seal precedes this diagnostic.',
          input=p, frozen_model=pin(OUT/'CC2123_FREEZE.json'))
    try:
        while pending or active:
            while pending and len(active)<2 and awake()<end-2:
                reserved = sum(job[2] for job in active.values())
                cap = (SHEET_CPU-spent-reserved-3) / len(pending)
                if cap<2:
                    break
                width = pending.popleft()
                d = folder/str(width)
                d.mkdir(exist_ok=True)
                job = launch(python_worker('cc2123_w4.py',packet,d,width,cap,end),d,'worker')
                active[width] = job,d,cap
            if not active:
                break
            for width,(job,d,cap) in list(active.items()):
                usage = reap(job,end)
                if usage is None:
                    continue
                del active[width]
                path = d/'receipt.json'
                if usage['returncode'] and awake()<end:
                    raise RuntimeError(job[2].read_text()[-2000:])
                row = read(path) or dict(status='AWAKE_LIMIT',cpu_s=usage['cpu_s'],witness=None)
                row['cpu_s'] = max(row['cpu_s'],usage['cpu_s'])
                receipts[width] = row
                spent += row['cpu_s']
                print(width,row['status'],round(row['cpu_s'],3),flush=True)
            if active:
                sleep(.15)
    finally:
        for job,_,_ in active.values():
            stop(job)
    proved = previous_closed | {width for width,row in receipts.items() if row['status']=='UNSAT'}
    legal = any(row['witness'] for row in receipts.values())
    status = 'LEGAL_KEY' if legal else 'PROVED_KEYLESS_AT_OPENING' if len(proved)==9 else 'UNRESOLVED'
    stamp('W4_BUDGET',status=status,frozen_pilot_cpu_s=w4['cpu_s'],combined_cpu_s=round(spent,6),
          proved_sizes=sorted(proved),legal_key=legal,rows=receipts,unlaunched=list(pending))


if __name__ == '__main__':
    prepare()
    interruptible()
    if len(sys.argv)>1:
        p,d,w,c,e = sys.argv[1:]
        worker(Path(p),Path(d),int(w),float(c),float(e))
    else:
        continued_budget()
