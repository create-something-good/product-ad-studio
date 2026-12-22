import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from .core import FPS, ROOT, board, project, save
from .ark import generate
from .access import guidance
from .benefits import question, check_script
from .render import render
from .production import produce
from .direction import prepare
from .approvals import check, STAGES


def main():
    cli = argparse.ArgumentParser(description="15-second product ad studio")
    sub = cli.add_subparsers(dest="command", required=True)
    setup = sub.add_parser("setup", help="Explain API needs offline, without printing secrets")
    setup.add_argument("mode", choices=("new", "local", "resume"), nargs="?", default="new")
    for name in ("init", "benefits", "plan", "render", "generate", "produce", "keyframes", "confirm", "gate", "audit", "deliver"):
        cmd = sub.add_parser(name)
        cmd.add_argument("folder", type=Path)
        if name == "audit":
            group = cmd.add_mutually_exclusive_group()
            group.add_argument("--check-facts", action="store_true",
                               help="Check the factual review and print its digest for the Taste pass")
            group.add_argument("--check-taste", action="store_true",
                               help="Validate Taste and print the digest for the physical review")
            group.add_argument("--check", action="store_true",
                               help="Validate all three review passes without recording approval")
        if name in ("confirm", "gate"):
            cmd.add_argument("stage", choices=STAGES + ("cut",))
            if name == "confirm":
                cmd.add_argument("--reply", required=True)
        if name == "init":
            group = cmd.add_mutually_exclusive_group(required=True)
            group.add_argument("--product")
            group.add_argument("--example", choices=["desk-light", "t300"])
        if name == "produce":
            group = cmd.add_mutually_exclusive_group()
            group.add_argument("--submit", action="store_true")
            group.add_argument("--resume", action="store_true")
            cmd.add_argument("--max-seconds", type=int, default=0)
            cmd.add_argument("--wait", type=int, default=600)
        if name == "generate":
            cmd.add_argument("shot")
            cmd.add_argument("--take", default="v1")
            cmd.add_argument("--first", type=Path)
            cmd.add_argument("--last", type=Path)
            group = cmd.add_mutually_exclusive_group()
            group.add_argument("--submit", action="store_true")
            group.add_argument("--resume", action="store_true")
            cmd.add_argument("--wait", type=int, default=120)
    args = cli.parse_args()
    if args.command == "setup":
        print(guidance(args.mode))
        return
    folder = args.folder.resolve()
    if args.command == "init":
        if folder.exists():
            raise ValueError(f"Choose a new project directory: {folder}")
        folder.mkdir(parents=True)
        if args.example:
            shutil.copyfile(
                ROOT / "examples" / args.example / "project.json",
                folder / "project.json",
            )
        else:
            print(guidance("new"), file=sys.stderr)
            shots = []
            for sid, n, beat in (
                ("context", 90, "使用场景"),
                ("action", 150, "使用动作与原因"),
                ("result", 110, "可见结果"),
                ("hero", 100, "产品名与购买信息"),
            ):
                shots.append(
                    dict(
                        id=sid,
                        frames=n,
                        framing=[dict(frames=n, scale="", detail="")],
                        beat=beat,
                        action="填写可见动作、机位和空间关系",
                        cut="填写与邻接镜头的动作或声音连接",
                        check="填写可观察的验收条件",
                        file=f"takes/{sid}/v1.mp4",
                        first=f"references/{sid}-first.jpg",
                        last=f"references/{sid}-last.jpg",
                        scene="",
                        camera="",
                        prompt="",
                        take="v1",
                        inFrame=0,
                    )
                )
            save(
                folder / "project.json",
                json.dumps(
                    dict(
                        product=args.product,
                        production="seedance",
                        stagedReview=True,
                        benefitSelection=dict(market="", candidates={}, options={},
                                              recommended="", reason="", choice=""),
                        creative=dict(options={}, choice="", hook="", audienceGoal=""),
                        model="",
                        claims=[],
                        audience="填写使用人群",
                        benefit="填写贯穿两到三个核心卖点的主张",
                        evidence="填写来源与核实日期",
                        shots=shots,
                        layers=[],
                        audio=[],
                    ),
                    ensure_ascii=False,
                    indent=2,
                ),
            )
        for name in ("shots", "art", "audio", "references", "rights"):
            (folder / name).mkdir()
        print(folder / "project.json")
        return
    p = project(folder)
    if args.command in ("confirm", "gate"):
        print(check(folder, p, args.stage, getattr(args, "reply", None)))
    elif args.command == "benefits":
        print(question(p))
    elif args.command == "audit":
        from .inspection import check_facts, read_review, template, taste_digest
        if args.check_facts or args.check_taste:
            audit = json.loads((folder / "inspection.json").read_text(encoding="utf-8-sig"))
            facts = check_facts(folder, p, audit)
            print(taste_digest(audit, facts) if args.check_taste else facts)
            return
        if args.check:
            _, totals = read_review(folder, p, strict=True)
            print("Reviewed framing · " + " / ".join(
                f"{scale} {frames / FPS:.2f}s" for scale, frames in totals.items()))
            print("Fact, Taste and physical review records complete. No approval recorded.")
            return
        target = folder / "inspection.template.json"
        save(target, json.dumps(template(folder, p), ensure_ascii=False, indent=2))
        print(target)
    elif args.command == "deliver":
        check(folder, p, "physics")
        target = folder / "delivery" / "approved.mp4"
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(folder / "build/ad.mp4", target)
        print(target)
    elif args.command == "keyframes":
        prepare(folder, p)
    elif args.command == "plan":
        if p.get("stagedReview") or p.get("production") == "seedance" or "benefitSelection" in p:
            check(folder, p, "concept")
            check_script(p)
        save(folder / "storyboard.md", board(p))
        print(folder / "storyboard.md")
    elif args.command == "produce":
        produce(folder, p, args)
    elif args.command == "generate":
        generate(folder, p, args)
    else:
        print(render(folder, p))


if __name__ == "__main__":
    try:
        main()
    except (
        KeyError,
        TypeError,
        ValueError,
        OSError,
        subprocess.CalledProcessError,
    ) as err:
        sys.exit(f"Studio: {err}")
