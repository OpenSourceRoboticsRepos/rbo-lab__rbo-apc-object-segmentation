# Docker image for rbo-apc-object-segmentation (Jonschkowski et al., "Probabilistic
# Multi-Class Segmentation for the Amazon Picking Challenge", IROS 2016).
#
# Python 2.7 code from 2016 (cPickle, dict.iteritems, plt.hold): built on Ubuntu 16.04 with
# the distro's python-opencv 2.4 / numpy 1.11 / scipy 0.17 / scikit-learn 0.17 / matplotlib 1.5,
# plus pygco (gco_python graph cuts) for the CRF baseline and the "simple_cut"/"edge_cut"
# variants. CPU only; the preprocessed data (data/cache/*.pkl, ~720 MB) is in the repo.
#
# Build:
#   docker build --progress=plain -t osrr/rbo-lab__rbo-apc-object-segmentation:demo .
# Demo (default command; trains the per-object probabilistic models on berlin_selected and
# evaluates the full method on berlin_runs / seattle_runs / seattle_test, prints per-dataset
# precision / recall / F0.5, the per-object table and "[demo] RESULT: PASS|FAIL"):
#   docker run --rm --name osrr_rbo -e NVIDIA_VISIBLE_DEVICES=void \
#       -v $PWD/results:/work/data/experiment_results \
#       osrr/rbo-lab__rbo-apc-object-segmentation:demo
# Options (env): DEMO_EXPERIMENTS="our_method apc baseline segmentation" (default "our_method apc"),
#   DEMO_MAX_SAMPLES=<n> (limit evaluation samples per dataset, default all).
# Full paper script (all experiments and plots, many hours on CPU):
#   docker run --rm ... osrr/rbo-lab__rbo-apc-object-segmentation:demo python main.py
FROM ubuntu:16.04

ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 LC_ALL=C.UTF-8 MPLBACKEND=Agg PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
        python python-dev python-pip python-setuptools python-wheel \
        python-numpy python-scipy python-sklearn python-matplotlib python-opencv \
        cython build-essential wget ca-certificates unzip \
    && rm -rf /var/lib/apt/lists/*

# pygco (gco_python bindings to Boykov/Kolmogorov GCO v3). The PyPI sdist of 2016 builds the
# extension from the bundled gco sources; pin it and the last pip for Python 2.7.
COPY docker/install_pygco.sh /tmp/install_pygco.sh
RUN bash /tmp/install_pygco.sh

WORKDIR /work
COPY . /work
# fetch the >100 MB cache pickles if this checkout lacks them (GitHub mirror)
RUN bash docker/fetch_cache.sh && mkdir -p /work/data/experiment_results

CMD ["python", "docker/run_demo.py"]
