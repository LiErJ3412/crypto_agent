from secret import key
flag = b'NSSCTF{******FAKE*********}' 
enc_c = b''
for i in range(len(key)):
	enc_c += (key[i]^(flag[i%7])).to_bytes(1,'big')
print(f'enc_c={enc_c}')

from PIL import Image
class Depart:
    def get_pixel(self, image):
        #打开图片
        image = Image.open(image)
        imageRGB = image.convert('RGB')
        #获取图片宽
        width=image.size[0]
        #获取图片高
        height=image.size[1]	
        imageBin=''
        for i in range(width):	
            for j in range(height):
                #遍历对应宽高的
                r, g, b = imageRGB.getpixel((i, j))
                # 将红色通道的值按8位二进制格式添加到imageBin字符串中。
                imageBin+='{:08b}'.format(r)
                # 将绿色通道的值按8位二进制格式添加到imageBin字符串中。
                imageBin+='{:08b}'.format(g)
                # 将蓝色通道的值按8位二进制格式添加到imageBin字符串中。
                imageBin+='{:08b}'.format(b)
        return imageBin
    
    def departBin(self, bin_data):
        #初始化一个空列表以存储分割后的二进制数据块
        imageBinList=[]
        #获取输入的二进制数据的长度。
        data_length=len(bin_data)
        #使用循环来将二进制数据分割为64位的块，直到数据长度小于64
        while data_length>=64:		
            imageBinList.append(bin_data[:64])
            data_length-=64
            bin_data=bin_data[64:]
        # 填充字节大小为8。
        if data_length == 0:
            # 创建一个由8位填充字节组成的填充数据
            padding_byte_size=8
            padding_data=('{:08b}'.format(padding_byte_size))*padding_byte_size
            imageBinList.append(padding_data)

        #对于剩余数据长度小于64的情况
        else:
            #计算需要填充的长度
            padding_length = 64 - data_length
            # 计算填充字节的大小。
            padding_byte_size = (padding_length)//8
            padding_data = ('{:08b}'.format(padding_byte_size))*padding_byte_size
            imageBinList.append(bin_data + padding_data)	
        return imageBinList
        
    def make_cipher(self, imageBinList):
        f=open('cipher.txt','w')
        for i in imageBinList:
            f.write(i+'\n')
        f.close()

from Crypto.Cipher import AES
from Crypto.Util.Padding import *
from PIL import Image

class Convert:
    def encrypt_image(self, image_path, key):
        #打开图片地址
        image = Image.open(image_path)
        pixels = image.tobytes()
        #生成一个加密的key
        cipher = AES.new(key, AES.MODE_ECB)
        #对像素数据进行加密，使用AES密码对象加密并填充数据块。
        encrypted_pixels = cipher.encrypt(pad(pixels, AES.block_size))
        #将加密后的像素数据重新构造为图像对象。
        encrypted_image = Image.frombytes(image.mode, image.size, encrypted_pixels)
        return encrypted_image
    def run(self):
        image_path = "flag.png"
        encrypted_image = self.encrypt_image(image_path, key)
        encrypted_image.save("cipher.png")

import random
class Same:
    def generate_random_image(self, image_path):
        cipher_image = Image.open(image_path)
        width, height = cipher_image.size
        random_image = Image.new("RGB", (width, height))
        random_pixels = random_image.load()
        for x in range(width):  
            for y in range(height):  
                red = random.randint(0, 255)
                green = random.randint(0, 255)
                blue = random.randint(0, 255)
                random_pixels[x, y] = (red, green, blue)
        random_image.save("random_image.png")

def drawNewYearPicture():
    convert = Convert()
    convert.run()

    depart = Depart()
    image_dir = "cipher.png"
    #获得图片的对应每个像素的RGB值的二进制字符串imageBin
    bin_data = depart.get_pixel(image_dir)
    imageBinList = depart.departBin(bin_data)
    depart.make_cipher(imageBinList)

    getRandom = Same()
    getRandom.generate_random_image(image_dir)

if __name__ == '__main__':
	drawNewYearPicture()

# enc_c=b'&2#3-(\x1e9*6"&$\x02=&'
