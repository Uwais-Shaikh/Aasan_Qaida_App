"""Search all tracks in content/tracks.json for target words.
"""
import json, sys

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
with open('content/tracks.json', 'r', encoding='utf-8') as f:
    tracks = json.load(f)

# Build inverted index: word -> list of (track, idx)
index = {}
for trk, items in tracks.items():
    for idx, it in enumerate(items):
        t = it['t'].strip()
        index.setdefault(t, []).append((trk, idx))

print(f"Total unique words in all tracks: {len(index)}")

# Check Page 51 Misaalen
p51_words = ["عَادًا", "كُنْتُ", "عَامٍ", "فَمَنْ", "مَرَضٌ", "عِنْدَ", "غِشَاوَةٌ", "مِنْهُ"]
print("\n--- Page 51 Misaalen Matches ---")
for w in p51_words:
    matches = index.get(w, [])
    print(f"  {w:10s}: {matches}")

# Check Takhti 13 Mashq words
t13_mashq = ["فَمَنْ نَّكَثَ", "بَرْدًا وَّلَا شَرَابًا", "مِنْ وَّرَائِهِمْ", "فَلَنْ نَّزِيْدَكُمْ", "كُلٌّ لَّهٗ", "مِنْ لَّدُنْهُ", "مِنْ لَّبَنٍ"]
print("\n--- Takhti 13 Mashq Matches ---")
for w in t13_mashq:
    matches = index.get(w, [])
    print(f"  {w:20s}: {matches}")

# Check Page 35 Test & Mashq
p35_test = ["بَ", "بٰ", "بَا", "بِ", "بٖ", "بِيْ", "بَيْ", "بُ", "بُٗ", "بُوْ", "بَوْ", "جِ", "جِيْ", "جَيْ"]
print("\n--- Page 35 Test Matches ---")
for w in p35_test:
    matches = index.get(w, [])
    print(f"  {w:8s}: {matches[:2]}")
