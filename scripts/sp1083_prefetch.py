"""Fetch frozen public source pools only; does not generate plants or run solvers."""
from sp1083_source import *
def main():
 clock('public_source_prefetch_before');order=[('A27','C82_A27_pilot')]+[(k,m+'_'+k+'_'+co)for k in ['FI29','EN32']for m in ['CYL7','MATRIX9','P']for co in ['pilot','gate']];write(R/'SOURCE_ALLOCATION_ORDER1083.json',dict(before_remaining_cohort_plants=True,order=order,rule='Sequential firsteligibleunusedbook from disjoint frozen pools. Network/source metadata only during unknown searches. No recovery outcome enters this order.'));checkpoint('freeze remaining public source allocation order')
 for kind,t in order:sources(kind,t)
 clock('public_source_prefetch_complete');checkpoint('cache reserved public prose for both alphabets')
if __name__=='__main__':main()
