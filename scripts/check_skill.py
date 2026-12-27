"""Offline structural checks and sample cases, no project files required."""
from pathlib import Path
import re
import sys
sys.dont_write_bytecode = True
from preflight import audit_ass

ROOT = Path(__file__).resolve().parents[1]
REFS = "batch captions delivery dispatch history maintenance motion project reshoot review sound speech story sync".split()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def validate():
    main = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    check(main.startswith("---\nname: short-drama-finishing\ndescription: "), "frontmatter")
    check("\n---\n" in main[4:], "frontmatter end")
    files = ["SKILL.md", "README.md", "scripts/check_skill.py", "scripts/preflight.py"]
    files += ["references/" + k + ".md" for k in REFS]
    files += ["assets/" + k + ".md" for k in ("reshoot", "review", "handoff")]
    links = 0
    for name in files:
        p = ROOT / name
        check(p.resolve().is_relative_to(ROOT) and p.is_file(), name)
        body = p.read_text(encoding="utf-8")
        check(body.strip(), "empty " + name)
        if name.startswith(("references/", "assets/", "scripts/")):
            check("](" + name + ")" in main, "missing in SKILL.md " + name)
        if p.suffix == ".md":
            for url in re.findall(r"\]\(([^)]+)\)", body):
                if url.startswith(("https://pan.quark.cn/s/", "https://pan.baidu.com/s/")):
                    continue  # Offline check only. Share availability is not tested.
                target = (p.parent / url.split("#")[0]).resolve()
                check(target.is_relative_to(ROOT) and target.is_file(), "link in " + name)
                links += 1
    base = "[Events]\n"
    first = r"Dialogue: 0,0:00:00.00,0:00:01.00,D,,0,0,0,,{\pos(200,400)\fs40}"
    second = r"Dialogue: 0,0:00:01.00,0:00:02.00,D,,0,0,0,,"
    good = base + first + "还剩1.5秒？"
    check(not audit_ass(good, pos=(200, 400), size=40)[1], "decimal or question")
    check(not audit_ass(good + "\n" + second + "先等等……")[1], "adjacent")
    bad = [base, base + first + "好，走。", base + first + "什么？！",
           good + "\n" + first + "同时", base + "Dialogue: 0,broken",
           base + first.replace("0:00:01.00", "0:00:00.00") + "空"]
    for i, case in enumerate(bad):
        check(audit_ass(case)[1], "missed sample " + str(i))
    check(audit_ass(good, pos=(30, 100))[1], "position")
    check(audit_ass(good, size=32)[1], "size")
    check(audit_ass(good, avoid=["还剩"])[1], "word")
    check(audit_ass(good, layer="1")[1], "layer")
    print(f"OK: {len(files)} files, {links} links, {len(bad)+6} subtitle cases")


if __name__ == "__main__":
    validate()
