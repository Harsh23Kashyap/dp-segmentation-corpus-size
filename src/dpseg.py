"""Unigram Dirichlet process word segmentation (Goldwater, Griffiths and Johnson 2009, Appendix A, Eq. 16 and 17)."""
import math
import random
from collections import Counter


def read_corpus(path, start=0, stop=None):
    with open(path, encoding="utf-8") as f:
        lines = [ln.split() for ln in f if ln.strip()]
    return lines[start:stop]


def words_from_bounds(text, bounds):
    out, last = [], 0
    for j, b in enumerate(bounds, start=1):
        if b:
            out.append(text[last:j])
            last = j
    out.append(text[last:])
    return out


class Sampler:
    def __init__(self, utterances, alpha0=20.0, p_hash=0.5, rho=2.0, seed=0, init="utt"):
        self.rng = random.Random(seed)
        self.alpha0, self.p_hash, self.rho = alpha0, p_hash, rho
        self.texts = ["".join(u) for u in utterances]
        alphabet = set("".join(self.texts))
        self.p_phone = 1.0 / len(alphabet)
        self.bounds = []
        for t in self.texts:
            n = len(t) - 1
            if init == "utt":
                self.bounds.append([0] * n)
            else:
                self.bounds.append([1 if self.rng.random() < 0.5 else 0 for _ in range(n)])
        self.counts = Counter()
        self.n = 0
        self.n_final = 0
        for t, b in zip(self.texts, self.bounds):
            ws = words_from_bounds(t, b)
            for w in ws:
                self.counts[w] += 1
            self.n += len(ws)
            self.n_final += 1
        self._p0 = {}

    def p0(self, w):
        v = self._p0.get(w)
        if v is None:
            v = self.p_hash * (1.0 - self.p_hash) ** (len(w) - 1) * self.p_phone ** len(w)
            self._p0[w] = v
        return v

    def _remove(self, w, final):
        self.counts[w] -= 1
        if self.counts[w] == 0:
            del self.counts[w]
        self.n -= 1
        if final:
            self.n_final -= 1

    def _add(self, w, final):
        self.counts[w] += 1
        self.n += 1
        if final:
            self.n_final += 1

    def sweep(self, power=1.0):
        a, r = self.alpha0, self.rho
        for t, b in zip(self.texts, self.bounds):
            L = len(t)
            for j in range(1, L):
                left = j - 1
                while left > 0 and not b[left - 1]:
                    left -= 1
                right = j + 1
                while right < L and not b[right - 1]:
                    right += 1
                final = right == L
                w1, w2, w3 = t[left:right], t[left:j], t[j:right]
                if b[j - 1]:
                    self._remove(w2, False)
                    self._remove(w3, final)
                else:
                    self._remove(w1, final)
                n, nf = self.n, self.n_final
                nu1 = nf if final else n - nf
                p1 = (self.counts.get(w1, 0) + a * self.p0(w1)) / (n + a) * (nu1 + r / 2) / (n + r)
                same = 1 if w2 == w3 else 0
                nu3 = nf if final else (n - nf) + 1
                p2 = ((self.counts.get(w2, 0) + a * self.p0(w2)) / (n + a) * (n - nf + r / 2) / (n + r)
                      * (self.counts.get(w3, 0) + same + a * self.p0(w3)) / (n + 1 + a) * (nu3 + r / 2) / (n + 1 + r))
                if power != 1.0:
                    p1, p2 = p1 ** power, p2 ** power
                if self.rng.random() * (p1 + p2) < p2:
                    b[j - 1] = 1
                    self._add(w2, False)
                    self._add(w3, final)
                else:
                    b[j - 1] = 0
                    self._add(w1, final)

    def run(self, iterations, blocks=10, progress=None):
        per = max(1, iterations // blocks)
        for k in range(blocks):
            power = (k + 1) / blocks
            for i in range(per):
                self.sweep(power)
            if progress:
                progress(k, power)

    def log_prob(self):
        """Negative log of the joint probability of the current segmentation under the model."""
        a, r = self.alpha0, self.rho
        lp = 0.0
        seen = Counter()
        n = nf = 0
        for t, b in zip(self.texts, self.bounds):
            ws = words_from_bounds(t, b)
            for i, w in enumerate(ws):
                fin = i == len(ws) - 1
                lp += math.log((seen[w] + a * self.p0(w)) / (n + a))
                nu = nf if fin else n - nf
                lp += math.log((nu + r / 2) / (n + r))
                seen[w] += 1
                n += 1
                nf += 1 if fin else 0
        return -lp

    def segmentation(self):
        return [words_from_bounds(t, b) for t, b in zip(self.texts, self.bounds)]


def _spans(words):
    out, pos = set(), 0
    for w in words:
        out.add((pos, pos + len(w)))
        pos += len(w)
    return out


def _f(p, r):
    return 0.0 if p + r == 0 else 2 * p * r / (p + r)


def score(gold, hyp):
    """Token, boundary and lexicon precision, recall and F in percent. Utterance boundaries are excluded from BP and BR."""
    tc = th = tg = 0
    bc = bh = bg = 0
    colloc = 0
    for g, h in zip(gold, hyp):
        gs, hs = _spans(g), _spans(h)
        tc += len(gs & hs)
        th += len(hs)
        tg += len(gs)
        gb = {e for _, e in gs} - {max(e for _, e in gs)}
        hb = {e for _, e in hs} - {max(e for _, e in hs)}
        bc += len(gb & hb)
        bh += len(hb)
        bg += len(gb)
        for s, e in hs:
            if sum(1 for x in gb if s < x < e) >= 1:
                colloc += 1
    glex = {w for u in gold for w in u}
    hlex = {w for u in hyp for w in u}
    lc = len(glex & hlex)
    P, R = 100 * tc / th, 100 * tc / tg
    BP = 100 * bc / bh if bh else 0.0
    BR = 100 * bc / bg if bg else 0.0
    LP, LR = 100 * lc / len(hlex), 100 * lc / len(glex)
    return {"P": P, "R": R, "F": _f(P, R), "BP": BP, "BR": BR, "BF": _f(BP, BR),
            "LP": LP, "LR": LR, "LF": _f(LP, LR), "BP_minus_BR": BP - BR,
            "multiword_token_rate": 100 * colloc / th, "hyp_tokens": th, "gold_tokens": tg}
