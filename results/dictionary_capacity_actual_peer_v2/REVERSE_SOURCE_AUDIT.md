# Read-only reverse-direction source audit

## Inputs inspected

This audit read only the frozen peer v2 driver, root `screen.py`, and saved result/comparison artifacts. It did not access the actual input again.

- Peer v2 driver SHA256: `13bd8d78b92900174563e1cfac3e3d3282cea2822a8f2c4fcf149f29d2d527fb`
- Root `screen.py` SHA256: `a85e16f7126b9ed9673e1e68394f7ef6131ecce47b8e4b2c0718d842b3da05a4`
- Frozen peer result SHA256: `db57e0555f9c2fe1fc33fb5ed3488b2053c0e0d910e3b8347e0488cfa02fea1b`

## Exact cause

The reverse menu means different operations in the two drivers.

Peer v2 sets `reverse = list(reversed(EXPECTED_NAMES))` and then calls `curve(bodymap, order, h)`. `curve` computes `seen.update(body[:t])` for each body. This changes only the iteration order of the bodies; every body retains its original orientation. Since `seen` is a set union, the body iteration order cannot change `U(t)`. The peer's reported reverse curves therefore repeat its forward curves (minimum 43 at h=0, 42 at h=1).

Root `screen.py` line 84 instead constructs `bodies=[body if direction=='forward' else body[::-1] for _,body in rows]`. It retains body order and reverses the values within each body. Its reverse curves consequently can differ from forward. The root result reports minima 57 (h=0) and 56 (h=1), maximizing depths 21, 22, and 23. The saved pointwise comparison confirms forward curves agree at all 136 depths for both h values, while reverse curves do not.

The source identifies a direction-setup mismatch. The peer did not reverse each body's sequence. No shared-iterator mutation is present in either direction setup.

## Exact v3 proposal, pending authorization

Use a fresh source and result directory, retain the same actual input and digest validation, body names/order/length checks, h values, depth range, formula, matching check, and witness fields. Define the directions as:

- `forward`: each body is used in its stored order.
- `reverse`: each body is individually replaced with `list(reversed(body))`; body ordering remains east1 through west4.

Then calculate earliest depths, all U(t) points, minimizers, matching minima, and witnesses from those direction-specific bodies. Do not reverse the list of body names. Before any actual execution, add synthetic asymmetric controls and freeze the complete v3 source/menu.

Suggested synthetic control bodies: `[(A,A),(B,A)]`. Forward has U(1..2) = `[2,2]` and h=0 required-m curve `[2,1]`, giving m=2. Reversing each body yields `[(A,A),(A,B)]`, U(1..2) = `[1,2]`, required-m `[1,1]`, giving m=1. Reversing only the body list leaves the forward curve unchanged. This makes the intended direction operation observable before any actual rerun.

No v3 source was created and no actual rerun was performed in this audit.
