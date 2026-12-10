---
venue: IROS
year: 2016
repo: rbo-lab__rbo-apc-object-segmentation
url: https://gitlab.tubit.tu-berlin.de/rbo-lab/rbo-apc-object-segmentation
commit: e13a515
paper: Probabilistic Multi-Class Segmentation for the Amazon Picking Challenge
languages: Python 2.7
ros: none
upstream_docker: none
replication_files: CLAUDE.md, Dockerfile, .dockerignore, docker/install_pygco.sh, docker/run_demo.py
base_image: ubuntu:16.04
gpu_required: "no"
data: bundled (data/cache/*.pkl, 720 MB preprocessed feature images and masks)
demo: "paper experiments A.1 (APC competition run, 12 targets) and A.2 (performance by object, 66 Berlin + 107 Seattle targets) through main.py's own functions; optional B (CRF baseline) and C.2 (pixel labeling x selection)"
run_command: docker build -t osrr/rbo-lab__rbo-apc-object-segmentation:demo . && docker run --rm -e NVIDIA_VISIBLE_DEVICES=void -v $PWD/results:/work/data/experiment_results osrr/rbo-lab__rbo-apc-object-segmentation:demo
result: success
result_detail: "APC run (seattle_test, 12 targets): P 0.905 R 0.730 F0.5 0.864, identical to paper Fig. 3 (91%/73%/0.864); by object (train Berlin): F0.5 0.781 berlin_runs, 0.766 seattle_runs, worst index cards/paper mate/highlighters, best stir sticks/cheezits/plush eggs as in paper; CRF baseline 0.759 train vs <=0.603 seattle_runs; max-smooth/max-smooth best labeling+selection"
fixes: Python 2.7 stack from Ubuntu 16.04 apt (sklearn 0.17, matplotlib 1.5.1, OpenCV 2.4.9); pygco 0.0.16 built from the PyPI sdist with gco-v3.0.zip pre-fetched (mirror fallback); Agg backend for headless plots; paper PDF only via Wayback (TU Berlin link 404)
image_size: 1.47 GB
build_minutes: 2
work_minutes: 60
date: "2026-12-10"
---

## Summary

The repository holds the Python 2.7 code and the preprocessed data (720 MB of pickled feature images and
masks) for the RBO team's object segmentation in the 2015 Amazon Picking Challenge, which the team won.
The method is not a neural network. It builds per-object feature likelihoods (color, edge, missing 3D,
height 3D/2D, distance to shelf) from labeled images by histogram back-projection, combines them with
Bayes' rule into posterior images, labels and selects a segment, and post-processes it. The replication
runs the unmodified code on Ubuntu 16.04's own Python 2.7 stack (scikit-learn 0.17, matplotlib 1.5.1,
OpenCV 2.4.9) with pygco built from source. The demo calls the paper's own experiment functions from
`main.py`.

The headline number reproduces exactly. On the actual APC competition run (12 targets), we get mean
precision 0.905, recall 0.730 and F0.5 0.864. The paper's Fig. 3 gives 91% / 73% / 0.864. The qualitative
findings of Sections V-A.2, V-B and V-C.2 also hold. CPU only, about 1 min for the default demo and
19 min for the optional CRF baseline plus the labeling/selection grid.

## Repository

- `main.py`: all paper experiments and plotting functions. `__main__` runs everything (A.1 to C.4),
  which takes hours on CPU because of the candidate sweep (21 runs) and the random-forest variants.
- `probabilistic_segmentation.py`: `ProbabilisticSegmentationBP` (the paper's method) and
  `ProbabilisticSegmentationRF` (random-forest posteriors, used by the CRF baseline and variant C.4).
  Graph cuts come from `pygco` (gco_python).
- `apc_data.py`, `utils.py`: dataset classes, features and plotting.
- `data/cache/*.pkl`: the test sets match the paper. `berlin_runs` has 35 images with 66 targets,
  `seattle_runs` has 55 images with 107 targets, and `seattle_test` has 12 targets. `berlin_selected`
  (171 images, 161 targets) is the training set. The raw data (`rbo_apc.zip`, tubcloud) is not needed.
- There was no Docker setup. `setup.py` is a leftover template (it refers to a `concarne` package).
  The README's paper link (TU Berlin) is 404, but the PDF is in the Wayback Machine.

## Steps

1. Read the README and `main.py`. The code is Python 2 only (cPickle, `iteritems`, `print` statements,
   `plt.hold`), and the pickles hold Python 2 / numpy 1.x objects. So I used the distro packages of
   Ubuntu 16.04 (2016) and did not port the code. The "training" is histogram estimation (and random
   forests for the baselines), not a neural network, so it is in scope.
2. pygco: the PyPI sdist 0.0.16 (mjirik/gco_python) bundles only the GCO `.cpp` files. Its
   `setup.py` downloads `gco-v3.0.zip` from `home.zcu.cz` at build time. That host still answers, but
   `docker/install_pygco.sh` pre-fetches the zip with a fallback to `vision.cs.uwaterloo.ca`, then builds
   with the apt Cython 0.23. Its `cut_simple` / `cut_from_graph` API matches the code.
3. The first build succeeded (about 2 min, image 1.47 GB). A quick load check showed all cached
   datasets load with numpy 1.11, sklearn 0.17 and cv2 2.4.9.
4. Wrote `docker/run_demo.py`. It calls `experiment_APC`, `experiment_our_method`, `experiment_baseline`
   and `experiment_segmentation` from `main.py` unchanged. It summarizes the pickled results (mean
   precision/recall, F0.5 as in the paper), adds per-object and per-bin-size tables, keeps the repo's
   own plots (SVG, plus PNG overlays of the APC-run segments), and checks results against the paper.
   It uses the Agg backend for headless plotting.
5. Default run (`apc our_method`): PASS in about 1 min. Optional run (`baseline segmentation`): PASS
   in 19 min on 3 CPUs. No errors and no fixes were needed in the upstream code.

## Result

Default demo:
```
[demo] A.1 APC run (paper Fig. 3: P=0.91 R=0.73 F0.5=0.864)
[demo]   our_method                 seattle_test       12     0.905   0.730  0.864
[demo] APC run: precision 0.905 (paper 0.91), recall 0.730 (paper 0.73), F0.5 0.864 (paper 0.864) -> match
[demo] A.2 our method, trained on berlin_selected
[demo]   our_method                 berlin_runs        66     0.821   0.654  0.781
[demo]   our_method                 berlin_selected   161     0.793   0.746  0.783
[demo]   our_method                 seattle_runs      107     0.780   0.716  0.766
[demo] Performance by object (berlin_runs + seattle_runs, Fig. 4), sorted by F0.5:
[demo]   mead_index_cards                           n=7   P=0.45 R=0.49 F0.5=0.454
[demo]   paper_mate_12_count_mirado_black_warrior   n=7   P=0.53 R=0.45 F0.5=0.516
[demo]   sharpie_accent_tank_style_highlighters     n=8   P=0.65 R=0.55 F0.5=0.627
  ...
[demo]   kyjen_squeakin_eggs_plush_puppies          n=7   P=0.92 R=0.85 F0.5=0.906
[demo]   cheezit_big_original                       n=7   P=0.93 R=0.84 F0.5=0.911
[demo]   genuine_joe_plastic_stir_sticks            n=7   P=0.95 R=0.86 F0.5=0.934
[demo] Performance by number of objects in bin:
[demo]   1 object(s): n=31  P=0.83 R=0.77 F0.5=0.816
[demo]   2 object(s): n=74  P=0.86 R=0.73 F0.5=0.832
[demo]   3 object(s): n=60  P=0.70 R=0.61 F0.5=0.682
[demo]   [ok] APC F0.5 within 0.05 of 0.864
[demo]   [ok] our method F0.5 > 0.7 on berlin_runs/seattle_runs and close to training
[demo] RESULT: PASS
```
The three worst objects (index cards, paper mate, highlighters) and the three best (stir sticks,
cheezits, plush eggs) are exactly the ones named in Sec. V-A.2.

`DEMO_EXPERIMENTS="baseline segmentation"` (F0.5; training set / berlin_runs / seattle_runs):
```
Our method          0.783 / 0.781 / 0.766
CRF RGB-D (0.00)    0.759 / 0.581 / 0.545
CRF RGB-D (0.005)   0.769 / 0.606 / 0.603
CRF RGB-D (0.01)    0.755 / 0.585 / 0.597
CRF RGB-D (0.08)    0.464 / 0.349 / 0.443
[demo] seattle_runs F0.5: our method 0.766, best CRF 0.603
seattle_runs, labeling x selection: max_smooth/max_smooth 0.736 (best), simple_cut/max_smooth 0.722,
edge_cut/max_smooth 0.723, max/max_smooth 0.699, */largest 0.637-0.663, */all 0.556-0.660 (max/all worst)
[demo] RESULT: PASS
```
These numbers support the paper's claims. The CRF works on its training data but does not generalize,
and regularization does not help (Fig. 7). Our method stays nearly constant from training to Seattle.
The selection method matters more than the labeling, Max is worst (especially with select-all), and
max smooth for both steps is best (Fig. 9a).

## How to reproduce

```bash
git clone -b osrr-replication https://github.com/OpenSourceRoboticsRepos/rbo-lab__rbo-apc-object-segmentation.git
cd rbo-lab__rbo-apc-object-segmentation
docker build --progress=plain -t osrr/rbo-lab__rbo-apc-object-segmentation:demo .
mkdir -p results
docker run --rm -e NVIDIA_VISIBLE_DEVICES=void -v $PWD/results:/work/data/experiment_results \
    osrr/rbo-lab__rbo-apc-object-segmentation:demo                 # A.1 + A.2, ~1 min
docker run --rm -e NVIDIA_VISIBLE_DEVICES=void -e "DEMO_EXPERIMENTS=baseline segmentation" \
    -v $PWD/results:/work/data/experiment_results osrr/rbo-lab__rbo-apc-object-segmentation:demo   # B + C.2, ~20 min
docker run --rm -e NVIDIA_VISIBLE_DEVICES=void osrr/rbo-lab__rbo-apc-object-segmentation:demo python main.py   # all, hours
```
Without `-e NVIDIA_VISIBLE_DEVICES=void`, the run works the same on hosts with a default runc runtime.

## Limitations / notes

- The paper gives most results only as plots (Figs. 4, 6 to 10), without numeric values. Only the
  APC-run numbers (Fig. 3 caption) can be compared exactly. For the rest we checked the qualitative
  claims in the text.
- We did not run C.1 (features), C.3 (re-labeling/post-processing), C.4 (random forest) or A.3
  (candidate sweep, 21 x evaluation) in the demo. They are in `python main.py`.
- The demo uses the bundled preprocessed caches. Recomputing them from the raw `rbo_apc.zip`
  (`compute_datasets`) was not tried.
- CPU only; no GPU path exists or is needed.

## Publishing note (2026-12-10)

The upstream GitLab history contains four `data/cache` pickles over GitHub's 100 MB limit
(berlin_samples, berlin_selected, training_berlin_all, training_berlin_selected), so the
OpenSourceRoboticsRepos mirror has them stripped and the fork branch is built on the mirror's master.
The Dockerfile now runs `docker/fetch_cache.sh`, which downloads any missing pickle from the upstream
GitLab raw URLs (about 500 MB); a build from the mirror checkout was verified to print `[demo] RESULT: PASS`.
