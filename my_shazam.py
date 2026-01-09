from shazam_db import ShazamDatabase
from audio_fingerprinter import AudioFingerprinter
import sounddevice as sd
from scipy.io.wavfile import write
import numpy as np
def record_audio_manual(fs=44100):
    """ a function that record the input audio, it wait for the usr to press "Enter"
    to start recording and a second "Enter" to stop. it creates a .wav file in the directory the code is running"""
    print("------------------------------------------------")
    input("Press Enter to START recording...")

    print("Recording... (Press Enter to STOP)")

    # We record into a buffer
    recording = []

    # Callback function called by the audio thread
    def callback(indata, frames, time, status):
        if status:
            print(status, flush=True)
        recording.append(indata.copy())

    # Open the stream (Raw Microphone Input)
    with sd.InputStream(samplerate=fs, channels=1, callback=callback):
        input()  # Wait for the user to press Enter again to stop

    print("Recording stopped.")
    print("------------------------------------------------")

    # Concatenate all the small buffers into one big array

    my_recording = np.concatenate(recording, axis=0)

    # Save as temporary WAV file
    filename = "user_input_audio.wav"
    write(filename, fs, my_recording)
    return filename

if __name__ == "__main__":
    db = ShazamDatabase("songs/")
    input_audio = record_audio_manual()
    fingerprinter  = AudioFingerprinter(input_audio)
    print(db.find_match(fingerprinter))
