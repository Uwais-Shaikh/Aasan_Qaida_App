import pydub, sys
from pydub import AudioSegment

sys.stdout.reconfigure(encoding='utf-8')
a1 = AudioSegment.from_file('recordings/SABAQ NO-14-1.mp3')
a2 = AudioSegment.from_file('recordings/SABAQ NO-14-2.mp3')
print(f"14-1 duration: {len(a1)/1000.0:.2f}s ({len(a1)/60000.0:.2f} min)")
print(f"14-2 duration: {len(a2)/1000.0:.2f}s ({len(a2)/60000.0:.2f} min)")
