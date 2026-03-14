import mido
import time
from blinkt import set_pixel, show, clear
import pygame
import threading

#---------------------SETTINGS----------------

bpm = 120
target_interval = 60 / bpm
tolerance = 0.02
max_offset = 0.20
hihat_notes = {42, 46}
ride_notes = {51, 53}

#---------------------------------------------

inport = mido.open_input('TD-1:TD-1 MIDI 1 24:0')

allowed_notes = hihat_notes.union(ride_notes)

last_hit_time = None

pygame.mixer.init()
click = pygame.mixer.Sound('click.wav')
click.set_volume(2.0)


def metronome():
    global target_interval
    while True:
        click.play()
        time.sleep(target_interval)

threading.Thread(target=metronome, daemon=True).start()

def show_timing(offset):
    clear()
    
    if abs(offset) <= tolerance:
        set_pixel(3, 0, 255, 0)
        set_pixel(4, 0, 255, 0)
        show()
        return
    
    scale = min(abs(offset) / max_offset, 1.0)
    led_distance = int(scale * 3) + 1
    
    if offset > 0:
        led_index = 4 - led_distance
    else:
        led_index = 3 + led_distance
    
    set_pixel(led_index, 255, 0, 0)
    show()

print('Listening for drum hits....')

for msg in inport:
    if (
        msg.type == 'note_on'
        and msg.velocity > 0
          and msg.note in allowed_notes
        ):
        
        print(msg)
        current_time = time.time()
        
        if last_hit_time is not None:
            interval = current_time - last_hit_time
            offset = interval - target_interval
        
#            if abs(offset) < 0.03:
#                print('On time')
#            elif interval > target_interval:
#                print(f'Dragging by {offset:.3f} sec')
#            else:
#                print(f'Rushing by {-offset:.3f} sec')
        
            show_timing(offset)
            
        last_hit_time = current_time
