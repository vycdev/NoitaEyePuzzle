print('782_DELIVERY_REPORT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
def run():
 import close782 as C,delivery782 as D
 C.report();D.append_report();D.manifest()
