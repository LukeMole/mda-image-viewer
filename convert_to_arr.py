import cv2
import os
import time
import codecs

def find_hex_value(number):
    hex_number = ""
    count1 = 0

    count1 += pow(2, 0) * int(number[0])
    count1 += pow(2, 1) * int(number[1])
    count1 += pow(2, 2) * int(number[2])
    count1 += pow(2, 3) * int(number[3])

    if(count1 >= 10):
        if count1 == 10:
            hex_number += "A"
        elif count1 == 11:
            hex_number += "B"
        elif count1 == 12:
            hex_number += "C"
        elif count1 == 13:
            hex_number += "D"
        elif count1 == 14:
            hex_number += "E"
        elif count1 == 15:
            hex_number += "F"

    else:
        hex_number += str(count1)

    return hex_number

def convert_to_hex(number):
    number = number[::-1]

    hex_number = ""
    hex1 = number[0:4]
    hex2 = number[4:8]

    hex_number = f"{find_hex_value(hex2)}{find_hex_value(hex1)}"

    return hex_number

    

def create_image_arr(img_array):
    #goes through every row in the grayscale image and assigns ASCII characters based on brightness
    video = []
    intensity = []
    video_hex = b''
    intensity_hex = b''
    count = 0
    intense_bits = ""
    video_bits = ""

    for row in img_array:
        ascii_row = ''
        for item in row:
            count += 1

            if item > 200:
                video_bits += "1"
                intense_bits += "1"

            elif item > 125:
                video_bits += "1"
                intense_bits += "0"
            elif item > 50:
                video_bits += "0"
                intense_bits += "1"
            else:
                video_bits += "0"
                intense_bits += "0"

            if(count > 719):
                sync_bits_video = '000000000' + video_bits
                sync_bits_intensity = '000000000' + intense_bits
                for i in range(153):
                    sync_bits_video += '0'
                    sync_bits_intensity += '0'
                video.append(sync_bits_video)
                intensity.append(sync_bits_intensity)
                count = 0
                intense_bits = ""
                video_bits = ""




    v_porch = ""
    for i in range(882):
        v_porch += "0"

    new_signal_video = v_porch
    new_signal_intensity = v_porch

    for item in video:
        new_signal_video += item

    for item in intensity:
        new_signal_intensity += item

    for i in range(18):
        new_signal_video += v_porch
        new_signal_intensity += v_porch

    new_signal_video = new_signal_video[:-2] #remove 2 bits
    new_signal_intensity = new_signal_intensity[:-2] #remove 2 bits

    new_video_bytes = []
    video_byte = ""
    count = 0
    for video_char in new_signal_video:
        count += 1
        video_byte += video_char

        if (count == 8):
            new_video_bytes.append(video_byte)
            count = 0
            video_byte = ""

    new_intensity_bytes = []
    intensity_byte = []
    count = 0
    for intensity_char in new_signal_intensity:
        count += 1
        intensity_byte += intensity_char

        if (count == 8):
            new_intensity_bytes.append(intensity_byte)
            count = 0
            intensity_byte = ""   

    print(len(new_video_bytes))

    print(len(new_signal_video))

    for byte in new_video_bytes:
        video_hex += bytes.fromhex(convert_to_hex(byte))

    for byte in new_intensity_bytes:
        intensity_hex += bytes.fromhex(convert_to_hex(byte))

    with open("video_bits.bin", "wb") as file:
        file.write(video_hex)

    with open("intensity_bits.bin", "wb") as file:
        file.write(intensity_hex)

    print(len(video))
    
    

        

    


def convert_image_to_arrays(image_name):
    img = cv2.imread(image_name)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    img = cv2.resize(img, (720,350))

    create_image_arr(img)



if __name__ == "__main__":
    convert_image_to_arrays("testimg.png")

    