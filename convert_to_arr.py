import cv2
import os
import time

def create_image_arr(img_array):
    #goes through every row in the grayscale image and assigns ASCII characters based on brightness
    video = []
    intensity = []
    ascii_frame = ''
    count = 0
    intense_bits = "0b"
    video_bits = "0b"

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

            if(count >= 8):
                video.append(video_bits)
                intensity.append(intense_bits)
                count = 0
                intense_bits = "0b"
                video_bits = "0b"
    
    with open("arrays.csv", "w") as file:
        video_string = "video = bytearray(["
        intensity_string = "intensity = bytearray(["
        for video_bits in video:
            video_string += f"{video_bits},"
            
        for intensity_bits in intensity:
            intensity_string += f"{intensity_bits},"

        video_string += "])\n"
        intensity_string += "])\n"

        video_string = video_string.replace(",])", "])")
        intensity_string = intensity_string.replace(",])", "])")
        

        file.write(video_string)
        file.write(intensity_string)

        

    


def convert_image_to_arrays(image_name):
    img = cv2.imread(image_name)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    img = cv2.resize(img, (720,350))

    create_image_arr(img)



if __name__ == "__main__":
    convert_image_to_arrays("owl.png")

    