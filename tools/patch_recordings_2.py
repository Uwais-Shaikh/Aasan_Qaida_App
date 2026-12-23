import subprocess
import os

print("Creating sheen_part.mp3...")
subprocess.run(['ffmpeg', '-y', '-i', 'recordings/ORIG_SABAQ_NO-2-2.mp3', '-ss', '6.50', '-to', '24.40', '-c:a', 'libmp3lame', '-q:a', '2', 'tools/sheen_part.mp3'], check=True, capture_output=True)

# Concat 2-1 orig and sheen_part
print("Assembling SABAQ NO-2-1.mp3...")
concat_list = 'tools/concat_2_1.txt'
with open(concat_list, 'w', encoding='utf-8') as f:
    f.write("file '../recordings/ORIG_SABAQ_NO-2-1.mp3'\nfile 'sheen_part.mp3'\n")

subprocess.run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', concat_list, '-c', 'copy', 'recordings/SABAQ NO-2-1.mp3'], check=True, capture_output=True)

# 2. Create 2-2 patched:
# 2-2 intro (0 to 6.45) + 2-2 body (24.40 to end)
print("Creating p2_intro and p2_body...")
subprocess.run(['ffmpeg', '-y', '-i', 'recordings/ORIG_SABAQ_NO-2-2.mp3', '-to', '6.45', '-c:a', 'libmp3lame', '-q:a', '2', 'tools/p2_intro.mp3'], check=True, capture_output=True)
subprocess.run(['ffmpeg', '-y', '-i', 'recordings/ORIG_SABAQ_NO-2-2.mp3', '-ss', '24.40', '-c:a', 'libmp3lame', '-q:a', '2', 'tools/p2_body.mp3'], check=True, capture_output=True)

print("Assembling SABAQ NO-2-2.mp3...")
concat_list2 = 'tools/concat_2_2.txt'
with open(concat_list2, 'w', encoding='utf-8') as f:
    f.write("file 'p2_intro.mp3'\nfile 'p2_body.mp3'\n")

subprocess.run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', concat_list2, '-c', 'copy', 'recordings/SABAQ NO-2-2.mp3'], check=True, capture_output=True)

print("SUCCESS: 2-1 and 2-2 assembled!")
