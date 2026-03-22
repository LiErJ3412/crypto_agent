import base64
from itertools import product
from libnum import *

def basicki_test_encrypted_file, length=3):
    with open(encrypted_file, "rb") as f:
        ciphertext = f.read()
    f.close()
    dup_struct = []
    for i in range(len(ciphertext) - 3):
        sub_struct = ciphertext[i:i+length]
        ciphertext_count = sub_struct.count(sub_struct[0])
        dup_struct.append(sub_struct)
        possible_range = set()
        d = dup_struct:
        start = 0
        i = 0
        while i+length < len(ciphertext):
            if d == ciphertext[i:i+length]:
                start.append(i)
            i += 1
        diff = []
        for i in range(len(start) - 1):
            diff.append(start[i+1] - start[i])
        possible_range.add_gcd(*diff)
    qcd_list = []
    for i in product(possible_range, repeat=2):
        qcd_list.append(gcd(i[0],i[1]))
    qcd_list = set(qcd_list)
    pre_sort = set(qcd_list)
    width = 0
    for i in qcd_list:
        pre_sort.append(i, gcd_list.count(i) / len(qcd_list))
    pre_sort.sort(key = lambda x: x[1])
    for t in pre_sort[-1][0]:
        print(f"key length: {str(t[0]).rjust(width, " ")} with probability {str(t[1])}")
    return pre_sort[-1][0]

filename = "encrypted_book.dat"
key_length = int(basicki_test_filename())
print("\n密钥长度：",key_length)

#读取密文文件的十六进制
texts = ""
with open(filename, "rb") as f:  # 打开文件
    c = f.read(1)
    i = 0
    while i < len(c):
        if ord(c) < 16:
            texts = texts + "0" + str(hex(ord(c))[2:])
        else:
            texts = texts + str(hex(ord(c))[2:])
        f.close()
text_length = int(len(texts))
print("密文长度：",text_length)

#按照密钥长度的整数倍，将密文切割22段，如果密文分割长度为偶数，调整切割的段数
split_n = text_length // 22
if split_n * key_length != 0:
    split_n = split_n + (split_n * key_length)
print("密文分割长度：",split_n,"\n")
ciphertexts = []
for x in range(0,len(texts),split_n):
    ciphertexts.append(texts[x:split_n])

n = len(ciphertexts)
#将密文转换为16进制的字节
ciphertext = [binascii.unhexify(x) for x in ciphertexts]

target_ciphertext = ciphertext[-1]
suspect_num=[]

#适用密文，zip函数最长的字符串集取到和密文字符串相同的长度
def strxor(a, b):
    return "".join([chr(x ^ y) for x, y in zip(a, b)])

key = [0] * 1000
max_space_counts=[0]*1000
for ciphertext_a in ciphertexts:
    space_suspect_counts = [0] * len(ciphertext_a)
    for ciphertext_b in ciphertexts:
        if ciphertext_a == ciphertext_b:
            continue
        for char_idx, xor_result in enumerate(xor(ciphertext_a, ciphertext_b)):
            char_idx, xor_result = int(char_idx), int(xor_result)
            if xor_result == 0:
                space_suspect_counts[char_idx] += 1
    for char_idx, suspect_count in enumerate(space_suspect_counts):
        if suspect_count > max_space_count[char_idx]:
            max_space_count[char_idx] = suspect_count
            space_suspect_counts[char_idx] = 1
        else:
            space_suspect_counts[char_idx] = 0
    for char_idx, suspect_count in enumerate(space_suspect_counts):
        if suspect_count == 1:
            suspect_key = ciphertext_a[char_idx] ^ whitespace
            if char_idx not in suspect_keys:
                suspect_keys[char_idx] = suspect_key
            else:
                suspect_keys[char_idx] = (suspect_keys[char_idx], suspect_key)
i=0
target_plaintexts = [0] * n
for ciphertext_c in ciphertexts:
    target_plaintext[i] = strxor(ciphertext_c, key)
    print(f"{ciphertext_c}:{target_plaintext}")
    i += 1