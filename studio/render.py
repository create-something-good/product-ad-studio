"""Cache trimmed shots and assembled picture independently from the final mix."""

import hashlib
import shutil
from .lineage import verify_take
from .cues import composite
from .music import duck_effects, excerpt, verify_music
from .direction import reviewed
import json
import tempfile
from pathlib import Path
from .core import FPS, TOTAL, digest, ff, save, stream, streams


def cache(cache_dir, tag, key, build):
    code = hashlib.sha256(json.dumps(key, sort_keys=True).encode()).hexdigest()[:24]
    target = cache_dir / f"{tag}-{code}.mp4"
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=cache_dir) as tmp:
            staged = Path(tmp) / "out.mp4"
            build(staged)
            staged.replace(target)
    return target


def review(folder, p, movie):
    meta = streams(movie)
    v, _ = stream(movie, "video")
    a, duration = stream(movie, "audio")
    if (
        v["width"],
        v["height"],
        v["codec_name"],
        v["r_frame_rate"],
        int(v["nb_frames"]),
    ) != (1920, 1080, "h264", "30/1", TOTAL):
        raise ValueError("Export failed picture QC")
    if a["codec_name"] != "aac" or abs(duration - 15) > 0.04:
        raise ValueError("Export failed audio QC")
    ff("-i", movie, "-f", "null", "-")
    start = 0
    selected = []
    rows = []
    for s in p["shots"]:
        n = s["frames"]
        selected.extend([start, start + n // 2, start + n - 1])
        rows.append(f"- [ ] {s['id']} · {start / FPS:.2f}s · {s['check']}")
        start += n
    # Each row is a shot. Duplicate frame choices for exceptionally short shots.
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        tmp = Path(tmp)
        for i, n in enumerate(selected):
            ff(
                "-ss",
                f"{n / FPS:.6f}",
                "-i",
                movie,
                "-frames:v",
                "1",
                "-vf",
                "scale=384:216",
                tmp / f"{i:03d}.jpg",
            )
        ff(
            "-i",
            tmp / "%03d.jpg",
            "-vf",
            f"tile=3x{len(rows)}",
            "-frames:v",
            "1",
            folder / "contact.jpg",
        )
    save(
        folder / "technical.json",
        json.dumps({"sha256": digest(movie), "streams": meta["streams"]}, indent=2),
    )
    save(
        folder / "review.md",
        "# "
        + p["product"]
        + "\n\n逐行查看 contact.jpg 的首、中、尾帧，再连续播放成片。\n\n- [ ] 6 产品事实审查。核对型号、来源、真实用法、主张、使用条件与界面，去掉样片提示字，运行 audit --check-facts。\n- [ ] 7 Taste 审美审查。复看构图、节奏、排版、动效与声音，运行 audit --check-taste。\n- [ ] 8 物理世界审查。逐镜检查接触点、受力和空间连续性，运行 audit --check。\n\n每项检查后分别取得人工确认，依次记录 facts、taste、physics。\n\n"
        + "\n".join(rows)
        + "\n\n- [ ] 静音后卖点清楚，缩小画面仍能读出型号\n- [ ] 开声复听人声、音乐与动作的先后和音量\n- [ ] 核对素材授权、事实依据及此次导出对应的投放规格\n",
    )


def join_clean(path, clips):
    listing = path.parent / "clean.txt"
    save(listing, "".join(f"file '../{clip.name}'\n" for clip in clips))
    ff("-f", "concat", "-safe", "0", "-i", listing, "-c:v", "copy", "-an", path)


def edit_segments(p):
    for s in p["shots"]:
        offset = 0
        for part in p.get("edits", {}).get(s["id"], [{"frames": s["frames"]}]):
            n = part["frames"]
            crop = part.get("crop")
            if type(n) is not int or n <= 0 or (crop and (
                len(crop) != 4 or any(type(x) is not int or x < 0 or x % 2 for x in crop)
                or not crop[0] or crop[0] * 9 != crop[1] * 16
            )):
                raise ValueError("Invalid edit segment")
            yield dict(s, frames=n, inFrame=s.get("inFrame", 0)+offset, crop=crop)
            offset += n
        if offset != s["frames"]:
            raise ValueError("Edit segments must cover the shot exactly")


def render(folder, p):
    verify_music(folder, p)
    if p.get("production") == "seedance" or any(s["file"].startswith("takes/") for s in p["shots"]):
        if p.get("stagedReview") or (folder / ".approvals").exists():
            from .approvals import check
            check(folder, p, "takes")
        reviewed(folder, p)
        for shot in p["shots"]:
            verify_take(folder, shot)
        if not p["layers"]:
            raise ValueError("Add a product name and benefit overlay before the review export.")
    out = folder / "build"
    cached = out / "cache"
    cached.mkdir(parents=True, exist_ok=True)
    hashes = {}

    def fingerprint(path):
        if path not in hashes:
            hashes[path] = digest(path)
        return hashes[path]

    clips = []
    encoding = [
        "-c:v",
        "libx264",
        "-crf",
        "16",
        "-preset",
        "veryfast",
        "-pix_fmt",
        "yuv420p",
        "-threads",
        "4",
    ]
    for s in edit_segments(p):
        src = folder / s["file"]
        _, duration = stream(src, "video")
        start = s.get("inFrame", 0)
        if duration + 0.0001 < (start + s["frames"]) / FPS:
            raise ValueError(f"Clip too short for {s['id']}: {src}")
        vf = "fps=30,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1"
        if s.get("crop"):
            w, h, x, y = s["crop"]
            vf = f"crop={w}:{h}:{x}:{y}," + vf
        clips.append(
            cache(
                cached,
                s["id"],
                [fingerprint(src), start, s["frames"], vf, encoding],
                lambda path: ff(
                    "-ss",
                    start / FPS,
                    "-i",
                    src,
                    "-vf",
                    vf,
                    "-frames:v",
                    s["frames"],
                    "-an",
                    *encoding,
                    path,
                ),
            )
        )
    layers = p["layers"]
    layer_args = []
    for layer in layers:
        path = folder / layer["file"]
        video, _ = stream(path, "video")
        if (video["width"], video["height"]) != (1920, 1080) or video[
            "codec_name"
        ] != "png":
            raise ValueError(f"Use a full-canvas 1920x1080 PNG for {path}")
        layer_args += ["-i", path]

    def picture(path):
        listing = path.parent / "clips.txt"
        # Cache filenames are controlled ASCII. Use a local list in cache directory via relative paths.
        save(listing, "".join("file '../" + clip.name + "'\n" for clip in clips))
        inputs = ["-f", "concat", "-safe", "0", "-i", listing, *layer_args]
        prev = "[0:v]"
        graph = []
        for i, layer in enumerate(layers, 1):
            graph.extend(composite(i, prev, layer))
            prev = f"[v{i}]"
        if graph:
            ff(
                *inputs,
                "-filter_complex",
                ";".join(graph),
                "-map",
                prev,
                "-an",
                *encoding,
                path,
            )
        else:
            ff(*inputs, "-c:v", "copy", "-an", path)

    clean = cache(cached, "clean", [c.name for c in clips], lambda path: join_clean(path, clips))
    shutil.copyfile(clean, out / "clean.mp4")
    pic = cache(
        cached,
        "picture-v2",
        [
            [c.name for c in clips],
            [(l, fingerprint(folder / l["file"])) for l in layers],
            encoding,
        ],
        picture,
    )
    inputs = ["-i", pic, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    graph = ["[1:a]atrim=duration=15[base]"]
    voices = []
    sounds = []
    music_edits = {}
    for index, cue in enumerate(p["audio"], 2):
        _, length = stream(folder / cue["file"], "audio")
        if cue["role"] == "music":
            music_edits[index] = excerpt(cue, length)
        if cue["role"] == "sfx":
            onset = cue["start"] / FPS
            sounds.append((onset, onset + min(0.50, length)))
        if cue["role"] == "vo":
            onset = cue["start"] / FPS
            if onset + length > 15.001:
                raise ValueError("Voice extends beyond end card")
            voices.append((onset, onset + length))
    labels = "[base]"
    for index, cue in enumerate(p["audio"], 2):
        inputs.extend(["-i", folder / cue["file"]])
        delay = round(cue["start"] * 1000 / FPS)
        effects = f"aresample=48000,aformat=channel_layouts=stereo,volume={cue['gain']},adelay={delay}:all=1"
        if cue["role"] == "music":
            effects = music_edits[index] + "," + effects
            if cue.get("duckSfx") is True:
                effects += duck_effects(sounds)
        if cue["role"] in {"music", "ambience"} and voices:
            ramps = [
                f"max(0,min(1,min((t-{s - 0.12:.4f})/0.12,({e + 0.24:.4f}-t)/0.24)))"
                for s, e in voices
            ]
            ramp = ramps[0]
            for next_ramp in ramps[1:]:
                ramp = f"max({ramp},{next_ramp})"
            effects += f",volume='1-0.55*{ramp}':eval=frame"
        graph.append(f"[{index}:a]{effects}[a{index}]")
        labels += f"[a{index}]"
    graph.append(
        f"{labels}amix=inputs={1 + len(p['audio'])}:duration=first:normalize=0,alimiter=limit=0.89:level=0:latency=1[a]"
    )
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        tmp = Path(tmp)
        movie = tmp / "ad.mp4"
        ff(
            *inputs,
            "-filter_complex",
            ";".join(graph),
            "-map",
            "0:v:0",
            "-map",
            "[a]",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-t",
            15,
            "-movflags",
            "+faststart",
            movie,
        )
        review(tmp, p, movie)
        for name in ("ad.mp4", "contact.jpg", "technical.json", "review.md"):
            (tmp / name).replace(out / name)
    return out / "ad.mp4"
