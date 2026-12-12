# Model files

`.pt` weights aren't included in this export (they're binary and weren't
uploaded) — this folder is where they belong once you move them over.
`config.py` now expects them **here**, not loose in the backend root.

## Move these 7 files in — `app.py` actually loads them

| File                 | Used as               | Loaded in app.py as     |
|----------------------|------------------------|--------------------------|
| `yolov8n.pt`          | general object detection | `model`                |
| `best_signs_v1.pt`    | road signs              | `model_signs`            |
| `tree-door.pt`        | doors / trees           | `model_doors_trees`      |
| `best_v3.pt`          | stairs / crossings      | `model_stairs_crossing`  |
| `road_damage_best.pt` | potholes / road damage  | `model_potholes`         |
| `currency.pt`         | currency notes          | `model_currency`         |
| `best_1.pt`           | coins                   | `model_coins`            |

## Not referenced anywhere in app.py or app1.py

These were sitting in the old `backend/` root but nothing in the code
loads them. Before deleting, it's worth a quick project-wide search (in
case something outside `app.py`/`app1.py` uses them), but they're very
likely stale/superseded versions safe to drop:

- `best.pt` (6.1 MB)
- `best1.pt` (6.1 MB)
- `best_v2.pt` (22 MB) — superseded by `best_v3.pt`
- `best_v4.pt` (22 MB) — a *newer* version than `best_v3.pt` that the code
  never switched to. Worth checking: is `best_v4.pt` actually meant to
  replace `best_v3.pt` for stairs/crossing detection? If so, update
  `MODEL_PATHS["stairs_crossing"]` in `config.py` and drop `best_v3.pt`
  instead.
- `currency_model.pt` (6.1 MB) — possibly an earlier version of `currency.pt`

Dropping the 4 truly-dead ones (`best.pt`, `best1.pt`, `best_v2.pt`,
`currency_model.pt`) removes about 40 MB of dead weight from the repo.

## Renaming (optional)

The original filenames (`best_v3.pt`, `best_1.pt`, etc.) don't say what
they detect, which is how duplicates like this pile up in the first
place. If you want more descriptive names, rename the files and update
the paths in `config.py`'s `MODEL_PATHS` dict to match — that's the only
place they're referenced.

## Git and large files

`.pt` files are binary and can be tens of MB each — the updated
`.gitignore` excludes `models/*.pt` by default so they don't bloat your
git history. If you do want them version-controlled, use
[Git LFS](https://git-lfs.com/) rather than committing them directly.
