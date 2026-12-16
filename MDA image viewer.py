from machine import Pin, PWM, mem32
import time
import math
import rp2
import os
from time import sleep
import uctypes
import array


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

@rp2.asm_pio(set_init=rp2.PIO.OUT_LOW, out_init=rp2.PIO.OUT_LOW, out_shiftdir=rp2.PIO.SHIFT_RIGHT, autopull=True, pull_thresh=8)
def video():
    pull()
    mov(isr, osr)
    wrap_target()
    #set(pins, 0)
    #set(pins, 1) [30]
    
    set(y, 1)
    label("outer")
    set(x, 15) [15]
    label("front_porch")
    nop() [31]
    nop() [20]
    jmp(x_dec, "front_porch")
    jmp(y_dec, "outer")

    mov(x, isr)
    label("loop_pixel") 
    out(pins, 1)
    
    jmp(x_dec, "loop_pixel")
    
    set(pins, 0)
    set(y, 24)
    label("outer_sync_back")
    set(x, 29) [8]
    label("back_and_sync_loop")
    nop() [31]
    jmp(x_dec, "back_and_sync_loop") [9]
    jmp(y_dec, "outer_sync_back")
    wrap()
    
    
    
@rp2.asm_pio(set_init=rp2.PIO.OUT_LOW, out_init=rp2.PIO.OUT_LOW, out_shiftdir=rp2.PIO.SHIFT_RIGHT, autopull=True, pull_thresh=8)
def intensity():
    pull()
    mov(isr, osr)
    wrap_target()
    #set(pins, 0)
    #set(pins, 1) [30]
    
    set(y, 1)
    label("outer")
    set(x, 15) [15]
    label("front_porch")
    nop() [31]
    nop() [20]
    jmp(x_dec, "front_porch")
    jmp(y_dec, "outer")

    mov(x, isr)
    label("loop_pixel") 
    out(pins, 1)
    
    jmp(x_dec, "loop_pixel")
    
    set(pins, 0)
    set(y, 24)
    label("outer_sync_back")
    set(x, 29) [8]
    label("back_and_sync_loop")
    nop() [31]
    jmp(x_dec, "back_and_sync_loop") [9]
    jmp(y_dec, "outer_sync_back")
    wrap()
    
#@rp2.asm_pio(set_init=rp2.PIO.OUT_HIGH)
#def intensity():

video_path = "video_bits.bin"
intensity_path = "intensity_bits.bin"

video_size = os.stat(video_path)[6]
intensity_size = os.stat(intensity_path)[6]

video_data = bytearray(video_size)
intensity_data = bytearray(intensity_size)
video_addr_ptr = array.array("I", [uctypes.addressof(video_data)])
intensity_addr_ptr = array.array("I", [uctypes.addressof(intensity_data)])

with open("video_bits.bin","rb") as file:
    file.readinto(video_data)
    
with open("intensity_bits.bin","rb") as file:
    file.readinto(intensity_data)

PIO0_BASE = 0x50200000
sm_sync = rp2.StateMachine(0, h_sync, freq=16257000, set_base=Pin(3))  # hsync pin
sm_vsync = rp2.StateMachine(1, v_sync, freq=18432, set_base=P  in(2))  # vsync pin
sm_video = rp2.StateMachine(4, video, freq=16257000*2, out_base=Pin(4), set_base=Pin(4))
sm_intensity = rp2.StateMachine(8, intensity, freq=16257000*2, set_base=Pin(5), out_base=Pin(5))



sm_sync.put(719)
sm_vsync.put(349)

sm_sync.active(0)
sm_vsync.active(0)

sm_video.put(252000)
sm_video.active(0)
sm_intensity.put(252000)
sm_intensity.active(0)

mem32[PIO0_BASE] = (
    (1 << 0)  |  # Enable PIO 0, SM 0
    (1 << 1)  |  # Enable PIO 0, SM 1
    (1 << 8)  |  # Restart clock divider for PIO 0, SM 0
    (1 << 9)  |  # Restart clock divider for PIO 0, SM 1
    (1 << 16) |  # Select PIO 1, SM 0 (NEXT_PIO_MASK bit 0)
    (1 << 20) |  # Select PIO 2, SM 0 (PREV_PIO_MASK bit 0)
    (1 << 24) |  # Enable selected SMs on PIO 1 & PIO 2 (NEXTPREV_SM_ENABLE)
    (1 << 26)    # Restart clock dividers on PIO 1 & PIO 2 (NEXTPREV_CLKDIV_RESTART)
)


dma_video = rp2.DMA()
dma_video_ctrl = rp2.DMA()

ctrl_video = dma_video.pack_ctrl(
    size=0,
    inc_read = True,
    inc_write=False,
    treq_sel=8,
    chain_to = dma_video_ctrl.channel
    )

dma_video.config(
    read=video_data,
    write=sm_video,
    count=31500,
    ctrl=ctrl_video,
    trigger=True
)

ctrl_ctrl_video = dma_video_ctrl.pack_ctrl(size=2, inc_write=False, inc_read=False, chain_to=dma_video_ctrl.channel)

dma_video_ctrl.config(
    read=video_addr_ptr,
    write=dma_video.registers[15:16],
    count=1,
    ctrl=ctrl_ctrl_video
    )

##Intensity DMA
dma_intensity = rp2.DMA()
dma_intensity_ctrl = rp2.DMA()

ctrl_intensity = dma_intensity.pack_ctrl(
    size=0,
    inc_read = True,
    inc_write=False,
    treq_sel=16,
    chain_to = dma_intensity_ctrl.channel
    )

dma_intensity.config(
    read=intensity_data,
    write=sm_intensity,
    count=31500,
    ctrl=ctrl_intensity,
    trigger=True
)

ctrl_ctrl_intensity = dma_intensity_ctrl.pack_ctrl(size=2, inc_write=False, inc_read=False, chain_to=dma_intensity_ctrl.channel)

dma_intensity_ctrl.config(
    read=intensity_addr_ptr,
    write=dma_intensity.registers[15:16],
    count=1,
    ctrl=ctrl_ctrl_intensity
    )

dma_video_ctrl.active(1)
dma_intensity_ctrl.active(1)
#sm_video.put(video_data)



