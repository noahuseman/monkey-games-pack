"""The server's sounds, in the same 8-bit style as its art.

    python chiptune.py SOURCES

Effects are made here from square, triangle and noise waves. Jingles and the
announcer come from Kenney's CC0 "Short Music Jingles" and "Voiceover Pack",
downloaded as SOURCES/p2/pack.zip and SOURCES/p4/pack.zip, then run through
the same crunch. Writes the ogg files into ./ui; needs ffmpeg and numpy.
"""
import subprocess, sys, zipfile
from pathlib import Path
import numpy as np

RATE = 44100
OUT = Path(__file__).resolve().parent / "ui"

NOTES = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}


def hz(note):
    return 440.0 * 2 ** ((NOTES[note[:-1]] - 9) / 12 + int(note[-1]) - 4)


def steps(a):
    """Sixteen volume levels, as the old sound chips had."""
    return np.round(a * 15) / 15


def shape(n, hold=0.6):
    """Full for a while, then falling away in steps."""
    t = np.linspace(0, 1, n, endpoint=False)
    return steps(np.clip((1 - t) / (1 - hold), 0, 1))


def square(freq, seconds, duty=0.5, hold=0.6):
    n = int(RATE * seconds)
    f = np.broadcast_to(np.asarray(freq, float), (n,)) if np.ndim(freq) == 0 else freq[:n]
    phase = np.cumsum(f) / RATE
    return np.where(phase % 1 < duty, 1.0, -1.0) * shape(n, hold)


def triangle(freq, seconds, hold=0.6):
    n = int(RATE * seconds)
    f = np.full(n, freq, float) if np.ndim(freq) == 0 else freq[:n]
    wave = 1 - 4 * np.abs((np.cumsum(f) / RATE) % 1 - 0.5)
    return np.round(wave * 7) / 7 * shape(n, hold)


def noise(seconds, pitch, hold=0.0, seed=5):
    """Random values held for a few samples: the lower the pitch, the grittier."""
    n = int(RATE * seconds)
    rng = np.random.default_rng(seed)
    rates = np.full(n, pitch, float) if np.ndim(pitch) == 0 else pitch[:n]
    at = (np.cumsum(rates) / RATE).astype(int)
    return rng.choice([-1.0, 1.0], at[-1] + 1)[at] * shape(n, hold)


def sweep(a, b, seconds):
    return np.geomspace(a, b, int(RATE * seconds))


def run(notes, each, last=None, duty=0.5):
    parts = [square(hz(n), each, duty, 0.7) for n in notes.split()]
    if last:
        parts[-1] = square(hz(notes.split()[-1]), last, duty, 0.3)
    return np.concatenate(parts)


def mix(*waves):
    out = np.zeros(max(len(w) for w in waves))
    for w in waves:
        out[:len(w)] += w
    return out


def save(name, wave, peak):
    wave = wave * (peak / np.abs(wave).max())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "1", "-ar", str(RATE), "-i", "pipe:0",
                    "-c:a", "libvorbis", "-q:a", "5", str(OUT / f"{name}.ogg")],
                   input=wave.astype(np.float32).tobytes(), check=True)


# -------------------------------------------------- the recorded sources

def crunch(a, rate, levels):
    """Fewer samples and fewer volume steps."""
    held = (np.arange(len(a)) * rate // RATE) * RATE // rate
    return np.round(a[held] / np.abs(a).max() * levels) / levels


def load(z, path):
    name = next(n for n in z.namelist() if ("/" + n).endswith("/" + path + ".ogg"))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-ac", "1", "-ar", str(RATE), "-f", "f32le", "pipe:1"],
                         input=z.read(name), capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).astype(float)
    loud = np.nonzero(np.abs(a) > 0.01 * np.abs(a).max())[0]
    return a[loud[0]:loud[-1] + 1]


def main(sources):
    jingles = zipfile.ZipFile(sources / "p2/pack.zip")
    voices = zipfile.ZipFile(sources / "p4/pack.zip")

    def jingle(n, peak=0.4):
        a = crunch(load(jingles, "jingles_NES%02d" % n), 22050, 24)
        return a * peak

    def voice(word, peak=0.6):
        return crunch(load(voices, "Female/" + word), 7350, 12) * peak

    def then(first, second):
        return np.concatenate([first, np.zeros(int(RATE * 0.06)), second])

    save("click", square(hz("E6"), 0.028, 0.25, 0.3), 0.22)
    save("open", run("C5 E5 G5 C6", 0.028, duty=0.25), 0.25)
    save("page", mix(noise(0.05, 5000), np.concatenate([np.zeros(2600), noise(0.05, 8000)])), 0.25)
    save("error", run("A#2 F#2", 0.085), 0.3)
    save("success", run("A5 E6", 0.06, 0.16, 0.25), 0.25)
    save("queue_join", run("G4 C5 E5 G5", 0.045, 0.12), 0.28)
    save("queue_leave", run("G5 E5 C5 G4", 0.045, 0.12), 0.28)
    save("tick", square(hz("A5"), 0.035, 0.5, 0.4), 0.22)
    save("teleport", square(sweep(180, 1500, 0.28) * (1 + 0.25 * (np.arange(int(RATE * 0.28)) // 900 % 2)),
                            0.28, 0.25, 0.5), 0.25)
    save("spectate", triangle(np.concatenate([sweep(330, 990, 0.16), sweep(990, 660, 0.14)]), 0.3), 0.45)
    save("elimination", mix(noise(0.32, sweep(9000, 700, 0.32)), 0.7 * square(sweep(420, 60, 0.3), 0.3)), 0.34)
    save("coins", run("B5 E6", 0.065, 0.32), 0.25)
    save("crate_start", mix(noise(0.3, sweep(600, 7000, 0.3), 0.7), 0.8 * square(sweep(90, 260, 0.3), 0.3)), 0.3)
    save("crate_stop", mix(noise(0.07, 2200), 0.9 * square(sweep(330, 160, 0.09), 0.09)), 0.34)
    save("crate_win", run("C5 E5 G5 C6 E5 G5 C6 E6 G6", 0.055, 0.45, 0.25), 0.28)

    for n in "12345":
        save("count_" + n, mix(voice(n), 0.25 * square(hz("A5"), 0.05)), 0.65)
    save("go", mix(voice("go"), 0.25 * square(hz("A6"), 0.12)), 0.65)
    save("final_round", voice("final_round"), 0.65)
    save("match_found", jingle(9), 0.4)
    save("round_won", jingle(3), 0.4)
    save("round_lost", jingle(15), 0.4)
    save("match_won", then(jingle(12), voice("you_win")), 0.65)
    save("match_lost", then(jingle(11), voice("you_lose")), 0.65)
    save("level_up", then(jingle(5), voice("level_up")), 0.65)
    save("achievement", then(jingle(6), voice("congratulations")), 0.65)
    save("new_record", then(jingle(8), voice("new_highscore")), 0.65)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
