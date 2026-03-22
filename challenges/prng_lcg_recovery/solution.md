# Solution Summary

The generator parameters are known and the service leaks the complete state each round.
So the next value is simply:

`x_next = (a * x_last + c) mod m`

Formatting that result gives the flag.
