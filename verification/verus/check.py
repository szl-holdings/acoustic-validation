"""Compile, verify, execute, and challenge the interior-neighbor example."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

SOURCE = Path(__file__).with_name("interior_neighbors.rs")
VERSION = "0.2026.11.29.f823b28"


def run(args, cwd):
    result = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=120)
    return result.returncode, (result.stdout + result.stderr).strip()


def require(ok, detail):
    if not ok:
        raise RuntimeError(detail)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("verifier", type=Path, help="path to the pinned Verus binary")
    args = parser.parse_args()
    verifier = str(args.verifier.resolve())
    source = SOURCE.read_text(encoding="utf-8")
    receipt = {"source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest()}
    with tempfile.TemporaryDirectory(prefix="szl-verus-") as tmp:
        stage = Path(tmp)
        status, version = run([verifier, "--version"], stage)
        require(status == 0 and VERSION in version, version)
        receipt["verifier"] = version
        output = stage / ("stencil.exe" if os.name == "nt" else "stencil")
        status, result = run([verifier, str(SOURCE), "--compile", "-o", str(output)], stage)
        require(status == 0 and re.search(r"[1-9]\d* verified, 0 errors", result), result)
        receipt["verification"] = result
        status, sample = run([str(output)], stage)
        require(status == 0 and sample == "5 runtime cases passed", sample)
        receipt["compiled_execution"] = sample
        controls = [
            ("upper_bound", "while i < n - 1", "while i <= n - 1", "grid[i + 1]"),
            ("wrong_value", "let right = grid[i + 1]", "let right = grid[i]", "invariant"),
        ]
        receipt["controls"] = {}
        for label, original, replacement, marker in controls:
            require(source.count(original) == 1, original)
            mutant = stage / (label + ".rs")
            mutant.write_text(source.replace(original, replacement), encoding="utf-8")
            exit_code, log = run([verifier, str(mutant)], stage)
            require(exit_code != 0 and marker in log and re.search(r"\d+ verified, [1-9]\d* errors?", log), log)
            receipt["controls"][label] = {"exit_code": exit_code, "diagnostic": log.replace(str(stage), "<temporary>")}
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
