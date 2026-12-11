"""Submit exactly one ticket to the byte-identical frozen W438 solver."""
from datetime import datetime
import hashlib
from pathlib import Path
import sys
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, pin, read, verify, write
import solve
from frame import frame_controls, load_panels
from verify_build import GATE, RESULTS, WORK, utc

TICKET = hashlib.sha256(b'W451/20261211/Eye').hexdigest()[:16]
FOLDER = WORK / 'tickets' / TICKET
DEADLINE = '2026-12-11T22:10:03Z'


def main():
    environment(WORK / 'tmp')
    preflight_path = RESULTS / 'preflight.json'
    preflight = read(preflight_path)
    for spec in (*preflight['gate']['anchored_receipts'], *preflight['gate']['verified'],
                 *preflight['runtime']):
        verify(spec)
    assert sys.executable == preflight['launcher']
    controls = read(RESULTS / 'controls.json')
    assert controls['passed']
    verify(controls['audit_code'])
    assert not FOLDER.exists()
    assert frame_controls() == 5
    started_utc = utc()
    seconds = (datetime.fromisoformat(DEADLINE) - datetime.fromisoformat(started_utc)).total_seconds()
    assert seconds >= 900
    end = awake() + seconds

    entries = read(GATE / 'menu.json')['entries']
    glyphs, _, framing = load_panels()
    folder = FOLDER
    folder.mkdir(parents=True, exist_ok=False)
    packet = folder / 'packet.json'
    write(packet, dict(ticket=TICKET, glyphs=glyphs, masks=[entry['mask'] for entry in entries]))
    write(RESULTS / 'admission.json',
          dict(utc=utc(), preflight=pin(preflight_path), controls=pin(RESULTS / 'controls.json'),
               launcher=pin(Path(__file__)), framing_code=pin(ROOT / 'scripts/work/W451/frame.py'),
               solver=pin(Path(solve.__file__)), packet=pin(packet), eye_tickets=1,
               deadline_utc=DEADLINE, **framing))
    print(utc(), 'submitted', TICKET, flush=True)

    try:
        # WORK is referenced by the parent only, to locate the pinned repair and naming binaries.
        with patch.object(solve, 'WORK', WORK):
            solve.solve(folder, end)
    finally:
        files = [pin(p) for p in sorted(folder.rglob('*')) if p.is_file()]
        write(RESULTS / 'seal.json', dict(utc=utc(), ticket=TICKET,
                                          admission=pin(RESULTS / 'admission.json'), files=files))


if __name__ == '__main__':
    main()
