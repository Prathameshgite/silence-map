# Silence Map

Find pauses in a WAV recording before editing a lecture or preparing speech clips. The Python command prints time ranges as CSV and leaves the recording unchanged.

## Run the example

Use Python 3.10+ in this directory. No packages or network connection are needed.

```sh
python -m unittest
python demo.py
python quiet.py demo.wav
```

The generator creates demo.wav once and refuses to overwrite it. The synthetic signal contains two 200 ms bursts separated by a 500 ms pause, followed by 100 ms of silence. The default 300 ms minimum excludes the short tail.

```csv
start_s,end_s
0.2000,0.7000
```

Run `python quiet.py demo.wav --min-ms 100` to also see the interval from 0.9000 to 1.0000 seconds.

## Check a recording

Use `python quiet.py lecture.wav --db -45 --min-ms 500` for pauses of at least half a second. Input must be uncompressed 16-bit PCM WAV. The default threshold is -40 dB relative to full scale. More negative values require quieter audio.

Each block spans approximately 10 ms. Every channel must have RMS amplitude at or below the threshold. Adjacent quiet blocks merge before duration filtering. Times start at zero and end points are exclusive. A header alone means no qualifying pauses on a successful run. Discard partial output if the command fails.

## Limits

Only one block is processed at a time. Boundaries are approximate. Background hum can hide pauses and quiet speech can be flagged, so review intervals before cutting audio. This is an energy detector and does not recognize words.
