"""SHA-256 manifest of W729 eye certificates (as written on Windows with CRLF, and LF-normalised), plus LF copies
of certificates under 250 KB for publishing."""
import hashlib, json, os
out = []
os.makedirs('pubcerts', exist_ok=True)
for fn in sorted(os.listdir('certs')):
    raw = open(os.path.join('certs', fn), 'rb').read()
    lf = raw.replace(b'\r\n', b'\n')
    e = dict(file=fn, bytes_crlf=len(raw), sha256_crlf=hashlib.sha256(raw).hexdigest(), bytes_lf=len(lf),
             sha256_lf=hashlib.sha256(lf).hexdigest(), lines=lf.count(b'\n'), published=len(lf) < 250000)
    if e['published']:
        open(os.path.join('pubcerts', fn), 'wb').write(lf)
    out.append(e)
json.dump(out, open('out/certs_manifest5.json', 'w'), indent=1)
print(sum(e['bytes_lf'] for e in out if e['published']), [e['file'] for e in out if e['published']])
