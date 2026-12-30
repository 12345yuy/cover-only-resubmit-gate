"""Pure decision functions for the cover-only resubmit gate. No IO here."""

COVER_MARKERS = ("cover", "thumbnail", "og-image", "og_image",
                 "preview-image", "preview_image")
CODE_SUFFIXES = (".js", ".ts", ".tsx", ".py", ".css", ".html", ".wasm")


def classify_change(path: str) -> str:
    lowered = path.lower()
    if any(marker in lowered for marker in COVER_MARKERS):
        return "cover"
    if (lowered.endswith(CODE_SUFFIXES)
            or "/game/" in lowered
            or lowered.startswith("game/")
            or "src/" in lowered):
        return "gameplay"
    return "other"


def evaluate_resubmit(changes, current_score=None, candidate_score=None,
                      rounds_left=1) -> dict:
    cover = [c for c in changes if classify_change(c) == "cover"]
    non_cover = [c for c in changes if classify_change(c) != "cover"]
    warnings = []

    if not changes:
        return {"verdict": "no_change", "cover_changes": [],
                "non_cover_changes": [], "warnings": [],
                "next_step": "nothing_to_resubmit"}

    if non_cover:
        return {"verdict": "blocked_scope_creep", "cover_changes": cover,
                "non_cover_changes": non_cover, "warnings": [],
                "next_step": "revert_non_cover_changes_or_seek_approval"}

    if rounds_left < 1:
        return {"verdict": "blocked_no_rounds_left", "cover_changes": cover,
                "non_cover_changes": [], "warnings": [],
                "next_step": "keep_current_entry"}

    if (current_score is not None and candidate_score is not None
            and candidate_score <= current_score):
        return {"verdict": "blocked_not_better", "cover_changes": cover,
                "non_cover_changes": [], "warnings": [],
                "next_step": "keep_current_entry"}

    if rounds_left == 1:
        warnings.append("final_round_risk")
    if current_score is None or candidate_score is None:
        warnings.append("improvement_unverified")

    return {"verdict": "allowed_cover_only", "cover_changes": cover,
            "non_cover_changes": [], "warnings": warnings,
            "next_step": "resubmit_cover_only"}
