from machine import Pin, PWM
import time
import math
import rp2

@rp2.asm_pio(set_init=rp2.PIO.OUT_LOW)
def h_sync():
    pull()
    mov(y, osr)
    wrap_target()
    nop() [4]
    mov(x, y)
    set(pins, 1)        # pulse high
    nop() [29]
    nop() [29]
    nop() [29]
    nop() [29]
    nop() [13]
    set(pins, 0)        # pulse low
    nop() [17]
    label("loop")
    jmp(x_dec, "loop")
    wrap()

sm_sync = rp2.StateMachine(0, h_sync, freq=16257000, set_base=Pin(3))  # hsync pin
sm_sync.active(1)
sm_sync.put(718)