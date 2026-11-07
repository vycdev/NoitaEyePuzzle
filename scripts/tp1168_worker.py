"""Native puzzle worker; exec retains the monitored own-child PID."""
from tp1168_common import *
if __name__=='__main__':
    engine,ip,op=sys.argv[1:]
    if engine=='NULL':
        from tp1168_source import null_api
        p=read(ip);ct,cert=null_api()['null904'](p['parent'],p['seed'],p.get('pairs',[]))
        write(op,dict(status='PASS' if ct is not None else 'BLOCKED',ciphertext=ct,certificate=cert,keys=[],reason='STRICT_PARENT_NULL'));sys.exit(0)
    binary=G/'native' if engine=='TCPATH' else ROOT/'generated/tc2_1165/e1'
    assert engine in ('TCPATH','E1')
    os.execv(str(binary),[str(binary),ip,op])
