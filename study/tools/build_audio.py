#!/usr/bin/env python3
"""Build the bilingual audio cheat sheet (pt-BR, then en-US) from a paired script.

The voice is Kokoro, an offline neural voice. No text leaves this machine.
Every sentence is its own clip, so each pause has an exact length.
English exam terms inside a Portuguese sentence are spoken in English by the same voice.

One-time setup (use Python 3.12 or 3.13):
  uv venv .venv-audio --python 3.12
  uv pip install --python .venv-audio/Scripts/python.exe kokoro-onnx soundfile numpy
  Put kokoro-v1.0.onnx (325 MB) and voices-v1.0.bin (28 MB) in one folder. Get them from
  https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
  ffmpeg with libmp3lame must be on PATH.

Example:
  .venv-audio/Scripts/python.exe -I study/tools/build_audio.py \\
      --script study/audio/cheatsheet-script.pt-en.txt \\
      --out study/audio/ccdv-f-cheatsheet-pt-en.mp3 \\
      --models <folder with the two model files> --cache <folder for the clips>

Script syntax: see the header of study/audio/cheatsheet-script.pt-en.txt.
Clips are cached by their phonemes, so a small edit re-speaks only the changed sentences.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

SR = 24000  # Kokoro output rate
# Filters that run before the loudness stage, and the true-peak ceiling in dB.
# They keep the peaks of the plosives under control, so the mp3 does not clip after encoding.
PRE_FILTER = (
    "highpass=f=60,"
    "acompressor=threshold=0.1:ratio=2.5:attack=5:release=80:makeup=1.5,"
    "alimiter=limit=0.8:attack=3:release=30:level=false"
)
TRUE_PEAK = -2.0
# A last limiter after the loudness stage leaves room for the overshoot that the mp3 encoder adds.
POST_FILTER = "alimiter=limit=0.7:attack=2:release=20:level=false"
MODEL_FILE = "kokoro-v1.0.onnx"
VOICES_FILE = "voices-v1.0.bin"

# Pause lengths in seconds. Long on purpose: the listener needs time to take each idea in.
PAUSE = {
    "sentence": 0.85,  # after a sentence
    "colon": 0.60,  # after a colon or a semicolon
    "item": 0.55,  # after a list item
    "heading": 1.10,  # after a short opening line such as "Reflexo um."
    "lang": 1.80,  # between the Portuguese part and the English part
    "block": 2.60,  # between paragraphs
    "section": 4.00,  # before a new section (the chime comes after this gap)
    "after_title": 1.60,  # after a section title
    "between_titles": 0.80,  # between the Portuguese title and the English title
    "after_chime": 0.70,
}

# How English words are said. Applied to English text and to {English terms}.
EN_LEXICON = [
    (r"\bCCDV-F\b", "C C D V F"),
    (r"\bCLAUDE\.md\b", "CLAUDE dot M D"),
    (r"\bPreToolUse\b", "pre tool use"),
    (r"\bPostToolUse\b", "post tool use"),
    (r"\bOAuth\b", "O Auth"),
    (r"\bAPIs\b", "A P Is"),
    (r"\bAPI\b", "A P I"),
    (r"\bSDKs\b", "S D Ks"),
    (r"\bSDK\b", "S D K"),
    (r"\bMCPs\b", "M C Ps"),
    (r"\bMCP\b", "M C P"),
    (r"\bHTTP\b", "H T T P"),
    (r"\bCI\b", "C I"),
    (r"\bAWS\b", "A W S"),
    (r"\bIDs\b", "I Ds"),
    (r"\bID\b", "I D"),
    (r"\bstdio\b", "standard I O"),
    (r"\bbackoff\b", "back off"),
    (r"\bsubagents\b", "sub agents"),
    (r"\bsubagent\b", "sub agent"),
    (r"\bread\b", "reed"),  # always the present tense in this script
]
EN_LEXICON = [(re.compile(p), r) for p, r in EN_LEXICON]


def expand_en(text: str) -> str:
    for rx, rep in EN_LEXICON:
        text = rx.sub(rep, text)
    text = text.replace("_", " ")
    text = re.sub(r"(?<=\w)-(?=\w)", " ", text)
    text = re.sub(r"\bid\b", "I D", text)
    return re.sub(r"\s+", " ", text).strip()


def expand_pt(text: str) -> str:
    text = text.replace("—", ",").replace("–", ",")
    return re.sub(r"\s+", " ", text).strip()


# ---------------------------------------------------------------- script parsing

PART_RE = re.compile(r"^(PT|EN):\s*(.*)$")
SILENCE_RE = re.compile(r"\[\[\s*([0-9.]+)\s*s\s*\]\]")
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?:;])\s+")


def parse_script(path: Path) -> list[dict]:
    """Return a list of items: section, mark, pause, or block (with PT and/or EN text)."""
    items: list[dict] = []
    block: dict = {}
    last = None

    def flush():
        nonlocal block, last
        if block:
            items.append({"kind": "block", **block})
        block, last = {}, None

    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            flush()
            continue
        if raw[:1] == "#":
            continue
        if raw[:1].isspace():
            if last is None:
                raise SystemExit(f"{path}:{number}: a continuation line needs a PT: or EN: line before it")
            block[last] += " " + raw.strip()
            continue
        match = PART_RE.match(raw)
        if match:
            lang, text = match.groups()
            if lang in block:
                flush()
            block[lang] = text.strip()
            last = lang
            continue
        flush()
        if raw.startswith("@section"):
            body = raw[len("@section"):].strip()
            if "|" not in body:
                raise SystemExit(f"{path}:{number}: @section needs 'PT title | EN title'")
            pt, en = (x.strip() for x in body.split("|", 1))
            items.append({"kind": "section", "PT": pt, "EN": en})
        elif raw.startswith("@mark"):
            items.append({"kind": "mark", "title": raw[len("@mark"):].strip()})
        elif raw.startswith("@pause"):
            items.append({"kind": "pause", "seconds": float(raw[len("@pause"):].strip())})
        else:
            raise SystemExit(f"{path}:{number}: cannot read this line: {raw[:60]!r}")
    flush()
    return items


def split_utterances(text: str) -> list[dict]:
    """Split one PT or EN paragraph into clips and silences, each with the pause that follows."""
    out: list[dict] = []
    pieces = SILENCE_RE.split(text)  # text, seconds, text, seconds, ...
    for index, piece in enumerate(pieces):
        if index % 2 == 1:
            out.append({"kind": "silence", "seconds": float(piece)})
            continue
        piece = piece.strip()
        if not piece:
            continue
        for sentence in SENTENCE_SPLIT_RE.split(piece):
            sentence = sentence.strip()
            if not sentence:
                continue
            end = sentence[-1]
            closing = "colon" if end in ":;" else "sentence"
            if "|" in sentence:
                parts = [p.strip() for p in sentence.split("|") if p.strip()]
                for number, part in enumerate(parts):
                    last = number == len(parts) - 1
                    if not last and part[-1] not in ",.;:!?":
                        part += ","
                    out.append({"kind": "clip", "text": part, "pause": closing if last else "item"})
            else:
                out.append({"kind": "clip", "text": sentence, "pause": closing})
    return out


# ---------------------------------------------------------------- phonemes

def split_runs(text: str, main_lang: str) -> list[list[str]]:
    """Split a paragraph into [lang, text] runs. {braces} mark English inside Portuguese."""
    runs: list[list[str]] = []
    position = 0
    for match in re.finditer(r"\{([^{}]*)\}", text):
        if match.start() > position:
            runs.append([main_lang, text[position:match.start()]])
        runs.append(["en-us", match.group(1)])
        position = match.end()
    if position < len(text):
        runs.append([main_lang, text[position:]])
    # Move punctuation that opens a run onto the run before it, so the voice sees "word," not ", word".
    cleaned: list[list[str]] = []
    for lang, chunk in runs:
        if cleaned:
            lead = re.match(r"^\s*([,.;:!?…]+)", chunk)
            if lead:
                cleaned[-1][1] = cleaned[-1][1].rstrip() + lead.group(1)
                chunk = chunk[lead.end():]
        if chunk.strip():
            cleaned.append([lang, chunk])
    return cleaned


def spoken_form(text: str, main_lang: str) -> list[list[str]]:
    runs = split_runs(text, main_lang)
    for run in runs:
        run[1] = expand_en(run[1]) if run[0] == "en-us" else expand_pt(run[1])
    return runs


def to_phonemes(tokenizer, runs: list[list[str]]) -> tuple[str, str]:
    """Return (phonemes, spoken text). One sentence becomes one phoneme string, so one pass."""
    phonemes = " ".join(tokenizer.phonemize(chunk, lang) for lang, chunk in runs)
    return " ".join(phonemes.split()), " ".join(chunk for _, chunk in runs)


# ---------------------------------------------------------------- audio helpers

def fade(clip: np.ndarray, fade_in: float = 0.006, fade_out: float = 0.030) -> np.ndarray:
    clip = clip - clip.mean()
    a, b = min(int(fade_in * SR), len(clip) // 2), min(int(fade_out * SR), len(clip) // 2)
    if a:
        clip[:a] *= np.linspace(0.0, 1.0, a, dtype=np.float32)
    if b:
        clip[-b:] *= np.linspace(1.0, 0.0, b, dtype=np.float32)
    return clip


def active_levels(clip: np.ndarray, frame: int = 480) -> np.ndarray:
    frames = len(clip) // frame
    if not frames:
        return np.zeros(0, dtype=np.float32)
    rms = np.sqrt((clip[: frames * frame].reshape(frames, frame) ** 2).mean(1))
    return rms[rms > 0.02]


def chime() -> np.ndarray:
    """A soft two-note bell that marks a new section."""
    t = np.arange(int(1.3 * SR)) / SR

    def bell(freq: float, start: float, amp: float) -> np.ndarray:
        since = np.clip(t - start, 0, None)
        env = np.where(t >= start, np.exp(-since * 4.0), 0.0) * (1 - np.exp(-since * 250))
        return amp * env * (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * freq * 2.0 * t))

    sound = bell(659.25, 0.00, 1.0) + bell(880.00, 0.25, 0.8)
    return (0.18 * sound / np.abs(sound).max()).astype(np.float32)


class ClipFactory:
    """Speaks phoneme strings with Kokoro and keeps every clip in a cache folder."""

    def __init__(self, models: Path, cache: Path, voice_pt: str, voice_en: str, speed_pt: float, speed_en: float):
        from kokoro_onnx import Kokoro  # imported late so --dry-run works without it

        self.kokoro = Kokoro(str(models / MODEL_FILE), str(models / VOICES_FILE))
        self.tokenizer = self.kokoro.tokenizer
        self.cache = cache
        self.cache.mkdir(parents=True, exist_ok=True)
        self.voice = {"pt-br": voice_pt, "en-us": voice_en}
        self.speed = {"pt-br": speed_pt, "en-us": speed_en}
        self.made = self.reused = 0

    def clip(self, text: str, main_lang: str) -> dict:
        runs = spoken_form(text, main_lang)
        phonemes, spoken = to_phonemes(self.tokenizer, runs)
        # A clip that is only English (a list item such as "{plan},") is spoken by the English voice.
        # A lone English word is clearer from a native English voice than from the Portuguese one.
        voice_lang = "en-us" if runs and all(lang == "en-us" for lang, _ in runs) else main_lang
        voice, speed = self.voice[voice_lang], self.speed[voice_lang]
        key = hashlib.sha1(json.dumps([MODEL_FILE, voice, speed, phonemes], ensure_ascii=False).encode()).hexdigest()[:20]
        path = self.cache / f"{key}.npy"
        if path.exists():
            audio = np.load(path, allow_pickle=False)
            self.reused += 1
        else:
            audio, _ = self.kokoro.create(
                phonemes, voice=voice, speed=speed, is_phonemes=True, sentence_pause=0.0, clause_pause=0.0
            )
            audio = np.asarray(audio, dtype=np.float32)
            np.save(path, audio, allow_pickle=False)
            self.made += 1
        return {"audio": audio, "voice": voice, "spoken": spoken}


# ---------------------------------------------------------------- assembly

class Timeline:
    def __init__(self):
        self.parts: list[np.ndarray] = []
        self.samples = 0
        self.trail = 0.0  # seconds of silence already at the end

    @property
    def now(self) -> float:
        return self.samples / SR

    def sound(self, audio: np.ndarray) -> None:
        self.parts.append(audio)
        self.samples += len(audio)
        self.trail = 0.0

    def silence(self, seconds: float) -> None:
        if seconds > 0:
            self.parts.append(np.zeros(int(round(seconds * SR)), dtype=np.float32))
            self.samples += int(round(seconds * SR))
            self.trail += seconds

    def gap(self, seconds: float) -> None:
        """Make sure at least this much silence sits at the end."""
        self.silence(max(0.0, seconds - self.trail))


def word_count(text: str) -> int:
    return len(re.findall(r"[^\W_]+", re.sub(r"[{}]", "", text)))


def main() -> int:
    ap = argparse.ArgumentParser(description="Build the bilingual audio cheat sheet.")
    ap.add_argument("--script", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path, help="mp3 to write")
    ap.add_argument("--models", type=Path, help=f"folder with {MODEL_FILE} and {VOICES_FILE}")
    ap.add_argument("--cache", type=Path, help="folder for the cached clips, about 300 MB (default: a folder in the temp directory)")
    ap.add_argument("--voice-pt", default="pf_dora")
    ap.add_argument("--voice-en", default="af_heart")
    ap.add_argument("--speed", type=float, default=0.78, help="speaking speed, 0.5 to 2.0 (default 0.78)")
    ap.add_argument("--order", choices=["pt-en", "en-pt"], default="pt-en")
    ap.add_argument("--pause-scale", type=float, default=1.0, help="multiply every pause (default 1.0)")
    ap.add_argument("--lufs", type=float, default=-16.0, help="target loudness (default -16)")
    ap.add_argument("--bitrate", default="64k")
    ap.add_argument("--title", default="CCDV-F cheat sheet (pt-BR + en-US)")
    ap.add_argument("--limit", type=int, default=0, help="speak only the first N items (for a quick test)")
    ap.add_argument("--transcript", type=Path, help="write the clip list with start and end times (JSON)")
    ap.add_argument("--keep-wav", type=Path, help="also keep the un-normalized 24 kHz wav here")
    ap.add_argument("--dry-run", action="store_true", help="parse the script and count clips; do not speak")
    args = ap.parse_args()

    items = parse_script(args.script)
    if args.limit:
        items = items[: args.limit]
    order = ["PT", "EN"] if args.order == "pt-en" else ["EN", "PT"]
    lang_of = {"PT": "pt-br", "EN": "en-us"}
    pause = {k: v * args.pause_scale for k, v in PAUSE.items()}

    if args.dry_run:
        clips = words = 0
        for item in items:
            texts = [item[p] for p in order if p in item] if item["kind"] in ("block", "section") else []
            for text in texts:
                for u in split_utterances(text):
                    if u["kind"] == "clip":
                        clips += 1
                        words += word_count(u["text"])
        print(f"{len(items)} items, {clips} clips, {words} words")
        return 0

    if not args.models:
        raise SystemExit("--models is required")
    cache = args.cache or Path(tempfile.gettempdir()) / "ccdv-f-audio-clips"
    factory = ClipFactory(args.models, cache, args.voice_pt, args.voice_en, args.speed, args.speed)

    # 1) Speak every clip.
    started = time.time()
    plan: list[dict] = []  # the script, with audio attached
    total = 0
    def spoken_parts(item: dict) -> list[str]:
        """Which of PT and EN are spoken. A section title that is the same in both is spoken once."""
        parts = [p for p in order if p in item]
        if item["kind"] == "section" and re.sub(r"[{}]", "", item["PT"]) == re.sub(r"[{}]", "", item["EN"]):
            parts = ["EN"]
        return parts

    for item in items:
        if item["kind"] in ("block", "section"):
            total += sum(1 for p in spoken_parts(item) for u in split_utterances(item[p]) if u["kind"] == "clip")
    done = 0
    for item in items:
        entry = dict(item)
        if item["kind"] in ("block", "section"):
            entry["parts"] = {}
            for p in spoken_parts(item):
                utterances = split_utterances(item[p])
                for u in utterances:
                    if u["kind"] == "clip":
                        u.update(factory.clip(u["text"], lang_of[p]))
                        done += 1
                        if done % 20 == 0 or done == total:
                            print(f"  spoke {done}/{total} clips ({factory.made} new, {factory.reused} cached, "
                                  f"{time.time() - started:.0f}s)", flush=True)
                entry["parts"][p] = utterances
        plan.append(entry)

    # 2) One gain per voice, so the two voices sit at the same level.
    levels: dict[str, list[np.ndarray]] = {}
    peaks: dict[str, float] = {}
    for entry in plan:
        for utterances in entry.get("parts", {}).values():
            for u in utterances:
                if u["kind"] == "clip":
                    levels.setdefault(u["voice"], []).append(active_levels(u["audio"]))
                    peaks[u["voice"]] = max(peaks.get(u["voice"], 0.0), float(np.abs(u["audio"]).max()))
    gain = {}
    for voice, arrays in levels.items():
        joined = np.concatenate(arrays)
        rms = float(np.sqrt((joined ** 2).mean())) if len(joined) else 0.1
        gain[voice] = min(0.10 / rms, 0.97 / peaks[voice])
    print("  voice gain:", {v: round(g, 2) for v, g in gain.items()})

    # 3) Lay everything on a timeline with the pauses.
    tl = Timeline()
    bell = chime()
    chapters: list[tuple[float, str]] = []
    records: list[dict] = []

    def speak(u: dict, lang_tag: str, block_no: int) -> None:
        audio = fade(u["audio"] * gain[u["voice"]])
        start = tl.now
        tl.sound(audio)
        records.append({"block": block_no, "part": lang_tag, "raw": u["text"], "spoken": u["spoken"],
                        "start": round(start, 3), "end": round(tl.now, 3)})

    def speak_part(utterances: list[dict], lang_tag: str, block_no: int, closing: float) -> None:
        for index, u in enumerate(utterances):
            if u["kind"] == "silence":
                tl.silence(u["seconds"])
                continue
            speak(u, lang_tag, block_no)
            following = utterances[index + 1] if index + 1 < len(utterances) else None
            if index == len(utterances) - 1:
                tl.silence(closing)
            elif following and following["kind"] == "silence":
                tl.silence(0.3)
            elif index == 0 and u["pause"] == "sentence" and word_count(u["text"]) <= 3:
                tl.silence(pause["heading"])
            else:
                tl.silence(pause[u["pause"]])

    for block_no, entry in enumerate(plan):
        kind = entry["kind"]
        if kind == "section":
            tl.gap(0.5 if not tl.samples else pause["section"])
            en_title, pt_title = (re.sub(r"[{}]", "", entry[p]) for p in ("EN", "PT"))
            chapters.append((tl.now, f"{en_title} ({pt_title})" if pt_title != en_title else en_title))
            tl.sound(bell * 1.0)
            tl.silence(pause["after_chime"])
            titles = [p for p in order if p in entry["parts"]]
            for number, p in enumerate(titles):
                last = number == len(titles) - 1
                speak_part(entry["parts"][p], p, block_no, pause["after_title"] if last else pause["between_titles"])
        elif kind == "mark":
            chapters.append((tl.now, entry["title"]))
        elif kind == "pause":
            tl.silence(entry["seconds"] * args.pause_scale)
        else:
            present = [p for p in order if p in entry["parts"]]
            for number, p in enumerate(present):
                closing = pause["lang"] if number < len(present) - 1 else pause["block"]
                speak_part(entry["parts"][p], p, block_no, closing)
    tl.silence(1.5)

    audio = np.concatenate(tl.parts)
    peak = float(np.abs(audio).max())
    print(f"  assembled {tl.now / 60:.1f} min, peak {peak:.2f}, {len(records)} spoken clips")

    # 4) Write the wav, normalize loudness, encode the mp3 with chapters.
    import soundfile as sf

    args.out.parent.mkdir(parents=True, exist_ok=True)
    wav = args.keep_wav or (cache / "_assembled.wav")
    sf.write(str(wav), audio, SR, subtype="FLOAT")
    encode(wav, args.out, args.lufs, args.bitrate, args.title, chapters, tl.now)

    chapters_txt = args.out.with_suffix(".chapters.txt")
    chapters_txt.write_text(
        "\n".join(f"{int(t // 60):02d}:{int(t % 60):02d}  {name}" for t, name in chapters) + "\n", encoding="utf-8"
    )
    if args.transcript:
        args.transcript.write_text(json.dumps(records, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {args.out} ({args.out.stat().st_size / 1e6:.1f} MB) and {chapters_txt.name}")
    return 0


def encode(wav: Path, out: Path, lufs: float, bitrate: str, title: str, chapters: list, duration: float) -> None:
    pre = PRE_FILTER
    target = f"I={lufs}:TP={TRUE_PEAK}:LRA=7"
    measure = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af", f"{pre},loudnorm={target}:print_format=json",
         "-f", "null", "-"], capture_output=True, text=True,
    )
    found = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", measure.stderr, re.S)
    if not found:
        raise SystemExit("ffmpeg loudnorm measurement failed:\n" + measure.stderr[-800:])
    m = json.loads(found.group(0))
    loudnorm = (f"loudnorm={target}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
                f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")

    meta = out.with_suffix(".ffmeta.txt")
    lines = [";FFMETADATA1", f"title={title}", "artist=CCDV-F study pack", "genre=Speech"]
    ends = [t for t, _ in chapters[1:]] + [duration]
    for (start, name), end in zip(chapters, ends):
        lines += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(start * 1000)}", f"END={int(end * 1000)}",
                  "title=" + name.replace("=", "-").replace(";", ",").replace("#", "").replace("\\", "")]
    meta.write_text("\n".join(lines) + "\n", encoding="utf-8")
    try:
        subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(wav), "-i", str(meta),
             "-map", "0:a", "-map_metadata", "1", "-map_chapters", "1",
             "-af", f"{pre},{loudnorm},{POST_FILTER}", "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", bitrate,
             "-id3v2_version", "3", "-write_id3v2", "1", str(out)],
            check=True,
        )
    finally:
        meta.unlink(missing_ok=True)
    print(f"  loudness before {m['input_i']} LUFS, target {lufs} LUFS")


if __name__ == "__main__":
    sys.exit(main())
