"""Hero attack sounds, synthesized (no samples): 44.1 kHz 16-bit mono WAV."""
import os, wave
import numpy as np

SR = 44100; rng = np.random.default_rng(9)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "art", "sfx")


def t(d): return np.arange(int(d * SR)) / SR


def lp(x, a):
    y = np.zeros_like(x); s = 0.0; a = np.broadcast_to(a, x.shape)
    for i in range(len(x)): s += a[i] * (x[i] - s); y[i] = s
    return y


def save(name, x, vol=.85):
    x = x / (np.max(np.abs(x)) + 1e-9) * vol; f = int(.004 * SR); x[-f:] *= np.linspace(1, 0, f)
    os.makedirs(OUT, exist_ok=True)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())


def pad(x, n): return np.pad(x, (0, max(0, n - len(x))))


# Paladin holy cleave: heavy whoosh + bright bell partials
n = t(.6)
whoosh = lp(rng.standard_normal(len(n)), np.interp(n, [0, .12, .6], [.02, .3, .02])) * np.interp(n, [0, .08, .25, .6], [0, 1, .4, 0])
bell = sum(a * np.sin(2 * np.pi * f * n) * np.exp(-n * d) for f, a, d in [(880, 1, 5), (1320, .6, 6), (2217, .35, 8), (3520, .2, 11)])
bell = np.concatenate([np.zeros(int(.06 * SR)), bell[:-int(.06 * SR)]])
save("paladin_holy_cleave", whoosh * 2.2 + bell * .5)

# Mage rune bolt: rising zap with a glassy shimmer
n = t(.28); f = np.linspace(500, 1900, len(n))
zap = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .5 + np.sin(2 * np.pi * np.cumsum(f * 2.01) / SR) * .5
save("mage_rune_bolt", zap * np.exp(-n * 9) * (1 + .4 * np.sin(2 * np.pi * 30 * n)), .55)

# Mage rune impact: sparkle pop
n = t(.35)
pop = rng.standard_normal(len(n)) * np.exp(-n * 60) * .8
sp = sum(np.sin(2 * np.pi * f * n) * np.exp(-n * 14) * a for f, a in [(1568, .6), (2093, .5), (2637, .4)])
save("mage_rune_impact", pop + sp, .6)

# Demon hellfire: low roar + crackle, swelling then settling
n = t(.9)
roar = lp(rng.standard_normal(len(n)), .05) * np.interp(n, [0, .15, .9], [0, 1, .3]) * 5
crack = (rng.random(len(n)) > .9965) * rng.standard_normal(len(n)) * 1.2
crack = np.convolve(crack, np.exp(-np.arange(200) / 30), "same")
thump = np.sin(2 * np.pi * np.cumsum(np.linspace(90, 45, len(n))) / SR) * np.exp(-n * 7) * .9
save("demon_hellfire", roar + crack + thump)

# Dummy hit: dull straw thud
n = t(.16)
save("dummy_hit", np.sin(2 * np.pi * np.cumsum(np.linspace(180, 70, len(n))) / SR) * np.exp(-n * 30)
     + lp(rng.standard_normal(len(n)), .2) * np.exp(-n * 40) * .8, .6)

# Hero select chime
parts = [np.sign(np.sin(2 * np.pi * f * t(.08))) * np.exp(-t(.08) * 20) for f in (659, 988)]
save("ui_select", np.concatenate(parts), .35)
print(sorted(os.listdir(OUT)))
