"""A small synth track for the film, made from scratch: 120 bpm, 85 beats (42.5 s)."""
import numpy as np, wave, os
SR = 44100
BPM = 120
beat = 60 / BPM
N = int(SR * 42.6)
out = np.zeros(N)
rng = np.random.default_rng(3)


def add(sig, t, gain=1.0):
    i = int(t * SR)
    if i >= N:
        return
    n = min(len(sig), N - i)
    out[i:i + n] += sig[:n] * gain


def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def kick():
    n = int(SR * 0.35); t = np.arange(n) / SR
    f = 46 + 110 * np.exp(-t / 0.035)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.13)


def hat(d=0.035):
    n = int(SR * 0.12)
    x = rng.standard_normal(n)
    x = np.diff(x, prepend=0)                       # crude high-pass
    return x * env(n, 0.001, d) * 0.35


def clap():
    n = int(SR * 0.22)
    x = rng.standard_normal(n)
    x = np.diff(x, prepend=0)
    e = sum(np.exp(-np.maximum(0, np.arange(n) / SR - o) / 0.06) * (np.arange(n) / SR >= o) for o in (0, 0.012, 0.024))
    return x * e * 0.18


def note(freq, dur, kind="pluck"):
    n = int(SR * dur); t = np.arange(n) / SR
    if kind == "bass":
        x = np.sign(np.sin(2 * np.pi * freq * t)) * 0.5 + np.sin(2 * np.pi * freq * t)
        k = np.ones(64) / 64                        # soften the square
        x = np.convolve(x, k, mode="same")
        return x * env(n, 0.004, dur * 0.55) * 0.5
    x = np.sin(2 * np.pi * freq * t + 1.6 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t / 0.08))
    return x * env(n, 0.002, 0.16) * 0.32


def hz(semi):                                       # semitones above A2
    return 110 * 2 ** (semi / 12)


BASS = [0, 0, 3, 3, 5, 5, -2, -2]                   # one note per bar: A, C, D, G
ARP = [12, 15, 19, 24, 19, 15, 22, 19]
beats = 85
for b in range(beats):
    t = b * beat
    bar = b // 4
    full = b >= 22                                  # after the first title card
    quiet = 43 <= b < 47 or 56 <= b < 60 or b >= 77                 # a breath before the wall shot ends, and the end card
    if b >= 6 and not quiet:
        if b % 2 == 0 or full:
            add(kick(), t, 0.9)
    if b >= 11:
        add(hat(), t + beat / 2, 0.8)
        if full and not quiet:
            add(hat(0.02), t + beat / 4, 0.4); add(hat(0.02), t + 3 * beat / 4, 0.4)
    if full and b % 4 in (1, 3) and not quiet:
        add(clap(), t)
    root = BASS[bar % len(BASS)]
    if b >= 6:
        add(note(hz(root - 12), beat * 0.9, "bass"), t, 0.9 if not quiet else 0.5)
        if full:
            add(note(hz(root - 12), beat * 0.4, "bass"), t + beat / 2, 0.6)
    # arpeggio: sparse at first, sixteenth notes later
    steps = 4 if full else 2
    for k in range(steps):
        if b < 2 and k:
            continue
        semi = root + ARP[(b * steps + k) % len(ARP)]
        add(note(hz(semi), 0.3), t + k * beat / steps, 0.55 if full else 0.4)

# a touch of echo, then normalise and fade
d = int(SR * beat * 0.75)
wet = np.zeros(N); wet[d:] = out[:-d] * 0.28
out = out + wet
out /= np.max(np.abs(out)) * 1.12
fade = int(SR * 1.6); out[-fade:] *= np.linspace(1, 0, fade)
out[:int(SR * 0.02)] *= np.linspace(0, 1, int(SR * 0.02))
pcm = (np.stack([out, out], 1) * 32767).astype(np.int16)
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "work", "track.wav")
with wave.open(p, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("wrote", p, round(N / SR, 1), "s")
