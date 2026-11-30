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



# ---------------------------------------------------------------- enemies and boss
def sweep(f0, f1, d, shape="sin"):
    n = t(d); f = np.linspace(f0, f1, len(n)); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) if shape == "sin" else np.sign(np.sin(ph))), n


n = t(.12); save("enemy_hit", lp(rng.standard_normal(len(n)), .35) * np.exp(-n * 45) + sweep(300, 120, .12)[0] * np.exp(-n * 40) * .6, .5)
w, n = sweep(220, 60, .3); save("enemy_death", w * np.exp(-n * 12) + lp(rng.standard_normal(len(n)), .15) * np.exp(-n * 14) * .7, .55)
w, n = sweep(900, 600, .22, "sq"); save("crow_caw", w * np.exp(-n * 9) * (1 + .6 * np.sin(2 * np.pi * 38 * n)) * .5 + lp(rng.standard_normal(len(n)), .4) * np.exp(-n * 10) * .4, .45)
n = t(.6); w = np.sign(np.sin(2 * np.pi * 440 * n)) * (np.sin(2 * np.pi * 7 * n) > 0); save("boss_telegraph", w * np.interp(n, [0, .05, .55, .6], [0, 1, 1, 0]) * .5, .4)
n = t(.5); save("boss_sweep", lp(rng.standard_normal(len(n)), np.interp(n, [0, .2, .5], [.02, .5, .02])) * np.interp(n, [0, .18, .5], [0, 1, 0]) * 3 + sweep(160, 70, .5)[0] * np.exp(-n * 6) * .6)
caws = np.zeros(int(.9 * SR))
for k, st in enumerate((0, .18, .33, .52)):
    w, n = sweep(950 - k * 60, 620, .22, "sq"); seg = w * np.exp(-n * 9) * .5; i = int(st * SR); caws[i:i + len(seg)] += seg[:len(caws) - i]
save("boss_summon", caws, .55)
n = t(1.6); w, _ = sweep(140, 35, 1.6); save("boss_death", w * np.exp(-n * 1.6) + lp(rng.standard_normal(len(n)), .08) * np.exp(-n * 2) * 3, .85)

# ---------------------------------------------------------------- Mage tree
n = t(.25); save("mage_fireball_cast", lp(rng.standard_normal(len(n)), np.interp(n, [0, .25], [.05, .4])) * np.interp(n, [0, .05, .25], [0, 1, 0]) * 3, .55)
n = t(.7); save("mage_fire_explosion", lp(rng.standard_normal(len(n)), .12) * np.exp(-n * 6) * 3 + sweep(120, 40, .7)[0] * np.exp(-n * 7), .8)
n = t(1.0); hum = sum(np.sin(2 * np.pi * f * n) for f in (110, 165, 221)) * (1 + .3 * np.sin(2 * np.pi * 6 * n))
save("mage_necro_beam_loop", hum * .4 + lp(rng.standard_normal(len(n)), .3) * .2, .45)
w, n = sweep(200, 600, .5); save("mage_necro_summon", w * np.interp(n, [0, .1, .5], [0, 1, 0]) + lp(rng.standard_normal(len(n)), .1) * np.exp(-n * 5), .55)
n = t(.8); w = sweep(80, 40, .8)[0] * np.exp(-n * 4); bell = sum(np.sin(2 * np.pi * f * n) * np.exp(-n * 5) for f in (1046, 1568, 2093))
save("mage_necro_eat", w + np.concatenate([np.zeros(int(.25 * SR)), bell[:-int(.25 * SR)]]) * .5, .7)
n = t(.3); save("mage_flask_shatter", rng.standard_normal(len(n)) * np.exp(-n * 25) * (rng.random(len(n)) > .5) + sum(np.sin(2 * np.pi * f * n) * np.exp(-n * 20) for f in (2600, 3400, 4100)) * .4, .5)
w, n = sweep(500, 380, .8); save("mage_ghost_wail", w * (1 + .2 * np.sin(2 * np.pi * 5 * n)) * np.interp(n, [0, .2, .8], [0, 1, 0]) + lp(rng.standard_normal(len(n)), .2) * .15, .4)

# ---------------------------------------------------------------- pickups, slots and UI
n = t(.09); save("pickup_xp", np.sin(2 * np.pi * np.cumsum(np.linspace(1200, 1800, len(n))) / SR) * np.exp(-n * 30), .3)
parts = [np.sin(2 * np.pi * f * t(.07)) * np.exp(-t(.07) * 25) for f in (1975, 2637)]; save("pickup_coin", np.concatenate(parts), .35)
n = t(.5); save("slot_drop", sweep(110, 45, .5)[0] * np.exp(-n * 9) + lp(rng.standard_normal(len(n)), .1) * np.exp(-n * 12) * 1.5, .8)
n = t(.05); save("reel_tick", rng.standard_normal(len(n)) * np.exp(-n * 160) + np.sin(2 * np.pi * 1800 * n) * np.exp(-n * 120), .35)
n = t(.45); save("lever_pull", lp(rng.standard_normal(len(n)), .3) * np.interp(n, [0, .1, .25, .45], [0, 1, .2, 0]) + sweep(300, 150, .45)[0] * np.exp(-n * 8) * .3, .55)
notes = [523, 659, 784, 1046, 1318]
save("slot_win", np.concatenate([np.sign(np.sin(2 * np.pi * f * t(.09))) * np.exp(-t(.09) * 10) for f in notes]), .35)
save("slot_jackpot", np.concatenate([np.sign(np.sin(2 * np.pi * f * t(.07))) * np.exp(-t(.07) * 8) for f in notes * 3]), .35)
save("hero_slot_lose", np.concatenate([np.sin(2 * np.pi * f * t(.16)) * np.exp(-t(.16) * 6) for f in (392, 330, 262)]), .4)
save("ui_confirm", np.concatenate([np.sign(np.sin(2 * np.pi * f * t(.06))) * np.exp(-t(.06) * 20) for f in (784, 1175)]), .3)
save("rank_up", np.concatenate([np.sin(2 * np.pi * f * t(.12)) * np.exp(-t(.12) * 5) for f in (523, 659, 784, 1046)]) , .45)
print(sorted(f for f in os.listdir(OUT) if f.endswith(".wav")))
