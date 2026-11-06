# BANKFIRST branching preserves the puzzle model

A legal 964 reader tuple determines X as its first fourteen physically sorted reader sites and Y as its first thirteen physically sorted non-reader sites. Thus, for any site and either role, every legal key has exactly one of the two membership outcomes. The positive child adds the site to the existing forced-role mask; the negative child removes the site from that role's allowed mask. The bank DP tests exactly these same sorted-reader/non-reader roles in its take/skip transitions. Both children together cover the parent and are disjoint; no action, output, plaintext, transport or affine-deck constraint changes.

Allowed-role masks are initialized to all 83 sites. They affect no root solution. Forced/allowed masks are trailed, and undo restores them and enqueues the bank DP before its role supports are reused. Naming, reader and action branches enumerate their existing domains; the different priority changes no domain's union. Complete leaves retain the existing legal matching completion and physical nine-body replay.

This is a model-preservation argument for the order change, not a proof of runtime completeness at a cap. The 96 independent constrained-bank support cases (72 nonempty, 24 empty) and 48 exhaustive exact-matching cases test the implementation. The four reduced latent class sets test the inherited formulation; they do not claim that the fixed-size native implementation itself enumerates the reduced model. Both full-size supplied-key witnesses survive and all four sensitive faults are caught.

The frozen source, binary, build and controls are authenticated by BANKFIRST1092.json. No post-pilot model change is made.
