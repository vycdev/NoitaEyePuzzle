# Revision 2 audit runner attempt

The frozen revision 2 runner stopped before compiling the native checker because its status assertion expected the original STARTED status instead of `FROZEN_BEFORE_REVISION_02_AUDIT_RUN`. No compiler or checker execution occurred, and no audit result was written. The source and STARTED pins remain preserved; revision 3 changes the runner status check and output filename only.
