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
# ---------------------------------------------------------------- Ember Street enemies and the Doorman (2 Dec 2026)
def env(n, pts, vals): return np.interp(n, pts, vals)
def noise(n, a=.2): return lp(rng.standard_normal(len(n)), a)
def at(buf, seg, start):
    i = int(start * SR); m = min(len(seg), len(buf) - i); buf[i:i + m] += seg[:m]; return buf

# Gutter Ghoul death: wet, throaty gurgle sinking down
n = t(.42); w, _ = sweep(190, 70, .42)
gurgle = w * (1 + .8 * np.sin(2 * np.pi * 23 * n)) * env(n, [0, .03, .42], [0, 1, 0])
save("ghoul_death", gurgle + noise(n, .12) * env(n, [0, .05, .3], [0, 2.2, 0]) * (1 + np.sin(2 * np.pi * 17 * n)), .5)

# Neon Moth death: electric fizzle, a bright zap that pops out
n = t(.22); w, _ = sweep(2400, 700, .22, "sq")
save("moth_death", w * np.exp(-n * 14) * .4 + rng.standard_normal(len(n)) * (rng.random(len(n)) > .7) * np.exp(-n * 22) * .6, .4)

# Smog Wraith: soft breathy hiss as it leaves smog
n = t(.6); save("wraith_smog", noise(n, env(n, [0, .3, .6], [.05, .25, .08])) * env(n, [0, .15, .6], [0, 1, 0]) * 3, .35)

# Bouncer plants his feet: deep grunt + stomp; then the charge: rumbling roar
n = t(.45); w, _ = sweep(95, 60, .45)
stomp = np.sin(2 * np.pi * np.cumsum(np.linspace(70, 35, len(n))) / SR) * np.exp(-n * 12)
save("bouncer_plant", w * (1 + .5 * np.sign(np.sin(2 * np.pi * 31 * n))) * env(n, [0, .05, .45], [0, .6, 0]) + stomp * 1.2 + noise(n, .3) * np.exp(-n * 30), .6)
n = t(.7); w, _ = sweep(80, 140, .7, "sq")
save("bouncer_charge", lp(w, .08) * env(n, [0, .1, .7], [0, 1, .2]) * 2 + noise(n, .06) * env(n, [0, .2, .7], [0, 3, 0]), .6)

# Doorman rope lash: whoosh then a sharp crack
n = t(.4); crack = np.zeros(len(n))
crack = at(crack, rng.standard_normal(int(.02 * SR)) * np.exp(-t(.02) * 200) * 3, .14)
save("doorman_lash", noise(n, env(n, [0, .13, .4], [.03, .5, .03])) * env(n, [0, .12, .16, .4], [0, 1.5, .3, 0]) + crack, .75)

# Door slam: a huge wooden door banging shut, low boom with a rattle
n = t(.9); boom = np.sin(2 * np.pi * np.cumsum(np.linspace(85, 38, len(n))) / SR) * np.exp(-n * 5)
rattle = noise(n, .25) * np.exp(-n * 9) * (1 + np.sign(np.sin(2 * np.pi * 26 * n)))
save("doorman_slam", boom * 1.5 + rattle * 1.2 + rng.standard_normal(len(n)) * np.exp(-n * 60) * .8, .85)

# Car toss: heavy whoosh of the thrown wreck
n = t(.55); save("doorman_toss", noise(n, env(n, [0, .3, .55], [.02, .2, .02])) * env(n, [0, .25, .55], [0, 3, 0]) + sweep(140, 60, .55)[0] * env(n, [0, .3, .55], [0, .4, 0]), .6)

# Car crash: metal crunch and glass
n = t(.6); metal = sum(np.sin(2 * np.pi * f * n) * np.exp(-n * d) for f, d in ((420, 9), (633, 11), (977, 14), (1390, 16)))
glass = rng.standard_normal(len(n)) * (rng.random(len(n)) > .8) * np.exp(-n * 12)
save("car_crash", noise(n, .3) * np.exp(-n * 10) * 3 + metal * .4 + glass * .7 + sweep(90, 40, .6)[0] * np.exp(-n * 8), .8)

# Guest list: the club door bursts open, a thump of bass music and a crowd roar
n = t(1.0); bass = np.zeros(len(n))
for k in range(4): bass = at(bass, np.sin(2 * np.pi * np.cumsum(np.linspace(110, 45, int(.18 * SR))) / SR) * np.exp(-t(.18) * 14), k * .24)
crowd = noise(n, .1) * env(n, [0, .2, 1.0], [0, 1, .3]) * (1 + .4 * np.sin(2 * np.pi * 3 * n)) * 2
save("doorman_summon", bass * 1.2 + crowd, .7)

# Phase 2: the neon sign breaks (glass + sparks), then the laser hum
n = t(.8); shards = rng.standard_normal(len(n)) * (rng.random(len(n)) > .6) * np.exp(-n * 6)
zz = np.sign(np.sin(2 * np.pi * 120 * n)) * (rng.random(len(n)) > .5) * np.exp(-n * 4) * .4
save("doorman_sign_break", shards + zz + sum(np.sin(2 * np.pi * f * n) * np.exp(-n * 9) for f in (2900, 3700, 4500)) * .3, .7)
n = t(.5); hum = np.sign(np.sin(2 * np.pi * 120 * n)) * .5 + np.sin(2 * np.pi * 240 * n) * .5
save("doorman_laser", hum * (1 + .3 * np.sin(2 * np.pi * 9 * n)) * env(n, [0, .05, .45, .5], [0, 1, 1, 0]), .3)

# Doorman death: a long falling roar, the door crashing down behind him
n = t(2.0); w, _ = sweep(160, 30, 2.0, "sq")
roar = lp(w, .06) * np.exp(-n * 1.4) * 2 + noise(n, .05) * np.exp(-n * 1.5) * 3
fall = np.zeros(len(n)); fall = at(fall, np.sin(2 * np.pi * np.cumsum(np.linspace(70, 30, int(.8 * SR))) / SR) * np.exp(-t(.8) * 5) * 1.5, 1.0)
save("doorman_death", roar + fall, .85)

print(sorted(f for f in os.listdir(OUT) if f.endswith(".wav")))
