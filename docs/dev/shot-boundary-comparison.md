# Comparing saved shot-boundary predictions

Run `python3 scripts/compare_shot_boundaries.py predictions.json` to print JSON. The input contains a dataset name and version, detector names and versions, and a run for every detector on every clip. Frame indices start at zero. For example:

```json
{
  "dataset": {"name": "transitions", "version": "1"},
  "detectors": {"tool-a": "1.0", "tool-b": "2.0"},
  "clips": [{
    "id": "clip-1", "fps": 30,
    "labels": [{"type": "hard", "frame": 30}, {"type": "gradual", "start": 60, "end": 78}],
    "runs": {
      "tool-a": {"status": "ok", "frames": [30, 70]},
      "tool-b": {"status": "failed", "error": "decoder error"}
    }
  }]
}
```

Use `{"status": "ok", "frames": []}` for a successful run with no cuts. Failed runs are reported without scores. Each successful run has `one_frame` and `100_ms` scores. The two tolerances apply to hard cuts, with 100 ms converted using the clip's frame rate. Gradual transitions accept predictions inside the same inclusive labeled interval in both scores. Each prediction and label can be matched at most once, including when windows overlap. `matches`, `missed_labels` and `extra_predictions` contain zero-based indices into `labels` and `frames`; `misses`, `extra_cuts` and `f1` summarize the result. F1 is 1 when both lists are empty.
