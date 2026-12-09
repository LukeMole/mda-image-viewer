from machine import Pin, PWM
import time
import math
import rp2
import os

@rp2.asm_pio(set_init=rp2.PIO.OUT_LOW)
def h_sync():
    pull() #pull the sync delay into the osr register
    mov(y, osr) #shift it to the y register
    wrap_target() #start of infinite loop, doesnt consume a clock cycle
    nop() [7] #delay for front porch (9 clock cycles (7+1+1) including mov)
    mov(x, y) #moving the contents (delay) into the x register from the y register
    label("loop") #doesnt consume a clock cycle
    jmp(x_dec, "loop") #loop until zero (720) times
    set(pins, 1)        # pulse high
    nop() [29]
    nop() [29]
    nop() [29]
    nop() [29]
    nop() [13]			#wait 135 cycles (1+30+30+30+30+14)
    set(pins, 0)        # pulse low
    nop() [16]			#wait 18 clock cycles
    wrap() #doesnt consume a clock cycle
    
    
@rp2.asm_pio(set_init=rp2.PIO.OUT_HIGH)
def v_sync(): 
    pull() #pull the sync delay into the osr register
    mov(y, osr) #shift it to the y register
    wrap_target() #start of infinite loop, doesnt consume a clock cycle
    mov(x, y) #Front porch
    label("loop") #doesnt consume a clock cycle
    jmp(x_dec, "loop") #loop until zero (308698) times
    set(pins, 0) [15]
    set(pins, 1) [1]
    wrap() #doesnt consume a clock cycle

@rp2.asm_pio(set_init=rp2.PIO.OUT_LOW, out_init=rp2.PIO.OUT_LOW, out_shiftdir=rp2.PIO.SHIFT_RIGHT, pull_thresh=8)
def video():
    pull()
    mov(y, osr)
    wrap_target()
    
    #set(x, 21)
    #label("loop_front")
    #nop() [29]
    #nop() [8]
    #jmp(x_dec, "loop_front")
    #set(pins, 0)
    #set(pins, 1) [30]

    mov(x, y)
    label("loop_pixel") 
    pull()
    out(pins, 1)
    out(pins, 1)
    out(pins, 1)
    out(pins, 1)
    out(pins, 1)
    out(pins, 1)
    out(pins, 1)
    #out(pins, 1)
    
    jmp(x_dec, "loop_pixel")
    set(pins, 0)
    
    wrap()
    
#@rp2.asm_pio(set_init=rp2.PIO.OUT_HIGH)
#def intensity():

video_path = "video_bits.bin"
intensity_path = "intensity_bits.bin"

video_size = os.stat(video_path)[6]
intensity_size = os.stat(intensity_path)[6]

video_data = bytearray(video_size)
intensity_data = bytearray(intensity_size)

with open("video_bits.bin","rb") as file:
    file.readinto(video_data)
    
with open("intensity_bits.bin","rb") as file:
    file.readinto(intensity_data)

sm_sync = rp2.StateMachine(0, h_sync, freq=16257000, set_base=Pin(3))  # hsync pin
sm_vsync = rp2.StateMachine(1, v_sync, freq=18432, set_base=Pin(2))  # vsync pin
sm_video = rp2.StateMachine(4, video, freq=16257000*9, set_base=Pin(4), out_base=Pin(4))
#sm_intensity = rp2.StateMachine(5, intensity, freq=16257000, set_base=Pin(5))


sm_video.active(1)
sm_sync.put(719)
sm_vsync.put(349)


PIO0_CTRL = 0x50200000 #starting memory address of PIO0
PIO1_CTRL = 0x50300000 #next sequential memory address

machine.mem32[PIO0_CTRL] |= 0b0011 # setting bits 1 and 2 to 1 sets state machine 1 and 2 to enabled at the same time. #if i use a 3rd 1 it would activate SM2 aswell

sm_video.put(2874)
sm_video.active(1)

dma_video = rp2.DMA()

ctrl_video = dma_video.pack_ctrl(size=0, inc_write=False, treq_sel=8)

dma_video.config(
    read=video_data,
    write=sm_video,
    count=252000,
    ctrl=ctrl_video,
    trigger=True
)


dma_video.active(1)
#sm_video.put(video_data)

