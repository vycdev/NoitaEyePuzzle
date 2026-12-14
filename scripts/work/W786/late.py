"""Fixed clocks with direct opening information dropped."""
import json
import signal
import time
import model as m
from screen import Meter, timeout, packets, run

if __name__ == '__main__':
    signal.signal(signal.SIGPROF, timeout)
    before = time.process_time()
    meters = Meter(), Meter()
    summary = {}
    for name, wires, decks in packets(*m.inputs()):
        counts, cells = run(name, wires, decks, meters, ['group', 'middle', 'balanced'], True)
        summary[name] = counts
        print(name, counts, [x.cpu for x in meters], flush=True)
        if name == 'eyes':
            (m.OUT/'late_cells.json').write_text(json.dumps(cells, separators=(',',':'))+'\n')
        (m.OUT/'late.json').write_text(json.dumps(dict(packets=summary, solver_cpu=[x.cpu for x in meters],
                                                   cpu=time.process_time()-before), indent=1)+'\n')
