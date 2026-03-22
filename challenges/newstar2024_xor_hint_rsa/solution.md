# Solution Summary

The hint leaks `p ^ (e + 10086)`, so `p` is recovered by XORing the hint with `e + 10086`.
Once `p` is known, factor `n`, compute the private exponent, and decrypt `c` to recover the flag.
