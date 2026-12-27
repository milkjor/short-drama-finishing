"""Read local ASS, MP4 or music files. Print counts and findings, never approval."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
from fractions import Fraction


def centiseconds(text):
    match = re.fullmatch(r"(\d+):([0-5]\d):([0-5]\d)\.(\d{2})", text.strip())
    if not match:
        raise ValueError("ASS 时间格式")
    h, m, s, cs = map(int, match.groups())
    return ((h * 60 + m) * 60 + s) * 100 + cs


def audit_ass(data, layer="0", style=None, pos=None, size=None, avoid=()):
    """Check one dialogue track. Avoid emitting actual dialogue or paths."""
    errors, rows = [], []
    fields = "layer start end style name marginl marginr marginv effect text".split()
    in_events = False
    last_end = 0
    for number, line in enumerate(data.splitlines(), 1):
        line = line.strip().lstrip("\ufeff")
        if line.startswith("["):
            in_events = line.lower() == "[events]"
            continue
        if not in_events:
            continue
        label, _, content = line.partition(":")
        if label.lower() == "format":
            fields = [s.strip().lower() for s in content.split(",")]
            continue
        if label.lower() != "dialogue":
            continue
        if not {"layer", "style", "text", "start", "end"} <= set(fields) or fields[-1] != "text":
            errors.append([number, "不支持的事件字段"])
            continue
        parts = content.split(",", len(fields) - 1)
        if len(parts) != len(fields):
            errors.append([number, "ASS 字段不足"])
            continue
        event = dict(zip(fields, parts))
        if event["layer"].strip() != str(layer):
            continue
        if style is not None and event["style"].strip() != style:
            continue
        try:
            a, b = (centiseconds(event[k]) for k in ("start", "end"))
        except ValueError:
            errors.append([number, "ASS 时间格式"])
            continue
        if a < last_end or b <= a:
            errors.append([number, "重叠、倒序或空区间"])
        last_end = max(last_end, b)
        raw = event["text"]
        text = re.sub(r"\{[^}]*\}", "", raw)
        text = re.sub(r"\\[Nnh]", " ", text)
        if not text.strip() or text.strip() != text or re.search(r"\s{2,}", text):
            errors.append([number, "空白或间距"])
        # Protect numeric punctuation such as decimals and clock times.
        check = re.sub(r"(?<=\d)[.:,](?=\d)", "", text)
        check = re.sub(r"(?:……|[？！])$", "", check)
        if re.search(r"""[，。、；：,.!:;?！？…“”‘’"'～~—（）()]""", check):
            errors.append([number, "复核标点和断句"])
        if any(word and word in text for word in avoid):
            errors.append([number, "复核指定屏显字词"])
        if pos is not None:
            points = re.findall(r"\\pos\(\s*(-?\d+)\s*,\s*(-?\d+)\s*\)", raw)
            if len(points) != 1 or tuple(map(int, points[0])) != tuple(pos):
                errors.append([number, "复核行内坐标"])
        if size is not None:
            sizes = re.findall(r"\\fs(\d+(?:\.\d+)?)", raw)
            if not sizes or any(float(s) != size for s in sizes):
                errors.append([number, "复核行内字号"])
        rows.append((a, b))
    if not rows:
        errors.append([0, "未找到所选对白事件"])
    return rows, errors


def digest(source):
    result = hashlib.sha256()
    with source.open("rb") as fp:
        for block in iter(lambda: fp.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


def probe(path):
    """Decode the first video and audio tracks in a local MP4 with PyAV."""
    import av
    with path.open("rb") as fp, av.open(fp, format="mp4") as container:
        if not container.streams.video or not container.streams.audio:
            raise ValueError("需要音视频双轨")
        v, a = container.streams.video[0], container.streams.audio[0]
        clock, start, end = [], None, None
        issues = set()
        samples = 0
        for frame in container.decode(v, a):
            if frame.pts is None or not frame.time_base:
                raise ValueError("解码帧缺少时间戳")
            t = frame.pts * frame.time_base
            if isinstance(frame, av.VideoFrame):
                if clock and t <= clock[-1]:
                    issues.add("视频显示时间重叠或倒序")
                clock.append(t)
                video_end = t + (getattr(frame, "duration", 0) or 0) * frame.time_base
            else:
                if start is None:
                    start = t
                if end is not None and abs(t - end) > max(frame.time_base, Fraction(1, frame.sample_rate)):
                    issues.add("复核音频样本间隙或重叠")
                end = t + Fraction(frame.samples, frame.sample_rate)
                samples += frame.samples
        if not clock or start is None:
            raise ValueError("无有效解码帧")
        if not v.average_rate or v.average_rate <= 0:
            raise ValueError("无法取得参考帧率")
        step = 1 / v.average_rate
        if video_end <= clock[-1]:
            issues.add("视频末帧时长未确认")
            video_end = clock[-1] + step
        if any(abs((b - a) - step) > max(v.time_base, step / 100)
               for a, b in zip(clock, clock[1:])):
            issues.add("复核变帧率或帧间隔")
        if abs(clock[0] - start) > step or abs(video_end - end) > step:
            issues.add("音画首尾相差超过一帧")
        stats = dict(frames=len(clock), samples=samples, fps=float(v.average_rate),
                     width=v.width, height=v.height, duration=float(video_end - clock[0]),
                     start_diff_ms=round(float(clock[0] - start) * 1000, 3),
                     end_diff_ms=round(float(video_end - end) * 1000, 3))
        return stats, clock, sorted(issues)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ass", type=Path, help="UTF-8 ASS 文件")
    parser.add_argument("--layer", default="0", help="对白图层，默认 0")
    parser.add_argument("--style", help="限定样式名称")
    parser.add_argument("--pos", nargs=2, type=int, metavar=("X", "Y"), help="检查行内坐标")
    parser.add_argument("--size", type=float, help="检查行内字号")
    parser.add_argument("--avoid", action="append", default=[], help="需提示的字词，可重复")
    parser.add_argument("--video", type=Path, help="本地 MP4，需要 PyAV")
    parser.add_argument("--dry", type=Path, help="可选旁版，与主片比较视频时间")
    parser.add_argument("--frames", type=int, help="预期视频帧数")
    parser.add_argument("--sha256", help="预期主片摘要")
    for key in ("music", "previous", "earlier"):
        parser.add_argument("--" + key, type=Path, action="append", default=[],
                            help="本集、前一集、前两集的音源文件，分别列出，可重复")
    args = parser.parse_args()
    if not (args.ass or args.video or args.music):
        parser.error("请指定 --ass、--video 或 --music")
    if (args.dry or args.frames is not None or args.sha256) and not args.video:
        parser.error("旁版、帧数和摘要检查需要 --video")
    if (args.previous or args.earlier) and not args.music:
        parser.error("音乐比较需要 --music")
    if (args.style or args.pos or args.size or args.avoid or args.layer != "0") and not args.ass:
        parser.error("字幕检查需要 --ass")
    errors, rows, result = [], [], {}
    try:
        if args.ass:
            rows, errors = audit_ass(args.ass.read_text(encoding="utf-8-sig"),
                                     args.layer, args.style, args.pos, args.size, args.avoid)
            result["cards"] = len(rows)
        if args.video:
            stats, clock, warnings = probe(args.video)
            result["video"] = stats
            errors.extend(warnings)
            if args.frames is not None and args.frames != len(clock):
                errors.append("主片帧数与计划不符")
            if args.sha256 and digest(args.video) != args.sha256.lower():
                errors.append("主片摘要不符")
            if any(b / 100 > stats["duration"] + 0.01 for _, b in rows):
                errors.append("字幕超出成片时长")
            if args.dry:
                aux, times, warnings = probe(args.dry)
                result["dry"] = aux
                errors.extend("旁版 " + s for s in warnings)
                if len(times) != len(clock) or any(abs(t - u) > Fraction(1, 1000)
                                                   for t, u in zip(times, clock)):
                    errors.append("主片与旁版显示时间不一致")
        if args.music:
            now, prev, older = ({digest(p) for p in group}
                                for group in (args.music, args.previous, args.earlier))
            result["music"] = dict(unique=len(now), overlap_previous=len(now & prev),
                                   overlap_earlier=len(now & older),
                                   previous_supplied=bool(prev), earlier_supplied=bool(older))
            if now & prev & older:
                errors.append("连续三集相同音源")
    except ImportError:
        print("视频检查需要 PyAV。可单独运行 --ass。", file=sys.stderr)
        return 2
    except (OSError, ValueError, RuntimeError, OverflowError) as exc:
        print("无法完成读取或解码，请检查输入格式和环境。", type(exc).__name__, file=sys.stderr)
        return 2
    result["issues"] = errors
    result["note"] = "仅供定位。听感、字形、口型、剧情、授权和实际播放另审。"
    print(json.dumps(result, ensure_ascii=False))
    return int(bool(errors))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
