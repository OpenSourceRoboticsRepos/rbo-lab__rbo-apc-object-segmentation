#!/bin/bash
# The four data/cache pickles over 100 MB are in the upstream GitLab repo but cannot be stored on
# GitHub, so the OpenSourceRoboticsRepos mirror lacks them. Download any that are missing.
set -e
BASE=https://gitlab.tubit.tu-berlin.de/rbo-lab/rbo-apc-object-segmentation/-/raw/master/data/cache
for f in berlin_samples.pkl berlin_selected.pkl training_berlin_all.pkl training_berlin_selected.pkl; do
  [ -s "data/cache/$f" ] && continue
  echo "fetching data/cache/$f"
  wget -q -O "data/cache/$f" "$BASE/$f"
done
