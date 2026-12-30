import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine_yir import list_standby_profiles, metadata  # noqa: E402
from engine_yir.catalog import load_catalog  # noqa: E402

IMAGE = {"minimax/minimax-h3-image", "minimax/minimax-h3-image-highspeed"}


def test_every_model_is_async_with_a_standby_profile_each():
    specs = {s.model: s for s in load_catalog().specs()}
    video = {m for m, s in specs.items() if s.category == "VID"}
    assert len(video) == 62 and "sand-ai/magi-2.5" in video
    assert set(specs) == video | IMAGE
    for spec in specs.values():
        assert spec.mode == "async" and spec.label.endswith("(Yir)")
    standby = {p.stem for p in list_standby_profiles()}
    assert standby == {m.split("/")[1] for m in specs}


def test_slots_only_where_the_contract_takes_references():
    specs = {s.model: s for s in load_catalog().specs()}
    assert specs["sand-ai/magi-2.5"].slots == ("reference_images", "reference_videos", "reference_audios")
    assert specs["heygen/avatar-iv"].slots == ("reference_images",)
    assert specs["minimax/hailuo-2.3"].slots == ()


def test_identity():
    assert (metadata.PROVIDER_NAME, metadata.PLATFORM, metadata.API_KEY_ENV_VAR) == (
        "Yir", "yir", "YIR_API_KEY")
