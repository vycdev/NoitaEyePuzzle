# Editorial closeout after the scientific seal

The frozen scientific driver reproduces all source, packet, model, audit and
cell-table results. The final notes additionally contain a short interpretation,
priority/protocol-hash details and split Tier1 handoff rows, added after the closed
output seal without changing any frozen scientific module or numeric result.
To reproduce these final editorial additions after the main regeneration command:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/copy_graph_source_transfer_20261029/closeout241.py
```

Run this once on the just-rendered report. It refuses duplicate insertion and
checks both scientific seals first. Its CLOSEOUT.json pins the final report,
pending rows, protocol/freeze/results and completed research clock. Git handoff
checks use a separate receipt so the sealed research clock remains unchanged.

The actual own-worker nice+10 requests were denied by the sandbox. The entire
production/validation pipeline ran serially at inherited priority. No helper
process remains: all numerical subprocesses returned successfully.
