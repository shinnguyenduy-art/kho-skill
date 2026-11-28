"""Fill CapCut-required fields in a generated draft's draft_meta_info.json (copied from a real 9.7 draft)."""
import sys, json, time, os, uuid
ref = json.load(open("E:/capcut/CapCut Drafts/1118/draft_meta_info.json", encoding="utf-8"))
# pycapcut ships the same draft_id / content id in every draft -> CapCut can't tell them apart.
# Reuse the id CapCut's index already gave this folder, else mint a fresh one.
IDX = os.environ["LOCALAPPDATA"] + "/CapCut/User Data/Projects/com.lveditor.draft/root_meta_info.json"
known = {}
try:
    for x in json.load(open(IDX, encoding="utf-8")).get("all_draft_store", []):
        known[os.path.normcase(os.path.normpath(x.get("draft_fold_path", "")))] = x.get("draft_id")
except Exception:
    pass
for name in sys.argv[1:]:
    d = f"E:/capcut/CapCut Drafts/{name}"
    p = f"{d}/draft_meta_info.json"
    m = json.load(open(p, encoding="utf-8"))
    for k, v in ref.items():
        if k not in m: m[k] = v
    now = int(time.time() * 1e6)
    content = json.load(open(f"{d}/draft_content.json", encoding="utf-8"))
    did = known.get(os.path.normcase(os.path.normpath(d))) or str(uuid.uuid4()).upper()
    m["draft_id"] = did
    content["id"] = str(uuid.uuid4()).upper()
    json.dump(content, open(f"{d}/draft_content.json", "w", encoding="utf-8"), ensure_ascii=False)
    # CapCut 9.x keeps the live timeline in Timelines/<id>/ + project.json (as in real drafts)
    tid = content["id"]
    os.makedirs(f"{d}/Timelines/{tid}", exist_ok=True)
    json.dump(content, open(f"{d}/Timelines/{tid}/draft_content.json", "w", encoding="utf-8"), ensure_ascii=False)
    now_us = int(time.time() * 1e6)
    proj = {"config": {"color_space": -1, "hdr_vivid": False, "mixed_track_mode_on": False,
                       "render_index_track_mode_on": False, "use_float_render": False},
            "create_time": now_us, "id": str(uuid.uuid4()).upper(), "main_timeline_id": tid,
            "timelines": [{"create_time": now_us, "id": tid, "is_marked_delete": False,
                           "name": "Dòng thời gian 01", "update_time": now_us}],
            "update_time": now_us, "version": 0}
    json.dump(proj, open(f"{d}/Timelines/project.json", "w", encoding="utf-8"), ensure_ascii=False)
    m.update(draft_fold_path=d, draft_name=name, draft_root_path="E:\\capcut\\CapCut Drafts",
             draft_removable_storage_device="E:", tm_draft_create=now, tm_draft_modified=now,
             tm_duration=content.get("duration", 0), draft_cover="",
             tm_draft_cloud_entry_id=-1)
    json.dump(m, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    print("meta ok", name, content.get("duration"))
