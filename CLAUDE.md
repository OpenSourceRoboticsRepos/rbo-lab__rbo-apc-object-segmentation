# CLAUDE.md

## What this is

Code and preprocessed data for Jonschkowski, Eppner, Höfer, Martín-Martín, Brock, "Probabilistic Multi-Class
Segmentation for the Amazon Picking Challenge" (IROS 2016), the RBO (TU Berlin) perception system that won the
2015 APC. Given an RGB-D image of one shelf bin and the list of objects known to be in it, it returns the
segment of a target object. Per-pixel features (color, edge, missing 3D, height 3D, height 2D, distance to the
shelf) are turned into per-object likelihoods by histogram back-projection, combined with Bayes' rule into
posterior images, labeled (max / max smooth / graph cut), a segment is selected, and post-processed (convex
hull, shrinking oversized segments, greedy re-labeling). No neural networks; "training" just builds feature
histograms (or a random forest in the variants). Python 2.7 only (cPickle, `iteritems`, `print` statements,
`plt.hold`).

## Layout

- `main.py` - all paper experiments (`experiment_APC`, `experiment_our_method`, `experiment_candidates`,
  `experiment_baseline` (CRF on RGB-D with random-forest unaries + graph cut), `experiment_single_features`,
  `experiment_removed_features`, `experiment_segmentation`, `experiment_reseg_and_postproc`, `experiment_model`)
  and the matching `display_*` plotting functions; `__main__` runs them all (hours on CPU). Results are pickled
  to `data/experiment_results/<experiment>/<timestamp>.pkl` (+ `.svg` plots).
- `probabilistic_segmentation.py` - `ProbabilisticSegmentation` (labeling, selection, post-processing; graph cut
  via `pygco.cut_simple` / `cut_from_graph`), `ProbabilisticSegmentationBP` (likelihood back-projection, the
  paper's method), `ProbabilisticSegmentationRF` (random-forest posteriors; CRF baseline and variant C.4).
- `apc_data.py` - `APCDataSet` / `APCSample` (feature images, bin mask, object masks, candidate objects);
  can recompute caches from the raw `rbo_apc.zip` (not included, see README).
- `utils.py` - feature computations, `Display` plotting helper (`utils.global_display()` must be called first).
- `data/cache/*.pkl` (~720 MB, Python 2 pickles of numpy 1.x arrays) - datasets: `berlin_selected` (training,
  171 images), `berlin_runs/1..3` (66 targets), `seattle_runs/1..5` (107 targets), `seattle_test` (the 12-image
  APC competition run), `berlin_samples`.
- `setup.py` - nominal (refers to a non-existent `concarne` package); not needed, run from the repo root.

## Build / run (upstream)

```bash
pip install --user pygco      # plus python-opencv, sklearn >= 0.16, matplotlib >= 1.5 (Python 2.7)
python main.py                # all experiments + plots
```

## Docker (replication)

- `Dockerfile` (`ubuntu:16.04`): distro Python 2.7 with numpy 1.11, scipy 0.17, scikit-learn 0.17, matplotlib
  1.5.1 (Agg), OpenCV 2.4.9; `docker/install_pygco.sh` builds pygco 0.0.16 from the PyPI sdist after
  pre-fetching `gco-v3.0.zip` (original zcu.cz host, uwaterloo fallback). CPU only. `.dockerignore` drops `.git`.
- `docker/run_demo.py` (default CMD): loads the cached datasets and runs selected paper experiments through
  `main.py`'s own functions; `DEMO_EXPERIMENTS` = subset of `apc our_method baseline segmentation` (default
  `apc our_method`). Prints mean precision / recall / F0.5 per test set, the per-object and per-bin-size
  table (Fig. 4), compares the APC run with the paper (P 0.91, R 0.73, F0.5 0.864) and ends with
  `[demo] RESULT: PASS|FAIL`. Mount `-v $PWD/results:/work/data/experiment_results` to keep pickles, PNG
  overlays of the APC-run segments and SVG plots.

```bash
docker build --progress=plain -t osrr/rbo-lab__rbo-apc-object-segmentation:demo .
docker run --rm -e NVIDIA_VISIBLE_DEVICES=void -v $PWD/results:/work/data/experiment_results \
    osrr/rbo-lab__rbo-apc-object-segmentation:demo
docker run --rm -e NVIDIA_VISIBLE_DEVICES=void -e DEMO_EXPERIMENTS=baseline osrr/rbo-lab__rbo-apc-object-segmentation:demo
docker run --rm -e NVIDIA_VISIBLE_DEVICES=void osrr/rbo-lab__rbo-apc-object-segmentation:demo python main.py   # everything
```

<!-- osrr-prebuilt-image -->
- Prebuilt image (instead of building): the fork's GitHub Actions workflow (`.github/workflows/osrr-docker.yml`)
  builds this Dockerfile on every push to `osrr-replication` and publishes it as a public package (linux/amd64):
  `docker pull ghcr.io/opensourceroboticsrepos/rbo-lab__rbo-apc-object-segmentation:demo`
  `docker tag ghcr.io/opensourceroboticsrepos/rbo-lab__rbo-apc-object-segmentation:demo osrr/rbo-lab__rbo-apc-object-segmentation:demo`
  then use the same `docker run` command as above. The demo itself still runs locally (data/GPU as noted above).

Note: on the GitHub mirror the four `data/cache` pickles over 100 MB (berlin_samples, berlin_selected,
training_berlin_all, training_berlin_selected) are absent; the Dockerfile runs `docker/fetch_cache.sh`,
which downloads any missing ones from the upstream GitLab (about 500 MB).
