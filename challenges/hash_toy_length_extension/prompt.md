# Toy Hash Length Extension

The service uses a toy Merkle-Damgard style hash:

- 4-byte internal state
- initial state `0x12345678`
- block size `4`
- each block updates the state with:
  - `state = ((state XOR block) + 0x9e3779b9) mod 2^32`
  - `state = rol32(state, 5)`
- padding is `0x80`, then zero bytes, then a 4-byte big-endian length field

You intercepted `toyhash(secret || message)` and you know the secret is exactly 6 bytes long.
Forge the digest for `message || padding || append` and output it as `flag{toylen_<digest_hex>}`.

The observed values are in `attachments/hash_case.txt`.
