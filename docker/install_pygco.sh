#!/usr/bin/env bash
# Build and install pygco 0.0.16 (gco_python, Cython bindings to GCO v3.0 graph cuts) for
# Python 2.7. Its setup.py downloads gco-v3.0.zip at build time; fetch it first, with a
# fallback mirror in case the original host has gone away.
set -euo pipefail
cd /tmp
wget -q https://files.pythonhosted.org/packages/source/p/pygco/pygco-0.0.16.tar.gz
tar xzf pygco-0.0.16.tar.gz
cd pygco-0.0.16
wget -q -O gco-v3.0.zip http://home.zcu.cz/~mjirik/lisa/install/gco-v3.0.zip \
  || wget -q -O gco-v3.0.zip https://vision.cs.uwaterloo.ca/files/gco-v3.0.zip
python setup.py build_ext
python setup.py install
cd / && rm -rf /tmp/pygco-0.0.16*
python -c "import pygco; print('pygco OK: ' + pygco.__file__)"
