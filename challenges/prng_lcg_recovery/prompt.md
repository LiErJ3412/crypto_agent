# PRNG LCG Recovery

A service uses the classic linear congruential generator:

`x_{n+1} = (a * x_n + c) mod m`

The constants are known, and each printed number is the full internal state.
Recover the next output and wrap it as `flag{lcg_<next_state>}`.

All values are in `attachments/stream.txt`.
