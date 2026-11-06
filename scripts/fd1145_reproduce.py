"""Offline scientific replay after the original administrative clock expires.

No new source/key settings, no Git operations and no original Eye import.
Exact public source/training bytes and owned generated packets are required;
see GENERATED_MANIFEST1145 for hashes, IDs and URLs. Only administrative
callbacks are suppressed; the original historical clock is not rewritten.
"""
import fd1145_replay as replay
if __name__=='__main__':
 replay.clock=lambda *args,**kwargs:None
 replay.checkpoint=lambda *args,**kwargs:None
 replay.run()
