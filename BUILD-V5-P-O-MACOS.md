# Wormix V5 P/O build

This branch pins the V5 FWS whose SHA-256 is
`11bdce8d7a0c63330f2ef354efa6da9d3d698cde8dcf0ce178c58e9acb808b4d`.
It was compiled from the latest inspected branch snapshot,
`experiment/native-groundbreaker-single-shot-terrain` at
`2a1722eba4f0c6d9764139d574c744b9d7827235`.

The Actions workflow adds the O opponent-backpack overlay and P turn-order
overlay, verifies that non-DoABC SWF tags remain byte-identical, creates FWS
and CWS outputs, compiles the macOS SwiftUI launcher and publishes both as
workflow artifacts.

The verified P implementation depends on the v12 O/Q overlay. Consequently,
Q retains the native weapon menu during the local turn and shows the captured
local backpack read-only during an opponent turn.

Static verification does not establish correct behavior in a live AIR battle.
The separate lifecycle guard could not be applied because the latest V5 bag
lifecycle bytecode differs from its verified baseline. Close O before a turn
transition until that path has been tested. The launcher is ad-hoc signed and
is not Apple-notarized.
