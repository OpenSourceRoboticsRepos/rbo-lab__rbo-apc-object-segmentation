# -*- coding: utf-8 -*-
"""Headless demo for rbo-apc-object-segmentation (Python 2.7).

Runs experiments of the IROS 2016 paper through the repo's own functions in main.py
(experiment_APC, experiment_our_method, experiment_baseline, experiment_segmentation) on
the cached data in data/cache, prints mean precision / recall / F0.5 per test set, and
compares with the paper. Prints "[demo] RESULT: PASS|FAIL" (exit code 0|1).

Environment:
  DEMO_EXPERIMENTS  space separated subset of: apc our_method baseline segmentation
                    (default: "apc our_method")
  DEMO_RESULTS      output dir (default: data/experiment_results)
  DEMO_TOL          tolerance on the APC-run F0.5 vs. the paper's 0.864 (default 0.05)
"""
from __future__ import print_function
import os, sys, time
import cPickle as pickle
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
os.chdir(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import matplotlib
matplotlib.use('Agg')
import utils
import main
from main import f_score

PAPER_APC = {'precision': 0.91, 'recall': 0.73, 'f05': 0.864}


def summarize(results, label):
    """results: {method: {'precisions': {mode: [...]}, 'recalls': {...}}} -> {(method, mode): (p, r, f)}"""
    out = {}
    print('\n[demo] {}'.format(label))
    print('[demo]   {:<26s} {:<16s} {:>4s} {:>9s} {:>7s} {:>6s}'.format('method', 'test set', 'n', 'precision', 'recall', 'F0.5'))
    for method in sorted(results):
        for mode in sorted(results[method]['precisions']):
            p = float(np.mean(results[method]['precisions'][mode]))
            r = float(np.mean(results[method]['recalls'][mode]))
            f = f_score(p, r, 0.5)
            n = len(results[method]['precisions'][mode])
            out[(method, mode)] = (p, r, f)
            print('[demo]   {:<26s} {:<16s} {:>4d} {:>9.3f} {:>7.3f} {:>6.3f}'.format(method, mode, n, p, r, f))
    return out


def per_object(results, runs=('seattle_runs', 'berlin_runs')):
    res = results['our_method']
    stats, nstats = {}, {}
    for run in runs:
        for obj, cands, r, p in zip(res['desired_objects'][run], res['candidate_objects'][run],
                                    res['recalls'][run], res['precisions'][run]):
            stats.setdefault(obj, []).append((p, r))
            nstats.setdefault(len(cands) - 1, []).append((p, r))
    rows = []
    for obj, v in stats.items():
        p, r = np.mean([x[0] for x in v]), np.mean([x[1] for x in v])
        rows.append((f_score(p, r, 0.5), obj, p, r, len(v)))
    rows.sort()
    print('\n[demo] Performance by object (berlin_runs + seattle_runs, Fig. 4), sorted by F0.5:')
    for f, obj, p, r, n in rows:
        print('[demo]   {:<42s} n={:<3d} P={:.2f} R={:.2f} F0.5={:.3f}'.format(obj, n, p, r, f))
    print('[demo] Performance by number of objects in bin:')
    for k in sorted(nstats):
        v = nstats[k]
        p, r = np.mean([x[0] for x in v]), np.mean([x[1] for x in v])
        print('[demo]   {} object(s): n={:<3d} P={:.2f} R={:.2f} F0.5={:.3f}'.format(k, len(v), p, r, f_score(p, r, 0.5)))
    return rows


def load(fn):
    with open(fn, 'rb') as f:
        return pickle.load(f)


if __name__ == '__main__':
    t0 = time.time()
    exps = os.environ.get('DEMO_EXPERIMENTS', 'apc our_method').split()
    results_path = os.environ.get('DEMO_RESULTS', os.path.join('data', 'experiment_results'))
    tol = float(os.environ.get('DEMO_TOL', '0.05'))
    utils.global_display()

    names = ['berlin_runs/' + str(i + 1) for i in range(3)] + ['berlin_samples', 'berlin_selected'] \
        + ['seattle_runs/' + str(i + 1) for i in range(5)] + ['seattle_test']
    datasets = main.load_datasets(names, './data/', './data/cache')
    datasets['berlin_runs'] = main.combine_datasets([datasets['berlin_runs/' + str(i + 1)] for i in range(3)])
    datasets['seattle_runs'] = main.combine_datasets([datasets['seattle_runs/' + str(i + 1)] for i in range(5)])
    for n in ['berlin_selected', 'berlin_runs', 'seattle_runs', 'seattle_test']:
        print('[demo] dataset {:<16s} {:>4d} images'.format(n, len(datasets[n].samples)))

    checks = []

    if 'apc' in exps:
        print('\n[demo] A.1 Performance in the APC run (train: berlin_selected+berlin_runs+seattle_runs, test: seattle_test)')
        fn = main.experiment_APC(dict(datasets), results_path)
        s = summarize(load(fn), 'A.1 APC run (paper Fig. 3: P=0.91 R=0.73 F0.5=0.864)')
        p, r, f = s[('our_method', 'seattle_test')]
        ok = abs(f - PAPER_APC['f05']) <= tol
        print('[demo] APC run: precision {:.3f} (paper 0.91), recall {:.3f} (paper 0.73), F0.5 {:.3f} (paper 0.864) -> {}'.format(
            p, r, f, 'match' if ok else 'MISMATCH'))
        checks.append(('APC F0.5 within {} of 0.864'.format(tol), ok))

    if 'our_method' in exps:
        print('\n[demo] A.2 Performance by object (train: berlin_selected)')
        fn = main.experiment_our_method(datasets, results_path)
        res = load(fn)
        s = summarize(res, 'A.2 our method, trained on berlin_selected')
        per_object(res)
        try:
            main.display_experiment_objects(fn)
        except Exception as e:
            print('[demo] (plot failed: {})'.format(e))
        f_s = s[('our_method', 'seattle_runs')][2]
        f_b = s[('our_method', 'berlin_runs')][2]
        f_t = s[('our_method', 'berlin_selected')][2]
        # paper: performance "stays almost constant when going from training to test set and
        # even when going to data collected in Seattle"
        ok = f_s > 0.7 and f_b > 0.7 and abs(f_t - f_s) < 0.15
        checks.append(('our method F0.5 > 0.7 on berlin_runs/seattle_runs and close to training', ok))

    if 'baseline' in exps:
        print('\n[demo] B. Comparison to CRF (RGB-D random forest + graph cut)')
        fn = main.experiment_baseline(datasets, results_path)
        s = summarize(load(fn), 'B. CRF baseline vs. our method (paper Fig. 7)')
        try:
            main.display_experiment_baseline(fn)
        except Exception as e:
            print('[demo] (plot failed: {})'.format(e))
        ours = s[('Our method', 'seattle_runs')][2]
        best_crf = max(v[2] for (m, mode), v in s.items() if m.startswith('CRF') and mode == 'seattle_runs')
        print('[demo] seattle_runs F0.5: our method {:.3f}, best CRF {:.3f}'.format(ours, best_crf))
        checks.append(('our method beats CRF baseline on seattle_runs', ours > best_crf))

    if 'segmentation' in exps:
        print('\n[demo] C.2 Pixel labeling and selection')
        fn = main.experiment_segmentation(datasets, results_path)
        summarize(load(fn), 'C.2 pixel labeling x selection (paper Fig. 9a)')
        try:
            main.display_experiment_segmentation(fn)
        except Exception as e:
            print('[demo] (plot failed: {})'.format(e))

    print('\n[demo] checks:')
    for name, ok in checks:
        print('[demo]   [{}] {}'.format('ok' if ok else 'FAIL', name))
    print('[demo] elapsed {:.1f} min'.format((time.time() - t0) / 60.0))
    passed = bool(checks) and all(ok for _, ok in checks)
    print('[demo] RESULT: {}'.format('PASS' if passed else 'FAIL'))
    sys.exit(0 if passed else 1)
