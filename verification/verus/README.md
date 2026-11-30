# Verus check for interior stencil indexing

For each one-dimensional grid of signed 32-bit samples, `interior_neighbors` returns one pair per interior point in order. For an input of length `n`, the output length is `max(0, n − 2)`. Output pair `k` contains input samples `k` and `k + 2`. The proof covers both reads, the arithmetic on the unsigned loop index and termination. The empty grid and the one- and two-sample grids return an empty vector. Three samples give one pair.

The example is an isolated Rust implementation. The existing Python Burgers solver uses periodic boundaries and has its own convergence checks. This proof makes no claim about that solver, floating-point arithmetic, physical measurements, or the availability of memory for allocation.

## Reproduce

Download [Verus release 0.2026.11.29.f823b28](https://github.com/verus-lang/verus/releases/tag/release%2F0.2026.11.29.f823b28), check the archive against its release digest, and install Rust 1.100.0 using rustup for the release's host target. On x86-64 Linux, the release ZIP has SHA-256 `1cb9ec46bb68674a46697f1abb50b2471eda7bd91604cc5fca616821678acb16`. On x86-64 Windows it has SHA-256 `40e564b0cb5d2407185a1f0a8c5598734ca2c13878284b53b055fe9cc13002e4`.

From this directory, supply the path to the extracted binary.

```sh
python check.py /path/to/verus-x86-linux/verus
```

The checker compiles the original program and executes five assertions over empty, short, minimum-interior and longer grids. It verifies that two separate edits fail. Including the last endpoint in the loop breaks the right-neighbor bound. Reading the center sample in place of the right neighbor preserves indexing safety but violates the promised output values. The edits live in a temporary directory. A successful invocation emits JSON with the verifier version, source digest, runtime result and failure diagnostics.

## References

The loop uses an invariant that still holds after the final iteration. The quantified clause links the accumulated result to its input positions. The following sources illustrate those proof patterns.

- [Verus Guide, loops and invariants](https://verus-lang.github.io/verus/guide/while.html)
- [Verus vector examples at the verifier revision](https://github.com/verus-lang/verus/blob/f823b28ad5034dfc7cd88674241558cf543682e0/examples/vectors.rs)
- [HumanEval/5, sequence accumulation with an indexed invariant](https://github.com/secure-foundations/human-eval-verus/blob/b5af3fe052d4b6b492f660de886bb64b82e27943/tasks/human_eval_005.rs)
