"""SHA-256/size manifest of every kept certificate; copy those up to 230 KB for publishing."""
import hashlib, json, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
st = {}
for fn in ('out/eyes_primary_27.json', 'out/eyes_secondary_27.json', 'out/eyes_followup_27.json'):
    if os.path.exists(fn):
        for r in json.load(open(fn)):
            st[(os.path.basename(fn).split('_')[1], r['idx'])] = r
man = []
os.makedirs('pub_certs', exist_ok=True)
for d, run in (('certs', 'gated'), ('certs_f2', 'followup')):
    for f in sorted(os.listdir(d)):
        p = os.path.join(d, f); b = open(p, 'rb').read(); idx = int(f[3:6])
        r = st.get(('followup', idx)) if run == 'followup' else (st.get(('primary', idx)) or st.get(('secondary', idx)))
        e = dict(run=run, row=idx, file=f, bytes=len(b), sha256=hashlib.sha256(b).hexdigest(),
                 verify=r.get('verify') if r else None, nodes=r.get('nodes') if r else None)
        if len(b) <= 230000 and e['verify'] == 'verified':
            q = os.path.join('pub_certs', ('f2_' if run == 'followup' else '') + f)
            shutil.copyfile(p, q); e['published'] = os.path.basename(q)
        man.append(e)
json.dump(man, open('out/certs_manifest.json', 'w'), indent=0)
print(len(man), sum(1 for e in man if 'published' in e), sum(e['bytes'] for e in man if 'published' in e))
