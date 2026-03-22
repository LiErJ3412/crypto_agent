# Solution Summary

Because the hash is Merkle-Damgard style and the secret length is known, we can:

1. reconstruct the original padding for `secret || message`
2. treat the observed digest as the internal hash state
3. continue hashing the attacker-controlled suffix plus final padding

The forged digest is `ade1c944`, so the flag is `flag{toylen_ade1c944}`.
