"""Tight-cut engine following plugin cat-sat-loi 1.1.5 + QC ban tin 1.1.1 limits.
usage: cut.py spec.json  (spec: {name, src, tx, en, keep:[[s,e],...], drop:[[s,e],...], out})
"""
import sys, json, subprocess, numpy as np

PAD_BEFORE, PAD_AFTER = 0.06, 0.09      # cat-sat-loi padBeforeMs / padAfterMs
END_PAUSE, MID_PAUSE = 0.28, 0.14       # QC: end 0.22-0.35, mid 0.08-0.20
MAX_PAUSE = 0.32                        # cat-sat-loi maxPauseMs

spec = json.load(open(sys.argv[1], encoding="utf-8"))
tx = json.load(open(spec["tx"], encoding="utf-8"))
en = json.load(open(spec["en"]))
db = np.array(en["db"]); hop = en["hop"]
floor = float(np.percentile(db, 10)); thr = floor + 7

def inside(t, rngs):
    return any(s <= t < e for s, e in rngs)

words = []
gi = 0
for si, seg in enumerate(tx["segments"]):
    for wi, w in enumerate(seg["words"]):
        gi += 1
        mid = (w["s"] + w["e"]) / 2
        if inside(mid, spec["keep"]) and not inside(mid, spec.get("drop", [])):
            words.append({**w, "last_in_seg": wi == len(seg["words"]) - 1, "seg": si, "gi": gi})

def refine(w):
    # pull a stretched word end back to where voice energy actually stops
    i0, i1 = int(w["s"] / hop), int(w["e"] / hop)
    loud = np.where(db[i0:i1 + 1] > thr)[0]
    s, e = w["s"], w["e"]
    if e - s > 0.7:  # whisper stretched a word over noise/hum: keep only the syllable
        e = s + 0.45; i1 = int(e / hop)
        loud = np.where(db[i0:i1 + 1] > thr)[0]
    if len(loud):
        e = min(e, (i0 + loud[-1] + 1) * hop + 0.03)
        pass  # keep whisper's start: soft consonants sit below the energy gate
    return s, e

pieces = []
for w in words:
    s, e = refine(w)
    w["rs"], w["re"] = s, e
    def gap_has_voice(a, b):  # QC "lost": never drop a gap that still carries voice energy
        q = db[int(a / hop):int(b / hop)]
        return len(q) > 0 and (q > thr + 3).sum() * hop >= 0.10
    if pieces and w["gi"] == pieces[-1]["gi"] + 1 and (
            (w["seg"] - pieces[-1]["seg"] <= 1 and s - pieces[-1]["re"] <= MAX_PAUSE)
            or gap_has_voice(pieces[-1]["re"], s)):
        pieces[-1].update(re=e, src_e=w["e"], seg=w["seg"], last=w["last_in_seg"], gi=w["gi"])
    else:
        pieces.append({"rs": s, "re": e, "src_e": w["e"], "seg": w["seg"], "last": w["last_in_seg"], "gi": w["gi"]})

segs = []
for i, p in enumerate(pieces):
    a = p["rs"] - PAD_BEFORE
    b = p["re"] + PAD_AFTER
    segs.append([max(0, a), b, p["last"]])
# trim pause between pieces to target
out = []
for i, (a, b, last) in enumerate(segs):
    if out:
        pa, pb, plast = out[-1]
        target = END_PAUSE if plast else MID_PAUSE
        gap_after = PAD_AFTER + PAD_BEFORE
        if a < pb:  # overlapping -> merge
            out[-1][1] = max(pb, b); out[-1][2] = last; continue
        # we keep PAD_AFTER+PAD_BEFORE of air already; extend up to target
        extra = max(0, target - gap_after)
        out[-1][1] = pb + extra / 2
        a = a - extra / 2
    out.append([a, b, last])
# second pass: compress quiet runs (breaths / pauses) hidden inside whisper word spans
final = []
for a, b, _ in out:
    i0, i1 = int(a / hop), int(b / hop)
    q = db[i0:i1] <= thr
    cur = a; j = 0
    while j < len(q):
        if q[j]:
            k = j
            while k < len(q) and q[k]: k += 1
            ra, rb = (i0 + j) * hop, (i0 + k) * hop
            if rb - ra > 0.40 and ra > a + 0.1 and rb < b - 0.1:
                keep = 0.25  # one natural breath (QC end-pause 0.22-0.35)
                final.append([cur, ra + keep / 2]); cur = rb - keep / 2
            j = k
        else:
            j += 1
    final.append([cur, b])
# QC "tail": never cut while the voice still rings -> push ends out of loud frames (max 150 ms)
for i, sg in enumerate(final):
    lim = final[i + 1][0] - 0.02 if i + 1 < len(final) else sg[1] + 0.15
    t = sg[1]
    while t < min(sg[1] + 0.15, lim) and db[min(int(t / hop), len(db) - 1)] > thr:
        t += hop
    sg[1] = t + (0.03 if t > final[i][1] else 0)
    if i + 1 < len(final):
        sg[1] = min(sg[1], final[i + 1][0] - 0.02)
segs = [[round(a, 3), round(b, 3)] for a, b in final]
json.dump(segs, open(spec["out"] + ".segs.json", "w"))
total = sum(b - a for a, b in segs)
print(spec["name"], "pieces", len(segs), "dur", round(total, 2), "floor", round(floor, 1))
