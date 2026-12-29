"""Signal, decay and representation metrics. Unavailable values are None."""
import warnings

import numpy as np

RATE = 16000
FACTORS = ('content', 'speaker', 'prosody', 'room')
# Units and direction for exports.
UNITS = dict(si_snr=('dB', 'higher'), stoi=('0-1', 'higher'), rir_nmse=('ratio', 'lower'),
             edr_mae=('dB', 'lower'), swap_consistency=('0-1', 'higher'), mig=('0-1', 'higher'),
             sap=('0-1', 'higher'))


def array(x):
    return np.asarray(x.detach().cpu() if hasattr(x, 'detach') else x, dtype=float)


def si_snr(reference, estimate):
    """Scale-invariant SNR in dB. Only meaningful for sample-aligned signals."""
    r, e = array(reference), array(estimate)
    if r.shape != e.shape:
        raise ValueError("Expected aligned signals of equal length")
    r, e = r-r.mean(), e-e.mean()
    if not r.any() or not e.any():
        return None
    target = (e@r)/(r@r)*r
    noise = e-target
    return float(10*np.log10((target@target+1e-12)/(noise@noise+1e-12)))


def stoi(reference, estimate):
    """Short-time objective intelligibility, or None without the optional pystoi package."""
    try:
        from pystoi import stoi as score
    except ImportError:
        return None
    with warnings.catch_warnings():
        # pystoi warns and returns 1e-5 when too little speech remains.
        warnings.simplefilter('error', RuntimeWarning)
        try:
            return float(score(array(reference), array(estimate), RATE))
        except RuntimeWarning:
            return None


def rir_nmse(reference, estimate):
    """Only meaningful when both responses share the same excitation."""
    r, e = array(reference), array(estimate)
    return float(((r-e)**2).sum()/(r**2).sum())


def decay_time(h):
    """T20-based decay time in seconds, or None when the response cannot support it.

    Skips the first 128 samples after the direct peak, truncates at the noise floor and
    requires 35 dB of range and a near-linear decay.
    """
    e = array(h)[128:]**2
    hop = RATE//100
    m = len(e)//hop
    if m < 10 or not e.any():
        return None
    env = e[:m*hop].reshape(m, hop).mean(1)
    floor = np.median(env[-max(3, m//10):])
    quiet = env < floor*10**.5
    end = next((k for k in range(m-3) if quiet[k:k+4].all()), m)
    if env[:max(1, m//20)].max() < floor*10**3.5 or end == 0:
        return None
    energy = np.cumsum(e[:end*hop][::-1])[::-1]
    db = 10*np.log10(np.maximum(energy/energy[0], 1e-12))
    i = np.flatnonzero((db <= -5) & (db >= -25))
    if len(i) < 50:
        return None
    slope, offset = np.polyfit(i/RATE, db[i], 1)
    unexplained = (db[i]-slope*i/RATE-offset).var()/db[i].var()
    return float(-60/slope) if slope < 0 and unexplained < .05 else None


def edr_mae(reference, estimate, bands=((0, 500), (500, 2000), (2000, 8000)), floor=-30):
    """Energy decay relief error in dB per frequency band, where the reference is above floor."""
    from scipy.signal import stft
    r, e = array(reference), array(estimate)
    n = max(len(r), len(e))
    def relief(h):
        f, _, z = stft(np.pad(h, (0, n-len(h))), RATE, nperseg=512, noverlap=384)
        power = np.stack([(abs(z[(f >= lo) & (f < hi)])**2).sum(0) for lo, hi in bands])
        tail = power[:, ::-1].cumsum(1)[:, ::-1]
        return 10*np.log10(np.maximum(tail/np.maximum(tail[:, :1], 1e-20), 1e-6))
    a, b = relief(r), relief(e)
    result = {f'{lo}-{hi}': float(abs(x-y)[x >= floor].mean()) for (lo, hi), x, y in zip(bands, a, b)}
    return dict(mean=float(np.mean(list(result.values()))), **result)


def pitch_corr(x, donor):
    """Correlation of voiced log-pitch contours after aligning voiced frames."""
    from roomproof.inference.controlled import analyze
    tracks = []
    for wave in (x, donor):
        f = analyze(wave)[1]
        v = np.log(f[f > 0])
        if len(v) < 5 or np.std(v) < 1e-6:
            return None
        tracks.append(np.interp(np.linspace(0, len(v)-1, 64), np.arange(len(v)), v))
    return float(np.corrcoef(*tracks)[0, 1])


def pitch_follow(source, donor, output):
    """Time-locked pitch transfer: (correlation, share of the source's voiced frames kept).

    The donor contour is mapped onto the source's voiced frames, as the swap defines it, and
    compared with the output frame by frame. pitch_corr misaligns when voiced frames get lost.
    """
    from roomproof.inference.controlled import analyze
    f0, d, g = (analyze(w)[1] for w in (source, donor, output))
    n = min(len(f0), len(g))
    f0, g, d = f0[:n], g[:n], np.log(d[d > 0])
    voiced = f0 > 0
    if voiced.sum() < 5 or len(d) < 5:
        return None, None
    goal = np.zeros(n)
    goal[voiced] = np.interp(np.linspace(0, len(d)-1, voiced.sum()), np.arange(len(d)), d)
    both = voiced & (g > 0)
    kept = float(both.sum()/voiced.sum())
    if both.sum() < 5 or goal[both].std() < 1e-6 or np.log(g[both]).std() < 1e-6:
        return None, kept
    return float(np.corrcoef(goal[both], np.log(g[both]))[0, 1]), kept


def swap_consistency(closeness, swapped):
    """Share of factors that ended up on the intended side of a swap.

    closeness maps each factor to (score against source, score against donor), higher is closer.
    The swapped factor should be closer to the donor and every other factor closer to the source.
    """
    sides = {}
    for factor in FACTORS:
        source, donor = closeness[factor]
        sides[factor] = None if source is None or donor is None else bool(
            donor > source if factor == swapped else source > donor)
    known = [v for v in sides.values() if v is not None]
    return dict(swap_consistency=float(np.mean(known)) if known else None,
                target_moved=sides.get(swapped), factor_sides=sides)


def probe(x, y, groups=None, seed=42):
    """Out-of-fold class probabilities from a regularized linear probe."""
    from sklearn.decomposition import PCA
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import GridSearchCV, StratifiedGroupKFold, StratifiedKFold
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    x, y = np.asarray(x, float), np.asarray(y)
    classes = np.unique(y)
    groups = np.arange(len(y)) if groups is None else np.asarray(groups)
    grouped = len(np.unique(groups)) < len(y)
    def folds(n):
        return (StratifiedGroupKFold if grouped else StratifiedKFold)(n, shuffle=True, random_state=seed)
    result = np.zeros((len(y), len(classes)))
    for train, test in folds(5).split(x, y, groups):
        # PCA keeps every direction. It only makes wide histograms cheaper to fit.
        model = make_pipeline(StandardScaler(), PCA(), LogisticRegression(max_iter=2000))
        inner = list(folds(3).split(x[train], y[train], groups[train]))
        search = GridSearchCV(model, {'logisticregression__C': [1e-4, 1e-2, 1]}, cv=inner,
                              scoring='neg_log_loss', error_score='raise')
        search.fit(x[train], y[train])
        assert len(search.classes_) == len(classes), 'A class is missing from a training fold'
        result[test] = search.predict_proba(x[test])
    return classes, result


def leakage(blocks, labels, speakers):
    """Probe every representation for every labelled factor, with speaker-bootstrap intervals.

    blocks: name -> (n, d) features. labels: name -> n class labels.
    Speaker identity is split by recording. All other factors hold out whole speakers.
    """
    from sklearn.metrics import balanced_accuracy_score, f1_score, log_loss
    rng = np.random.default_rng(910)
    speakers = np.asarray(speakers)
    members = [np.flatnonzero(speakers == s) for s in np.unique(speakers)]
    rows = []
    for factor, y in labels.items():
        y = np.asarray(y)
        prior = np.unique(y, return_counts=True)[1]/len(y)
        entropy = float(-(prior*np.log(prior)).sum())
        for block, x in blocks.items():
            classes, p = probe(x, y, None if factor == 'speaker' else speakers)
            guess = classes[p.argmax(1)]
            hit = guess == y
            draws = [hit[np.concatenate([members[k] for k in rng.integers(0, len(members), len(members))])].mean()
                     for _ in range(2000)]
            rows.append(dict(representation=block, factor=factor, classes=len(classes), n=len(y),
                balanced_accuracy=float(balanced_accuracy_score(y, guess)), chance=1/len(classes),
                macro_f1=float(f1_score(y, guess, average='macro')),
                accuracy=float(hit.mean()), accuracy_95=np.quantile(draws, [.025, .975]).tolist(),
                information=max(0., 1-log_loss(y, p, labels=classes)/entropy)))
    return rows


def gaps(rows, missing=None):
    """Block-level MIG and SAP: gap between the two most informative representations.

    The originals score single latent dimensions. RoomProof's latents are vectors, so each
    representation counts as one latent. MIG uses a probe-based lower bound on mutual
    information divided by label entropy. SAP uses chance-corrected balanced accuracy.
    Factors without ground truth are listed in missing and stay None.
    """
    result = {}
    for factor in dict.fromkeys(r['factor'] for r in rows):
        chosen = [r for r in rows if r['factor'] == factor]
        def gap(score):
            ranked = sorted(chosen, key=score, reverse=True)
            return float(score(ranked[0])-score(ranked[1])), ranked[0]['representation']
        mig, top = gap(lambda r: r['information'])
        sap, best = gap(lambda r: max(0., (r['balanced_accuracy']-r['chance'])/(1-r['chance'])))
        result[factor] = dict(mig=mig, mig_top=top, sap=sap, sap_top=best)
    for factor, reason in (missing or {}).items():
        result[factor] = dict(mig=None, sap=None, reason=reason)
    return result
