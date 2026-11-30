from machine import Pin, PWM
import time
import math
import rp2

@rp2.asm_pio(set_init=(rp2.PIO.OUT_LOW, rp2.PIO.OUT_HIGH))
def v_sync_h_sync():
    pull()                  # once, blocks until Python sends the count
    mov(y, osr)             # keep it safe in Y
    wrap_target()
    nop() [6]
    mov(x, y)               # reload the counter every line
    set(pins, 0b10)
    nop() [28]
    set(pins, 0b00)
    nop() [16]
    label("loop")
    jmp(x_dec, "loop")
    wrap()
    

sm_sync = rp2.StateMachine(0, v_sync_h_sync, freq=16257000, set_base=Pin(2))

sm_sync.active(1)
sm_sync.put(129)