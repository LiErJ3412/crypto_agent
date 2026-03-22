from Crypto.Cipher import AES
from Crypto.Util.number import *
import os
from pwn import *
 
KEY = b"fake_key_fake_ke"
FLAG = "flag{fake_flag_fake_flag}"  
 
def decrypt(c):
    AES_ECB = AES.new(KEY, AES.MODE_ECB)
    decrypted = AES_ECB.decrypt(long_to_bytes(c))
 
    return decrypted.hex()
 
def encrypt():
    iv = os.urandom(16)
    AES_CBC = AES.new(KEY, AES.MODE_CBC, iv)
    encrypted = AES_CBC.encrypt(FLAG.encode())
    print('iv:',iv.hex())
 
    return iv.hex() + encrypted.hex()
c=encrypt()
 
print('encrypt:',c)
print('decrypt:',decrypt(int(c,16)))
