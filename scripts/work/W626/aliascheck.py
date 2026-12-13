from alias import *
check=CDLL(str(TMP/'aliascheck.dylib'))

def replay_alias(w,y,s,sep):
    out=(c_longlong*2)()
    v=check.audit(len(w),arr(list(map(len,w))),arr(codes(''.join(w))),len(y),arr(y),s,sep,out)
    return [v,*out]
if __name__=='__main__':
    main('aliascheck',replay_alias)
