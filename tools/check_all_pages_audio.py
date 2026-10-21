import json

with open("web/data/content.js", "r", encoding="utf-8") as f:
    c_txt = f.read()
    qaida_data = json.loads(c_txt.replace("window.QAIDA = ", "").rstrip(";\n"))

qaida_pages = [p["page"] for p in qaida_data["pages"]]
print("Page numbers in content.js:", qaida_pages)
print("Count of pages in content.js:", len(qaida_pages))

with open("web/data/audio.js", "r", encoding="utf-8") as f:
    a_txt = f.read()
    # extract QAIDA_AUDIO
    import re
    m_audio = re.search(r'window\.QAIDA_AUDIO\s*=\s*(\{.*?\});', a_txt)
    m_rules = re.search(r'window\.QAIDA_RULES\s*=\s*(\{.*?\});', a_txt)
    audio_map = json.loads(m_audio.group(1)) if m_audio else {}
    rules_map = json.loads(m_rules.group(1)) if m_rules else {}

print(f"Total audio tracks mapped: {len(audio_map)}")
print(f"Total rules mapped: {len(rules_map)}")

# Now check each page in content.js for whether its items have audio:
for p in qaida_data["pages"]:
    pno = p["page"]
    total_items = 0
    items_with_audio = 0
    tracks_used = set()
    for b in p["blocks"]:
        if b["type"] == "section":
            total_items += len(b["items"])
            for it in b["items"]:
                # check if it has 'a'
                a = it.get("a", {})
                for mode, ref in a.items():
                    track_key, idx = ref[0], ref[1]
                    tracks_used.add(track_key)
                    if track_key in audio_map and idx < audio_map[track_key]:
                        items_with_audio += 1
                        break
    rule_status = [f"{t}:rule={rules_map.get(t, False)}" for t in tracks_used]
    print(f"Page {pno:2d}: {total_items:3d} items | with audio: {items_with_audio:3d} | tracks: {tracks_used} | rules: {rule_status}")
