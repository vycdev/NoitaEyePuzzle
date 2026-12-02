"""Convert a public YouTube json3 caption track to plain timestamped lines (no audio, no account)."""
import json, sys
src, dst = sys.argv[1], sys.argv[2]
data = json.load(open(src, encoding='utf-8'))
rows, last = [], None
for ev in data.get('events', []):
    text = ''.join(s.get('utf8', '') for s in ev.get('segs', [])).replace('\n', ' ').strip()
    if not text or text == last:
        continue
    last = text
    ms = ev.get('tStartMs', 0)
    rows.append((ms / 1000.0, text))
with open(dst, 'w', encoding='utf-8', newline='\n') as fh:
    for s, t in rows:
        fh.write(f'{int(s//60):02d}:{s%60:05.2f} {t}\n')
print(len(rows), 'lines;', rows[0][0] if rows else None, '->', rows[-1][0] if rows else None)
