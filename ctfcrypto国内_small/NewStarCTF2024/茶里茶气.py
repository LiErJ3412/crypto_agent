flag = "flag{*****}"
assert len( flag ) == 25
 
a = ""
for i in flag:
    a += hex(ord(i))[2:]
l = int(a,16).bit_length()
print("l  =" , l )
#并没有改变数据本身，只是把移位的结构存下来，所以根据二式可以复原结果
v0 = int(a,16)>>(l//2)
v1 = int(a,16)-(v0<<(l//2))
assert v1 < p and v0 < p and derta < p and v3 < p and v4 < p and v5 < p and v6 < p 
 
for i in range(32):
    v1 += (v0+v2) ^ ( 8*v0 + v3 ) ^ ( (v0>>7) + v4 ) ; v1 %= p
    v0 += (v1+v2) ^ ( 8*v1 + v5 ) ^ ( (v1>>7) + v6 ) ; v0 %= p
    v2 += derta ; v2 %= p
