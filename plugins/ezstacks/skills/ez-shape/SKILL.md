---
name: ez-shape
description: Settle the shape before writing logic. Write the call sites first, then the types and signatures, then where the code lives, and keep it the smallest shape that fits. Use for /ez-shape, "design this", before adding a public API, crossing a module boundary, or changing a signature other code calls.
---

# ez-shape

Code locks in its shape fast, and a wrong shape costs more than wrong logic. Sketch the shape, check it against the ladder, then build into it.

## Steps

1. **Callers first.** Write 2–3 real call sites the way the code will actually be used, in the project's language. If the call site reads badly, the design is wrong. Fix it here, while it costs one line.
2. **Types and signatures.** Write only the types and function signatures those call sites need. Make illegal states unrepresentable where it is cheap (a union instead of two booleans). Parse untrusted data at the boundary, then trust internal types.
3. **Placement.** Name the file or module each piece lives in. Prefer an existing module over a new one. One caller means no new layer: inline it.
4. **Ladder check.** For each new piece, ask whether it already exists here, in the stdlib, or natively. Delete what does.
5. **Show the sketch.** At most about 30 lines: call sites, signatures, placement. State the one decision most likely to be wrong.
6. **Build into it.** Fill in the bodies. If the implementation fights the shape (casts, special cases, a flag argument), stop and reshape. Don't force the code through.

## Smells that mean reshape

- An interface or abstract class with one implementation.
- A config option for a value that never changes.
- A boolean parameter that switches between two behaviors.
- A wrapper whose only job is to forward the call.
- Data passed through three layers that don't use it.
