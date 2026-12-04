import time
import board
import digitalio
import usb_midi

from adafruit_midi import MIDI
from adafruit_midi.note_on import NoteOn
from adafruit_midi.note_off import NoteOff


# setup

NOTE_PINS = [
    board.GP0,  # C
    board.GP1,  # D
    board.GP2,  # E
    board.GP3,  # F
    board.GP4,  # G
    board.GP5,  # A
    board.GP6,  # B
]

OCTAVE_UP_PIN = board.GP7
OCTAVE_DOWN_PIN = board.GP8
midi = MIDI(
    midi_out=usb_midi.ports[1],
    out_channel=0
)

# MIDI note numbers for C4 through B4
NOTES = [60, 62, 64, 65, 67, 69, 71]

def make_button(pin):
    button = digitalio.DigitalInOut(pin)
    button.direction = digitalio.Direction.INPUT
    button.pull = digitalio.Pull.UP
    return button

note_buttons = [make_button(pin) for pin in NOTE_PINS]

octave_up = make_button(OCTAVE_UP_PIN)
octave_down = make_button(OCTAVE_DOWN_PIN)

octave = 0

last_up = False
last_down = False

active_note = None

while True:

    # Read octave buttons
    up_pressed = not octave_up.value
    down_pressed = not octave_down.value

    # Change octave on a new press
    if up_pressed and not last_up:
        octave = min(octave + 1, 1)

    if down_pressed and not last_down:
        octave = max(octave - 1, -1)

    last_up = up_pressed
    last_down = down_pressed

    # Find the first pressed note
    pressed_note = None

    for i, button in enumerate(note_buttons):
        if not button.value:
            pressed_note = NOTES[i] + (12 * octave)
            break

    # Send MIDI messages when the note changes
    if pressed_note != active_note:

        # Stop the previous note
        if active_note is not None:
            midi.send(NoteOff(active_note, velocity=0))

        # Start the new note
        if pressed_note is not None:
            midi.send(NoteOn(pressed_note, velocity=100))

        active_note = pressed_note

    time.sleep(0.01)
