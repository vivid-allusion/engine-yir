"""Write the video model TOMLs and standby profiles from Yir's model contracts.

    python scripts/refresh_models.py                    # asks Yir (YIR_API_KEY)
    python scripts/refresh_models.py --contracts DIR    # reads DIR/*.json
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine_yir import transport  # noqa: E402

TOMLS = ROOT / "engine_yir" / "endpoints" / "VID-Models"
STANDBY = ROOT / "engine_yir" / "profiles" / "standby" / "VID"

SLOTS = {"reference_image": ("reference_images", "Reference images"),
         "reference_video": ("reference_videos", "Reference videos"),
         "reference_audio": ("reference_audios", "Reference audios")}


def fetch() -> list[dict]:
    key = os.environ.get("YIR_API_KEY")
    if not key:
        sys.exit("YIR_API_KEY is not set")
    client = transport.Client(api_key=key, base_url=transport.DEFAULT_BASE_URL)
    return [client.request_json("GET", f"v1/models/{m['id']}", params={"view": "contract"})["model"]
            for m in client.request_json("GET", "v1/models")["models"]]


def value(v) -> str:
    """A string, number, boolean or list of them; JSON writes each as TOML and YAML read it."""
    return json.dumps(v, ensure_ascii=False)


def param(name: str, uses: list[dict]) -> list[str] | None:
    """The TOML lines of one setting over every use, or None when there is nothing to set."""
    choices = list(dict.fromkeys(v for u in uses for v in u.get("values", ())))
    # Yir gives some lists a minimum and maximum too; the list is what it takes.
    ranges = [u for u in uses if "minimum" in u and "values" not in u]
    default = None if name == "seed" else uses[0].get("default")
    if name == "generate_audio":
        if len(choices) < 2:
            return None
        lines = ['type = "boolean"']
    elif choices:
        if ranges:
            choices = sorted(set(choices).union(*(range(u["minimum"], u["maximum"] + 1) for u in ranges)))
        lines = ['type = "select"', "options = ["]
        lines += [f"  {{ value = {value(c)}, label = {value(str(c))} }}," for c in choices]
        lines.append("]")
    else:
        lines = ['type = "integer"', f"min = {min(u['minimum'] for u in ranges)}",
                 f"max = {max(u['maximum'] for u in ranges)}"]
    if default is not None:
        lines.insert(1, f"default = {value(default)}")
    return [f"[params.{name}]", f"label = {value(uses[0]['locales']['en']['label'])}", *lines]


def render(model: dict) -> tuple[str, str]:
    """The TOML and the standby profile of one model."""
    mid, text = model["id"], model["locales"]["en"]
    short, label = mid.split("/")[-1], f"{text['label']} (Yir)"
    uses: dict[str, list[dict]] = {}
    inputs, slots, optional = [], {}, []
    for op in model["operations"]:
        offered = [p for p in op["parameters"] if p["name"] not in ("n", "size") and not p.get("ignored")]
        for p in offered:
            uses.setdefault(p["name"], []).append(p)
        for kind in op["input_modes"]:
            limits = op["input_constraints"][kind]
            optional.append(limits.get("prompt_optional", False))
            roles = limits["allowed_reference_roles"]
            if kind == "reference":
                counts = limits.get("reference_counts_by_role") or {}
                slots.update({r: SLOTS[r] for r in roles
                              if r in SLOTS and counts.get(r, {}).get("maximum", 1) > 0})
            inputs += ["", f"[inputs.{kind}]", f"roles = {value(roles)}"]
            inputs += [f"{p['name']} = {value([p['minimum'], p['maximum']])}" for p in offered
                       if "minimum" in p and "values" not in p]
            inputs.append(f"[inputs.{kind}.values]")
            inputs += [f"{p['name']} = {value(p['values'])}" for p in offered if "values" in p]

    lines = [f"id = {value(short)}", f"label = {value(label)}", 'category = "VID"', 'platform = "yir"',
             f"endpoint = {value(mid)}", 'mode = "async"', f"description = {value(text['description'])}",
             "", "[general]", 'kind = "video"', f'prompt = "{"optional" if all(optional) else "required"}"']
    if slots:
        lines.append(f"slots = {value([slot for slot, _ in slots.values()])}")
    lines.append('duration_param_name = "duration"')
    for slot, title in slots.values():
        lines += ["", f"[params.{slot}]", f"label = {value(title)}", 'type = "text"', "list = true"]
    start = []
    for name, found in uses.items():
        block = param(name, found)
        if block:
            lines += ["", *block]
            if name != "seed" and found[0].get("default") is not None:
                start.append(f"  {name}: {value(found[0]['default'])}")
    profile = ["platform: yir", "media_type: video", f"endpoint: {value(mid)}", f"description: {value(label)}",
               "parameters:", *start, 'prompt_prefix: ""', 'prompt_suffix: ""', "duration_param_name: duration"]
    return "\n".join(lines + inputs) + "\n", "\n".join(profile) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--contracts", type=Path, metavar="DIR", help="folder of contract JSON files")
    folder = parser.parse_args().contracts
    models = ([json.loads(f.read_text(encoding="utf-8"))["model"] for f in sorted(folder.glob("*.json"))]
              if folder else fetch())
    # Everything is rendered before anything is removed, so a failed run leaves the list as it was.
    files = {m["id"].split("/")[-1]: render(m) for m in models
             if any(o["operation"] == "generate_video" for o in m["operations"])}
    if not files:
        sys.exit("no video models found; nothing changed")
    for old in [*TOMLS.glob("*.toml"), *STANDBY.glob("*.yaml")]:
        old.unlink()
    for short, (toml, profile) in files.items():
        (TOMLS / f"{short}.toml").write_text(toml, encoding="utf-8", newline="\n")
        (STANDBY / f"{short}.yaml").write_text(profile, encoding="utf-8", newline="\n")
    print(f"{len(files)} video models written")


if __name__ == "__main__":
    main()
