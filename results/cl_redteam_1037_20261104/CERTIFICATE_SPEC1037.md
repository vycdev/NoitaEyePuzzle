# Explicit CL coordinates for the 1011 certificate checker

The checker in tq1011_certificate.py fixes M61_A4 primitives. Its construction,
certificate and pass/fail functions are reused unchanged, while an explicit
adapter supplies CL readers, destinations, identity initial-site chart and the
legal domain of all four CL keyword entries. No original M61 action is used.
This adapter is tested before fresh gate plants are generated.

Let M_a map old physical sites to destinations after emitting letter a, with
reader r_a=3a. For common initial letter a in all nine reset bodies, choose b
such that M_a(r_a)=M_b(r_b). Put q'=M_b^{-1} M_a q and change just the common
first letter of each body from a to b. Both initial namings are permutations.
The first emitted label is equal because q'^{-1}(r_b)=q^{-1}(r_a). Immediately
after that emission every physical card has the same position, since
M_b q'=M_a q. Induction gives identical remaining ciphertext in every reset
body under the unchanged remaining plaintext and keyword.

The 1011 checker verifies the complete legal keys, both exact re-encryptions,
the nine common leading differences, coincident post-read sites, this entire
post-first deck identity and the constructed decode. Its original exact-text
branch remains the trivial plaintext equivalence class. Other residual shapes
receive no certificate. Exposed controls use 540 characters and nine changes,
so 531/540=98.333%; all are cross-encrypted with the permitted 992 oracle.
The full task gate has 1,027 characters and the same owner >=98% rule.
