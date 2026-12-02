"""Balance table (docs/plan_balance.md): plays headless, muted smoke runs for every hero x profile x bot
and prints one summary table. Only the table is printed; each run's log goes to a temp folder.

    py -3 tools/balance_runs.py [--runs 2] [--jobs 6] [--heroes mage,paladin,demon_butler]
                                [--profiles p0,p1] [--bots novice,decent] [--district ember_street] [--extra "..."]
Needs Godot 4.7 from winget (or set GODOT). Every Godot process it starts is closed before it returns.
"""
import argparse, glob, os, re, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def godot():
    if os.environ.get("GODOT"): return os.environ["GODOT"]
    hits = glob.glob(os.path.join(os.environ["LOCALAPPDATA"], "Microsoft", "WinGet", "Packages",
                                  "GodotEngine.GodotEngine_*", "Godot_v4.*_win64_console.exe"))
    if not hits: sys.exit("Godot not found: set GODOT")
    return sorted(hits)[-1]


def one(cfg, log_dir, exe, extra, timeout):
    hero, prof, bot, k, district = cfg
    args = [exe, "--headless", "--audio-driver", "Dummy", "--path", ROOT, "--fixed-fps", "60", "--", "--smoke",
            f"--smoke-hero={hero}", f"--smoke-profile={prof}", f"--smoke-bot={bot}"] + extra
    if district != "ember_street": args.append(f"--smoke-district={district}")
    log = os.path.join(log_dir, f"{hero}_{prof}_{bot}_{k}.log")
    with open(log, "w", encoding="utf-8", errors="replace") as f:
        try:
            subprocess.run(args, stdout=f, stderr=subprocess.STDOUT, timeout=timeout)
        except subprocess.TimeoutExpired:
            pass                                  # subprocess.run kills the process on timeout
    text = open(log, encoding="utf-8", errors="replace").read()
    r = re.search(r"smoke result: won=(\w+) time=(\d+)", text)
    bs = re.search(r"smoke boss_start t=(\d+)", text); be = re.search(r"smoke boss_end t=(\d+)", text)
    return dict(cfg=cfg, done=bool(r), won=bool(r) and r.group(1) == "true", time=int(r.group(2)) if r else None,
                boss_start=int(bs.group(1)) if bs else None, boss_end=int(be.group(1)) if be else None,
                errors=text.count("SCRIPT ERROR"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=2); ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--heroes", default="mage,paladin,demon_butler"); ap.add_argument("--profiles", default="p0,p1")
    ap.add_argument("--bots", default="novice,decent"); ap.add_argument("--district", default="ember_street")
    ap.add_argument("--extra", default=""); ap.add_argument("--timeout", type=int, default=900)
    a = ap.parse_args()
    cfgs = [(h, p, b, k, a.district) for h in a.heroes.split(",") for p in a.profiles.split(",")
            for b in a.bots.split(",") for k in range(a.runs)]
    log_dir = tempfile.mkdtemp(prefix="balance_"); exe = godot(); t0 = time.time()
    with ThreadPoolExecutor(a.jobs) as pool:
        res = list(pool.map(lambda c: one(c, log_dir, exe, a.extra.split(), a.timeout), cfgs))
    print(f"{len(res)} runs in {time.time() - t0:.0f}s, logs in {log_dir}")
    print(f"{'hero':13} {'prof':4} {'bot':7} {'wins':>5} {'death (s)':>16} {'boss fight (s)':>16} {'died to boss':>12} {'err':>4}")
    groups = {}
    for r in res: groups.setdefault(r["cfg"][:3], []).append(r)
    for (h, p, b), rs in groups.items():
        wins = sum(r["won"] for r in rs)
        deaths = [r["time"] for r in rs if r["done"] and not r["won"]]
        fights = [r["boss_end"] - r["boss_start"] for r in rs if r["boss_end"] is not None]
        to_boss = sum(1 for r in rs if r["done"] and not r["won"] and r["boss_start"] is not None)
        fmt = lambda xs: "-" if not xs else f"{min(xs)}-{max(xs)} (avg {sum(xs) // len(xs)})"
        unfinished = sum(not r["done"] for r in rs)
        print(f"{h:13} {p:4} {b:7} {wins:>2}/{len(rs):<2} {fmt(deaths):>16} {fmt(fights):>16} {to_boss:>12} "
              f"{sum(r['errors'] for r in rs):>4}" + (f"  ({unfinished} timed out)" if unfinished else ""))


if __name__ == "__main__":
    main()
