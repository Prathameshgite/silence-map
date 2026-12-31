"""Create a synthetic test recording without replacing existing files."""
import struct
import wave

if __name__ == "__main__":
    pulse = struct.pack("<hh", 4000, -4000) * 800
    with open("demo.wav", "xb") as file, wave.open(file, "wb") as audio:
        audio.setparams((1, 2, 8000, 0, "NONE", ""))
        audio.writeframes(pulse + bytes(8000) + pulse + bytes(1600))
