# Solution Summary

Because `e1` and `e2` are coprime and the same modulus `N` was reused, we can compute Bezout coefficients `a` and `b` such that:

`a * e1 + b * e2 = 1`

Then:

`m = c1^a * c2^b mod N`

Converting `m` back to bytes yields the flag.
