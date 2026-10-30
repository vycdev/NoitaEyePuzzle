"""Shared four-state catalogue finalizer; UNKNOWN is never empty."""
def classify(done,agreement,classes):
 if not done:return 'INCOMPLETE'
 if not agreement:return 'DISCREPANCY'
 return 'COMPLETE_EMPTY' if classes==0 else 'COMPLETE_POSITIVE'
