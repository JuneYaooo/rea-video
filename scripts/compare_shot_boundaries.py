"""Compare saved shot-boundary predictions against shared frame labels."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path


def score(labels: list[dict], frames: list[float], hard_tolerance: float) -> dict:
    """Match predictions to hard cuts and gradual intervals once, maximizing matches."""
    windows = []
    for label in labels:
        if label["type"] == "hard":
            frame = label["frame"]
            windows.append((frame - hard_tolerance, frame + hard_tolerance))
        else:
            windows.append((label["start"], label["end"]))

    # As in evaluate.boundary_f1, augmenting paths avoid order-dependent missed matches.
    edges = [sorted((i for i, (start, end) in enumerate(windows) if start <= frame <= end),
                    key=lambda i: abs(frame - sum(windows[i]) / 2)) for frame in frames]
    matched_labels: dict[int, int] = {}

    def augment(prediction: int, seen: set[int]) -> bool:
        for label in edges[prediction]:
            if label in seen:
                continue
            seen.add(label)
            if label not in matched_labels or augment(matched_labels[label], seen):
                matched_labels[label] = prediction
                return True
        return False

    for prediction in range(len(frames)):
        augment(prediction, set())
    matches = [{"label": label, "prediction": prediction} for label, prediction in sorted(matched_labels.items())]
    found = len(matches)
    missed_labels = [i for i in range(len(labels)) if i not in matched_labels]
    matched_predictions = set(matched_labels.values())
    extra_predictions = [i for i in range(len(frames)) if i not in matched_predictions]
    missed, extra = len(missed_labels), len(extra_predictions)
    f1 = 2 * found / (2 * found + missed + extra) if found or missed or extra else 1.0
    return {"matches": matches, "misses": missed, "extra_cuts": extra, "missed_labels": missed_labels,
            "extra_predictions": extra_predictions, "f1": round(f1, 3)}


def compare(data: dict) -> dict:
    """Return per-clip comparisons while keeping failed runs separate."""
    dataset = data["dataset"]
    if not all(isinstance(dataset.get(key), str) and dataset[key].strip() for key in ("name", "version")):
        raise ValueError("dataset needs a name and version")
    if not data["detectors"] or not all(isinstance(v, str) and v.strip() for v in data["detectors"].values()):
        raise ValueError("each detector needs a version")
    result = {"dataset": data["dataset"], "detectors": data["detectors"], "clips": []}
    for clip in data["clips"]:
        fps = clip["fps"]
        if not isinstance(fps, (int, float)) or isinstance(fps, bool) or not math.isfinite(fps) or fps <= 0:
            raise ValueError(f"{clip['id']}: fps must be a positive finite number")
        labels = clip["labels"]
        for label in labels:
            if label["type"] == "hard":
                values = [label["frame"]]
            elif label["type"] == "gradual":
                values = [label["start"], label["end"]]
                if values[0] > values[1]:
                    raise ValueError(f"{clip['id']}: transition start exceeds end")
            else:
                raise ValueError(f"{clip['id']}: unknown label type {label['type']!r}")
            if any(not isinstance(x, (int, float)) or isinstance(x, bool) or not math.isfinite(x) or x < 0 for x in values):
                raise ValueError(f"{clip['id']}: invalid label frame")

        runs = {}
        if set(clip["runs"]) != set(data["detectors"]):
            raise ValueError(f"{clip['id']}: provide a run for each detector")
        for detector, run in clip["runs"].items():
            if run["status"] == "failed":
                if not isinstance(run["error"], str) or not run["error"].strip():
                    raise ValueError(f"{clip['id']}/{detector}: failed runs need an error")
                runs[detector] = {"status": "failed", "error": run["error"]}
            elif run["status"] == "ok":
                frames = run["frames"]
                if not isinstance(frames, list) or any(not isinstance(x, (int, float)) or isinstance(x, bool)
                                                        or not math.isfinite(x) or x < 0 for x in frames):
                    raise ValueError(f"{clip['id']}/{detector}: invalid prediction frames")
                runs[detector] = {"status": "ok", "frames": frames, "one_frame": score(labels, frames, 1),
                                  "100_ms": score(labels, frames, fps * 0.1)}
            else:
                raise ValueError(f"{clip['id']}/{detector}: unknown run status")
        result["clips"].append({"id": clip["id"], "fps": fps, "labels": labels, "runs": runs})
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("predictions", type=Path, help="JSON file containing labels and saved predictions")
    args = parser.parse_args()
    try:
        data = json.loads(args.predictions.read_text(encoding="utf-8"))
        result = compare(data)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"{parser.prog}: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
