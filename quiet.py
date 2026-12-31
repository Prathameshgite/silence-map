"""Locate quiet intervals in 16-bit PCM WAV files."""
import argparse
import struct
import wave


def intervals(source, db, minimum_ms):
    if source.getsampwidth() != 2 or source.getcomptype() != "NONE":
        raise ValueError("Use a 16-bit PCM WAV file")
    if not -100 <= db <= 0 or minimum_ms < 1:
        raise ValueError("Expected -100 to 0 dBFS and a positive duration")
    rate = source.getframerate()
    channels = source.getnchannels()
    block = max(1, round(rate / 100))
    threshold = 32768 ** 2 * 10 ** (db / 10)
    start = None
    pos = 0
    while pos < source.getnframes():
        count = min(block, source.getnframes() - pos)
        raw = source.readframes(count)
        if len(raw) != count * channels * 2:
            raise ValueError("Truncated audio")
        samples = struct.unpack(f"<{count * channels}h", raw)
        quiet = all(sum(x * x for x in samples[c::channels]) <= threshold * count
                    for c in range(channels))
        if quiet and start is None:
            start = pos
        elif not quiet and start is not None:
            if (pos - start) * 1000 >= rate * minimum_ms:
                yield start / rate, pos / rate
            start = None
        pos += count
    if start is not None and (pos - start) * 1000 >= rate * minimum_ms:
        yield start / rate, pos / rate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav")
    parser.add_argument("--db", type=float, default=-40)
    parser.add_argument("--min-ms", type=int, default=300)
    args = parser.parse_args()
    try:
        with wave.open(args.wav, "rb") as source:
            print("start_s,end_s")
            for start, end in intervals(source, args.db, args.min_ms):
                print(f"{start:.4f},{end:.4f}")
    except (OSError, EOFError, ValueError, wave.Error) as error:
        parser.error(str(error) or "Invalid WAV header")


if __name__ == "__main__":
    main()
