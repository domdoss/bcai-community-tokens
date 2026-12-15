#!/usr/bin/env python3
"""BC + AI sting family: West Coast, warm, a bit curious, not corporate.

One musical DNA for all five pieces: D major pentatonic (D E F# A B),
kalimba-like plucks (additive sine partials with fast attack / soft decay),
a warm pad bed, and a slow ocean-noise wash for the West Coast feel.
"""
import numpy as np, wave, os

SR = 44100
OUT = os.path.join(os.path.dirname(__file__), '..', 'wav')
os.makedirs(OUT, exist_ok=True)

# D major pentatonic across two octaves (Hz)
D3, E3, Fs3, A3, B3 = 146.83, 164.81, 185.00, 220.00, 246.94
D4, E4, Fs4, A4, B4, D5 = 293.66, 329.63, 369.99, 440.00, 493.88, 587.33


def pluck(freq, dur, gain=1.0):
    """Kalimba/marimba-ish: fundamental + soft harmonics, fast attack."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    env = np.exp(-t * 4.5) * (1 - np.exp(-t * 900))
    s = (np.sin(2 * np.pi * freq * t)
         + 0.35 * np.sin(2 * np.pi * 2 * freq * t) * np.exp(-t * 8)
         + 0.12 * np.sin(2 * np.pi * 3 * freq * t) * np.exp(-t * 14))
    return s * env * gain


def pad(freqs, dur, gain=0.16):
    """Warm detuned pad with slow swell."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for f in freqs:
        for det in (-0.7, 0.7):
            s += np.sin(2 * np.pi * (f + det) * t)
    env = np.minimum(t / 1.5, 1.0) * np.clip(np.minimum((dur - t) / 1.5, 1.0), 0, 1)
    return s / len(freqs) / 2 * env * gain


def ocean(dur, gain=0.05):
    """Filtered noise wash: gentle surf for the West Coast feel."""
    rng = np.random.default_rng(7)
    n = int(SR * dur)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    k = 400
    kernel = np.hanning(k)
    kernel /= kernel.sum()
    s = np.convolve(noise, kernel, mode='same')
    swell = 0.5 + 0.5 * np.sin(2 * np.pi * t / 8 - np.pi / 2)
    return s * (0.4 + 0.6 * swell) * gain


def sequence(events, dur):
    """events: list of (start_sec, freq, gain). Overlapping additive plucks."""
    n = int(SR * dur)
    out = np.zeros(n)
    for start, f, g in events:
        p = pluck(f, min(dur - start, 3.0), g)
        i0 = int(start * SR)
        out[i0:i0 + len(p)] += p[:max(0, n - i0)]
    return out


def master(mix, dur):
    """Tape-ish warmth, pad drone + ocean bed, edge fades, normalize."""
    n = len(mix)
    k = np.hanning(60)
    k /= k.sum()
    smooth = np.convolve(mix, k, mode='same')
    mix = 0.7 * mix + 0.3 * smooth
    mix += pad([D3 / 2, A3 / 2], dur) * 0.9
    mix += ocean(dur)
    fade = int(0.15 * SR)
    env = np.ones(n)
    env[:fade] = np.linspace(0, 1, fade)
    env[-fade:] = np.linspace(1, 0, fade)
    mix *= env
    peak = np.max(np.abs(mix)) or 1
    return (mix / peak * 0.85 * 32767).astype(np.int16)


def save(name, samples):
    with wave.open(os.path.join(OUT, name), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(samples.tobytes())
    print('wrote', name, round(len(samples) / SR, 2), 's')


# ---- Intro A (8s): signature motif, rising pentatonic lift ----
evA = [(0.15, D4, .9), (0.65, E4, .75), (1.15, Fs4, .85), (1.65, A4, .95),
       (2.3, D5, 1.0), (3.1, B4, .7), (3.6, A4, .8), (4.1, Fs4, .75),
       (4.6, E4, .8), (5.1, D4, .9), (5.9, A3, .7), (6.4, D4, .85)]
save('intro-a.wav', master(sequence(evA, 8.0), 8.0))

# ---- Intro B (7s): shorter syncopated hook, ends on a warm open fifth ----
evB = [(0.1, A4, .9), (0.45, D5, 1.0), (1.2, Fs4, .7), (1.55, A4, .8),
       (1.9, E4, .85), (2.6, B4, .9), (3.3, D5, .95), (4.0, E4, .7),
       (4.35, Fs4, .8), (4.7, A4, .9), (5.4, D4, .9), (5.4, A4, .6)]
save('intro-b.wav', master(sequence(evB, 7.0), 7.0))

# ---- Outro A (12s): full family statement, resolves down to D ----
evO = [(0.1, D4, .8), (0.55, E4, .7), (1.0, Fs4, .8), (1.45, A4, .9),
       (2.1, B4, .85), (2.55, A4, .8), (3.05, Fs4, .85), (3.5, E4, .8),
       (4.0, D4, .9), (4.9, A4, .7), (5.35, Fs4, .75), (5.8, E4, .7),
       (6.3, D4, .85), (7.2, A3, .6), (7.2, D4, .7), (8.1, A3, .5), (8.1, D4, .6)]
save('outro-a.wav', master(sequence(evO, 12.0), 12.0))

# ---- Outro B (9s): sparse farewell, two soft cadences ----
evOB = [(0.15, A4, .8), (0.7, Fs4, .7), (1.5, E4, .75), (2.3, D4, .85),
        (3.6, B4, .6), (4.3, A4, .75), (5.0, Fs4, .7), (5.7, E4, .65), (6.4, D4, .8)]
save('outro-b.wav', master(sequence(evOB, 9.0), 9.0))

# ---- Bed (60s): seamless loop of the same harmony, slow pentatonic drift ----
dur = 60.0
n = int(SR * dur)
mix = np.zeros(n)
rng = np.random.default_rng(11)
notes = [D4, E4, Fs4, A4, B4, D5]
t0 = 0.0
while t0 < dur - 0.5:
    f = notes[int(rng.integers(0, len(notes)))]
    g = 0.35 + 0.25 * rng.random()
    p = pluck(f, 3.0, g)
    i0 = int(t0 * SR)
    mix[i0:i0 + len(p)] += p[:max(0, n - i0)]
    t0 += 1.6 + rng.random() * 1.4

# Pad chord cycle, all within the family
chords = [[D3, A3], [Fs3, B3], [E3, A3], [A3, D4]]
seg = dur / len(chords)
for ci, ch in enumerate(chords):
    i0 = int(ci * seg * SR)
    i1 = min(n, i0 + int(seg * SR))
    mix[i0:i1] += pad(ch, (i1 - i0) / SR) * 1.2

mix += ocean(dur, 0.045)

# Seamless loop: crossfade the tail into the head
xf = int(2.0 * SR)
tail = mix[-xf:].copy()
fo = np.linspace(1, 0, xf)
fi = np.linspace(0, 1, xf)
mix[-xf:] *= fo
mix[:xf] += tail[::-1] * fi

peak = np.max(np.abs(mix)) or 1
save('bed-loop.wav', (mix / peak * 0.85 * 32767).astype(np.int16))