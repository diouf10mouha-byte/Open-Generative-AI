"""Mystery mix: voice + dark ambience (ducked under the voice) + cinematic SFX at the page's cues -> mix.wav."""
import json, os, subprocess
D = os.path.dirname(os.path.abspath(__file__))
tl = json.load(open(os.path.join(D, "timeline.json"), encoding="utf-8")); total = tl["total"]
cues = json.load(open(os.path.join(D, "cues.json"), encoding="utf-8"))
GAIN = {"boom": 0.7, "heartbeat": 0.8, "typewriter": 0.45, "whoosh": 0.35}
inputs = ["-i", os.path.join(D, "voice.wav"), "-i", os.path.join(D, "music.mp3")]
filt = ["[0:a]aresample=44100,aformat=channel_layouts=stereo,asplit=2[v][sc]",
        f"[1:a]aresample=44100,aformat=channel_layouts=stereo,atrim=0:{total:.2f},volume=0.45,afade=t=in:d=1.5,afade=t=out:st={total-2.5:.2f}:d=2.5[m]",
        "[m][sc]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=500[md]"]
# booms/whooshes: full at the start and the end, very quiet in between
start_end = tl["lines"][1]["start"] - .4, tl["lines"][-1]["start"] - .6
def gain(c):
    g = GAIN[c["fx"]]
    if c["fx"] in ("boom", "whoosh") and start_end[0] < c["t"] < start_end[1]: g *= 0.15
    return g
labels, n = [], 2
for c in cues:
    if c["fx"] not in GAIN: continue
    inputs += ["-i", os.path.join(D, "sfx", c["fx"] + ".mp3")]; ms = max(0, int(c["t"] * 1000))
    filt.append(f"[{n}:a]aresample=44100,aformat=channel_layouts=stereo,volume={gain(c):.3f},adelay={ms}|{ms}[s{n}]"); labels.append(f"[s{n}]"); n += 1
filt.append(f"[v][md]{''.join(labels)}amix=inputs={2+len(labels)}:normalize=0,atrim=0:{total:.2f},alimiter=limit=0.95[out]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt), "-map", "[out]", "-ac", "2", os.path.join(D, "mix.wav")], check=True)
print("audio ok:", len(labels), "sfx")
