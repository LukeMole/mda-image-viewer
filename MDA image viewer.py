from machine import Pin, PWM
import time
import math
import rp2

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
    nop() [17]			#wait 18 clock cycles
    wrap() #doesnt consume a clock cycle

sm_sync = rp2.StateMachine(0, h_sync, freq=16257000, set_base=Pin(3))  # hsync pin
sm_sync.active(1)
sm_sync.put(719)