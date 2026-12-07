import hashlib, http.cookiejar, json, re, sys, time, urllib.request, urllib.parse
UA="puzzle-research-reader/1.0 (single-article reading; contact none)"
cj=http.cookiejar.CookieJar()
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders=[('User-Agent',UA)]
url=sys.argv[1]; out=sys.argv[2]
body=op.open(url,timeout=90).read()
if body[:4]==b'%PDF':
    open(out,'wb').write(body); print('pdf direct', len(body)); sys.exit(0)
h=body.decode('utf-8','replace')
m=re.search(r'<script id="anubis_challenge" type="application/json">(.*?)</script>',h,re.S)
if not m: open(out,'wb').write(body); print('no challenge'); sys.exit(1)
ch=json.loads(m.group(1))
c=ch['challenge']; diff=ch['rules']['difficulty']; rd=c['randomData']; meth=c['method']
print('challenge', c['id'], 'diff', diff, 'method', meth)
nonce=0; t0=time.time()
while True:
    d=hashlib.sha256((rd+str(nonce)).encode()).hexdigest()
    if d.startswith('0'*diff): break
    nonce+=1
print('nonce',nonce,'hash',d,'%.1fs'%(time.time()-t0))
q=urllib.parse.urlencode({'id':c['id'],'response':d,'nonce':nonce,'redir':'/','elapsedTime':int((time.time()-t0)*1000)})
u=urllib.parse.urlparse(url).scheme+'://'+urllib.parse.urlparse(url).netloc+'/.within.website/x/cmd/anubis/api/pass-challenge?'+q
r=op.open(u,timeout=90)
print('pass status',r.status)
body=op.open(url,timeout=120).read()
open(out,'wb').write(body)
print('got', len(body), body[:4])
