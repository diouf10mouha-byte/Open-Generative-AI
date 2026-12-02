"""Mix for the discovery niche: voice + low tense music (ducked under the voice) + soft whooshes at scene changes."""
import json, os, subprocess
D = os.path.dirname(os.path.abspath(__file__))
tl = json.load(open(os.path.join(D, "timeline.json"), encoding="utf-8")); total = tl["total"]
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(D, "voice.wav"), "-i", os.path.join(D, "music.mp3"), "-filter_complex",
  "[0:a]aresample=44100,aformat=channel_layouts=stereo,asplit=2[v][sc];"
  f"[1:a]aresample=44100,aformat=channel_layouts=stereo,atrim=0:{total:.2f},volume=0.3,afade=t=out:st={total-2:.2f}:d=2[m];"
  "[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=25:release=350[md];"
  f"[v][md]amix=inputs=2:normalize=0,atrim=0:{total:.2f},alimiter=limit=0.95[out]",
  "-map", "[out]", "-ac", "2", os.path.join(D, "mix.wav")], check=True)
print("audio ok")
