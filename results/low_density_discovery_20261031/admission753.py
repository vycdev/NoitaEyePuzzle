"""Actual production method admission, shared with serialized controls."""
def admit(method,mode,ledger):
 if method!='baseline' and mode not in ['bench','build','sample']:assert ledger[method]=='PASS'
 return True
