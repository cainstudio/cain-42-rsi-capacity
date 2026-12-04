#!/usr/bin/env python3
"""Independent capacity witness: real system passes, a no-growth system fails."""
import sys
import run as R

def measure(caps, broken=False):
    R.CAPS = caps
    orig = R.add
    if broken:
        R.add = lambda *a, **k: None          # broken: no memory growth at all
    try:
        _, rep = R.run_seed(7, 40)
    finally:
        R.add = orig
    return rep

def main():
    real = measure([8, 64, 128])
    r = real["rates"]
    ok_real = r["128"]["GROW"] >= 0.95 and r["64"]["ADMIT"] >= 0.95 and r["64"]["GROW"] < 0.92
    print(f"real: GROW128={r['128']['GROW']:.3f} ADMIT64={r['64']['ADMIT']:.3f} GROW64={r['64']['GROW']:.3f}")
    broken = measure([8, 64, 128], broken=True)
    b = broken["rates"]
    ok_broken = b["128"]["GROW"] < 0.95 and b["64"]["ADMIT"] < 0.95
    print(f"broken (no growth): GROW128={b['128']['GROW']:.3f} ADMIT64={b['64']['ADMIT']:.3f}")
    ok = ok_real and ok_broken
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
