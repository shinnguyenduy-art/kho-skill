import json, sys, os, glob, re, time
base = "E:/capcut/CapCut Drafts"
for name in sys.argv[1:]:
    d = f"{base}/{name}"
    cands = glob.glob(f"{d}/Timelines/*/draft_content.json") + [f"{d}/draft_content.json"]
    p = max(cands, key=os.path.getmtime)
    c = json.load(open(p, encoding="utf-8"))
    print(f"===== {name}  [{time.strftime('%H:%M:%S', time.localtime(os.path.getmtime(p)))}] {p[len(d):]}  dur={c['duration']/1e6:.3f}")
    mats = {m["id"]: m for k in ("videos", "audios", "texts") for m in c["materials"][k]}
    for t in c["tracks"]:
        segs = t["segments"]
        if t["type"] == "video":
            for s in segs:
                tr, sr = s["target_timerange"], s.get("source_timerange") or {}
                pth = mats.get(s["material_id"], {}).get("path", "")
                print(f"  V[{t.get('name')}] {tr['start']/1e6:7.3f}+{tr['duration']/1e6:6.3f} src {sr.get('start',0)/1e6:7.3f} {os.path.basename(pth)} vol={s.get('volume')}")
        elif t["type"] == "text":
            print(f"  T[{t.get('name')}] " + " | ".join(
                f"{s['target_timerange']['start']/1e6:.2f}+{s['target_timerange']['duration']/1e6:.2f} " +
                (re.search(r'"text":"([^"]*)"', mats[s['material_id']].get('content', '')) or [None, '?'])[1][:22]
                for s in segs))
        else:
            print(f"  A[{t.get('name')}] n={len(segs)} " + " ".join(f"{s['target_timerange']['start']/1e6:.2f}" for s in segs[:12]))
