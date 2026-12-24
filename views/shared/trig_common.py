"""三角関数の問題で共通に使う道具(方程式・不等式の解、角の表し方、グラフの式)"""
import math
from fractions import Fraction as F

from .radicals import R, Rad, TRIG_EX, coef_tex, pi_tex, tx

TH = r"\theta"
LEQ, GEQ = r"\leqq", r"\geqq"
OP_TEX = {"=": "=", "<": "<", ">": ">", "<=": LEQ, ">=": GEQ}
OP_REV = {"<": ">=", ">": "<=", "<=": ">", ">=": "<"}          # 否定(補集合)
OP_CLOSE = {"<": "<=", ">": ">=", "<=": "<", ">=": ">"}        # 等号の有無を入れかえ
OP_WORD = {"<": "より小さい", ">": "より大きい", "<=": "以下", ">=": "以上"}
TRIG_F = {"sin": math.sin, "cos": math.cos, "tan": math.tan}
FN_TEX = {"sin": r"\sin\theta", "cos": r"\cos\theta", "tan": r"\tan\theta"}
FN2_TEX = {"sin": r"\sin^2\theta", "cos": r"\cos^2\theta", "tan": r"\tan^2\theta"}
UNIT_WORD = {"sin": r"単位円周上の点の $y$ 座標",
             "cos": r"単位円周上の点の $x$ 座標",
             "tan": r"直線 $x=1$ 上の点の $y$ 座標(動径の傾き)"}

# 0 ≦ θ < 2π の π/12 の倍数の角
ANGLE_GRID = [F(k, 12) for k in range(24)]


def deg_tex(a):
    """π の a 倍の角を度数法で"""
    d = F(a) * 180
    return (str(d.numerator) if d.denominator == 1 else rf"\frac{{{d.numerator}}}{{{d.denominator}}}") + r"^\circ"


# ------------------------------------------------------------
# 方程式・不等式の解の集合(区間)
# ------------------------------------------------------------
def _cmp(v, op, eps=1e-9):
    if v is None:
        return False
    if op == "=":
        return abs(v) < eps
    if op == "<":
        return v < -eps
    if op == ">":
        return v > eps
    if op == "<=":
        return v < eps
    return v > -eps  # ">="


def _runs(bps, end, test_pt, test_iv):
    """境界点 bps(昇順, 先頭が定義域の左端)と右端 end から、条件を満たす部分を
    [('point', x) | ('interval', lo, lo閉, hi, hi閉)] で返す。"""
    elems = []
    for i, b in enumerate(bps):
        nb = bps[i + 1] if i + 1 < len(bps) else end
        elems.append(("pt", b, b, test_pt(b)))
        if nb != b:
            elems.append(("iv", b, nb, test_iv(b, nb)))
    runs, cur = [], []
    for e in elems:
        if e[3]:
            cur.append(e)
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    out = []
    for run in runs:
        first, last = run[0], run[-1]
        if len(run) == 1 and first[0] == "pt":
            out.append(("point", first[1]))
        else:
            out.append(("interval", first[1], first[0] == "pt", last[2], last[0] == "pt"))
    return out


def solve_theta(fn, f, op, lo=F(0), hi=F(2)):
    """lo ≦ θ < hi(π の何倍か)で f(fn(θ)) op 0 を解く。境界は π/12 の倍数の角"""
    poles = set()
    if fn == "tan":
        k = math.floor((lo - F(1, 2)))
        while F(1, 2) + k <= hi:
            if lo <= F(1, 2) + k < hi:
                poles.add(F(1, 2) + k)
            k += 1

    def at(a):
        if a in poles:
            return None
        return f(float(TRIG_EX[fn](a)))

    grid = [lo + F(k, 12) for k in range(int((hi - lo) * 12))]
    zeros = [a for a in grid if a not in poles and abs(at(a)) < 1e-9]
    bps = sorted(set([lo] + zeros) | poles)
    return _runs(bps, hi,
                 lambda a: _cmp(at(a), op),
                 lambda a, b: _cmp(f(TRIG_F[fn](float(a + b) / 2 * math.pi)), op))


def solve_t(f, roots, op, lo=-1, hi=1):
    """lo ≦ t ≦ hi で f(t) op 0 を解く(roots は f の有理数の根)"""
    bps = sorted(set([F(lo), F(hi)] + [F(r) for r in roots if lo <= r <= hi]))
    return _runs(bps, F(hi), lambda x: _cmp(f(float(x)), op), lambda a, b: _cmp(f(float(a + b) / 2), op))


def pieces_tex(pieces, var, fmt):
    if not pieces:
        return r"\text{解なし}"
    if all(p[0] == "point" for p in pieces):
        return f"{var} = " + r",\ ".join(fmt(p[1]) for p in pieces)
    parts = []
    for p in pieces:
        if p[0] == "point":
            parts.append(f"{var} = {fmt(p[1])}")
        else:
            _, lo, lc, hi, hc = p
            parts.append(f"{fmt(lo)} {LEQ if lc else '<'} {var} {LEQ if hc else '<'} {fmt(hi)}")
    return r",\quad ".join(parts)


def theta_tex(pieces, var=TH):
    return pieces_tex(pieces, var, pi_tex)


def is_full_domain(pieces, lo=0, hi=2):
    return len(pieces) == 1 and pieces[0][0] == "interval" and pieces[0][1] == lo and pieces[0][2] \
        and pieces[0][3] == hi


def shift_pieces(pieces, s):
    """解の角を s(π の何倍か)だけずらす(θ + α = t の t から θ に戻すときなど)"""
    out = []
    for p in pieces:
        if p[0] == "point":
            out.append(("point", p[1] + s))
        else:
            out.append(("interval", p[1] + s, p[2], p[3] + s, p[4]))
    return out


# ------------------------------------------------------------
# 角の値の説明(一般角 → 0〜2π、象限、基準の角)
# ------------------------------------------------------------
QUAD_FORM = {  # 象限: (角の形, sin の符号, cos の符号, tan の符号)
    2: (lambda b: rf"\pi - {b}", 1, -1, -1),
    3: (lambda b: rf"\pi + {b}", -1, -1, 1),
    4: (lambda b: rf"2\pi - {b}", -1, 1, -1),
}
QUAD_FORM_DEG = {
    2: (lambda b: rf"180^\circ - {b}", 1, -1, -1),
    3: (lambda b: rf"180^\circ + {b}", -1, -1, 1),
    4: (lambda b: rf"360^\circ - {b}", -1, 1, -1),
}
SIGN_IDX = {"sin": 1, "cos": 2, "tan": 3}


def angle_tex(a, mode):
    return deg_tex(a) if mode == "deg" else pi_tex(a)


def explain_value(fn, a, mode, arg_tex=None):
    """\\fn(a) の値の求め方(段落のリスト)。a は π の何倍か。
    arg_tex: 角の表示を上書きしたいとき(例: 負の角に括弧を付ける場合)に渡す。"""
    a = F(a)
    r = a % 2
    k = (a - r) / 2
    arg = arg_tex if arg_tex is not None else angle_tex(a, mode)
    out = []
    if k:
        turns = rf"{int(k * 360)}^\circ" if mode == "deg" else pi_tex(2 * k)
        out.append(rf"${arg} = {turns} + {angle_tex(r, mode)}$ であるから，${arg}$ の動径は "
                   rf"${angle_tex(r, mode)}$ の動径と同じである．よって $\{fn} {arg} = \{fn} {angle_tex(r, mode)}$．")
    val = TRIG_EX[fn](a)
    ra = angle_tex(r, mode)
    if (2 * r).denominator == 1:    # 軸上
        x, y = {F(0): (1, 0), F(1, 2): (0, 1), F(1): (-1, 0), F(3, 2): (0, -1)}[r]
        out.append(rf"${ra}$ の動径と単位円の交点は $({x},\ {y})$ である．"
                   rf"$\cos\theta = x,\ \sin\theta = y,\ \tan\theta = \dfrac{{y}}{{x}}$ より "
                   rf"$\{fn} {ra} = {val.tex()}$．")
        return out
    q = 1 if r < F(1, 2) else 2 if r < 1 else 3 if r < F(3, 2) else 4
    beta = {1: r, 2: 1 - r, 3: r - 1, 4: 2 - r}[q]
    bt = angle_tex(beta, mode)
    if q == 1:
        out.append(rf"$\{fn} {ra} = {val.tex()}$．")
        return out
    form, *sg = (QUAD_FORM_DEG if mode == "deg" else QUAD_FORM)[q]
    s = sg[SIGN_IDX[fn] - 1]
    out.append(rf"${ra} = {form(bt)}$ であるから動径は第{q}象限にあり，"
               rf"$\{fn} {ra} = {'' if s > 0 else '-'}\{fn} {bt} = {val.tex()}$．")
    return out


# ------------------------------------------------------------
# 三角関数のグラフの式
# ------------------------------------------------------------
def fspec(fn, a=1, b=1, c=0, d=0, expand=False):
    return {"kind": "graph", "fn": fn, "a": F(a), "b": F(b), "c": F(c), "d": d, "expand": expand}


def g_eval(s, x):
    return float(s["a"]) * TRIG_F[s["fn"]](float(s["b"]) * (x - float(s["c"]) * math.pi)) + s["d"]


def same_graph(s1, s2):
    return all(abs(g_eval(s1, x) - g_eval(s2, x)) < 1e-6 for x in [0.173 * i for i in range(80)])


def spec_tex(s):
    a, b, c, d, fn = s["a"], s["b"], s["c"], s["d"], s["fn"]
    b = F(b)
    if b.denominator != 1:
        btex = rf"\frac{{{b.numerator}}}{{{b.denominator}}}"
    else:
        btex = "" if b == 1 else str(b)
    if c == 0:
        if b.denominator != 1:
            arg = (rf"\frac{{\theta}}{{{b.denominator}}}" if b.numerator == 1
                   else rf"\frac{{{b.numerator}\theta}}{{{b.denominator}}}")
        else:
            arg = f" {btex}{TH}"
    elif s.get("expand"):
        bc = b * c
        arg = rf"\left({btex}{TH} {'-' if bc > 0 else '+'} {pi_tex(abs(bc))}\right)"
    else:
        inner = rf"\left({TH} {'-' if c > 0 else '+'} {pi_tex(abs(c))}\right)"
        arg = inner if b == 1 else f" {btex}{inner}"
    out = rf"y = {coef_tex(a)}\{fn}{arg}"
    if d:
        out += f" {'+' if d > 0 else '-'} {abs(d)}"
    return out


def graph_diff_reason(s, correct):
    """誤ったグラフの式を選んだときの指摘"""
    amp = lambda t: abs(t["a"])
    if amp(s) != amp(correct) or s["d"] != correct["d"]:
        return "最大値・最小値(振幅と上下の平行移動)をグラフから読み取ろう．"
    if s["b"] != correct["b"]:
        return r"周期を確かめよう．$y = \sin b\theta$ の周期は $\dfrac{2\pi}{b}$ である．"
    return r"$\theta = 0$ のときの値や，山・谷の位置($\theta$ 軸方向の平行移動・上下の向き)を確かめよう．"


def rad_list_tex(vals):
    return r",\ ".join(R(v).tex() for v in vals)



def solve_general(g, op, lo=F(0), hi=F(2)):
    """lo ≦ θ < hi(π の何倍か)で g(θ) op 0 を解く(g は θ[rad] の関数)。解の境界は π/12 の倍数の角"""
    grid = [lo + F(k, 12) for k in range(int((hi - lo) * 12))]
    zeros = [a for a in grid if abs(g(float(a) * math.pi)) < 1e-9]
    bps = sorted(set([lo] + zeros))
    return _runs(bps, hi,
                 lambda a: _cmp(g(float(a) * math.pi), op),
                 lambda a, b: _cmp(g(float(a + b) / 2 * math.pi), op))
