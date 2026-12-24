"""三角方程式・不等式(位相のずれ・周期のちがう関数)の問題の型

    f(θ - α) op v        位相のずれ           例:sin(θ - π/4) = √3/2
    f(kθ) op v           周期のちがう関数     例:sin 2θ = √3/2
    f(kθ - α) op v       両方                 例:sin(2θ - π/3) ≧ 1/2
    (f は sin・cos・tan,op は =,<,>,≦,≧。定義域は 0 ≦ θ < 2π)

解き方はどれも同じ:t = kθ - α とおき,t の範囲 -α ≦ t < 2kπ - α で f(t) op v を解いて,θ = (t + α)/k に戻す。
解答の図は y = f(kθ - α) のグラフと直線 y = v(0 ≦ θ < 2π)。k ≧ 2 のとき解が k 周分あることが見える。
"""
from fractions import Fraction as F

from .ex_core import Problem, ProblemType, Retry, fill_choices
from .radicals import R, Rad, pi_tex, tx
from .trig_common import LEQ, OP_CLOSE, OP_REV, OP_TEX, OP_WORD, solve_theta, theta_tex

DOMAIN = rf"$0 {LEQ} \theta < 2\pi$"
EQ_INTRO = rf"$0 {LEQ} \theta < 2\pi$ のとき，次の方程式・不等式を解け．"   # ex_trig1 の方程式の型と同じ(1つの大問にまとめられる)
UNIT = "三角関数の方程式と不等式"

SQ2H, SQ3H, SQ3T = Rad({2: F(1, 2)}), Rad({3: F(1, 2)}), Rad({3: F(1, 3)})
V_SC = [R(0), R(F(1, 2)), -R(F(1, 2)), SQ2H, -SQ2H, SQ3H, -SQ3H, R(1), R(-1)]
V_TAN = [R(0), R(1), R(-1), Rad({3: 1}), -Rad({3: 1}), SQ3T, -SQ3T]
# 係数をかけた形で出す(2 sin(…) = √3 など)。v → (係数, 右辺)
SCALED = {F(1, 2): ("2", "1"), F(-1, 2): ("2", "-1")}
SCALED_RAD = [(SQ3H, "2", r"\sqrt{3}"), (-SQ3H, "2", r"-\sqrt{3}"), (SQ2H, r"\sqrt{2}", "1"), (-SQ2H, r"\sqrt{2}", "-1"),
              (SQ3T, r"\sqrt{3}", "1"), (-SQ3T, r"\sqrt{3}", "-1")]
ALPHAS = [F(1, 6), F(1, 4), F(1, 3), F(-1, 6), F(-1, 4), F(-1, 3)]
KS = [F(2), F(2), F(3), F(1, 2)]                  # 2 を多めに


# ------------------------------------------------------------
# 式・解
# ------------------------------------------------------------
def k_theta_tex(k):
    if k == 1:
        return r"\theta"
    if k.denominator == 1:
        return rf"{k}\theta"
    return rf"\frac{{\theta}}{{{k.denominator}}}" if k.numerator == 1 else rf"\frac{{{k.numerator}\theta}}{{{k.denominator}}}"


def arg_tex(k, al):
    """f の引数の LaTeX(かっこ付き)。k θ - α"""
    if al == 0:
        return " " + k_theta_tex(k) if k.denominator == 1 else rf"\left({k_theta_tex(k)}\right)"
    return rf"\left({k_theta_tex(k)} {'-' if al > 0 else '+'} {pi_tex(abs(al))}\right)"


def t_def_tex(k, al):
    """t = kθ - α の右辺"""
    if al == 0:
        return k_theta_tex(k)
    return rf"{k_theta_tex(k)} {'-' if al > 0 else '+'} {pi_tex(abs(al))}"


def lhs_tex(fn, k, al, coef=""):
    return rf"{coef}\{fn}{arg_tex(k, al)}"


def t_range(k, al):
    return -al, 2 * k - al


def to_theta(pieces, k, al):
    """t の解から θ = (t + α)/k に戻す"""
    out = []
    for p in pieces:
        if p[0] == "point":
            out.append(("point", (p[1] + al) / k))
        else:
            out.append(("interval", (p[1] + al) / k, p[2], (p[3] + al) / k, p[4]))
    return out


def solve(fn, k, al, v, op, laps=None):
    """0 ≦ θ < 2π で f(kθ - α) op v の解(θ と t の両方)。laps=1 は t の範囲を1周分だけにした誤り用"""
    lo, hi = t_range(k, al)
    if laps is not None:
        hi = lo + 2 * laps
    vf = float(v)
    tp = solve_theta(fn, lambda x: x - vf, op, lo=lo, hi=hi)
    return to_theta(tp, k, al), tp


def full(pieces):
    return len(pieces) == 1 and pieces[0][0] == "interval" and pieces[0][1] == 0 and pieces[0][2] and pieces[0][3] == 2


# ------------------------------------------------------------
# 問題
# ------------------------------------------------------------
def make_problem(rng, fn, k, al, v, op, title, level):
    th, tp = solve(fn, k, al, v, op)
    if not th or full(th):
        raise Retry
    ineq = op != "="
    vt = v.tex()
    # 表示:2 sin(…) = √3 のように係数をかけた形も混ぜる
    coef, rhs = "", vt
    if rng.random() < 0.4:
        if v.is_rational() and v.rational() in SCALED:
            coef, rhs = SCALED[v.rational()]
        else:
            for vv, c, r in SCALED_RAD:
                if v == vv and (fn != "tan" or c == r"\sqrt{3}") and (fn == "tan" or c != r"\sqrt{3}"):
                    coef, rhs = c, r
    disp = rf"{lhs_tex(fn, k, al, coef)} {OP_TEX[op]} {rhs}"
    ans = theta_tex(th)
    lo, hi = t_range(k, al)
    T = "t"
    tdef = t_def_tex(k, al)
    sol = []
    if coef:
        sol.append(rf"両辺を ${coef}$ でわると $ {lhs_tex(fn, k, al)} {OP_TEX[op]} {vt} $．")
    laps = (hi - lo) / 2
    lap_word = "" if laps == 1 else (rf"(${tx(laps)}$ 周分)" if laps.denominator == 1 else rf"(半周分)" if laps == F(1, 2) else "")
    sol.append(rf"$t = {tdef}$ とおく．$0 {LEQ} \theta < 2\pi$ より ${pi_tex(lo)} {LEQ} t < {pi_tex(hi)}${lap_word}．")
    word = "解く" if not ineq else "解く"
    sol.append(rf"この範囲で $\{fn} t {OP_TEX[op]} {vt}$ を{word}と $ {theta_tex(tp, T)} $．")
    if al == 0:
        back = rf"$\theta = \dfrac{{t}}{{{tx(k)}}}$" if k.denominator == 1 else rf"$\theta = {tx(1 / k)}t$"
    elif k == 1:
        back = rf"$\theta = t {'+' if al > 0 else '-'} {pi_tex(abs(al))}$"
    else:
        back = rf"$\theta = \dfrac{{t {'+' if al > 0 else '-'} {pi_tex(abs(al))}}}{{{tx(k)}}}$"
    sol.append(back + rf" より $ {ans} $．")

    # 誤答:同じ解き方で,よくある誤りをしたときの答え
    alts = []

    def add(pieces, why):
        if pieces and not full(pieces):
            alts.append((theta_tex(pieces), why))
    if al != 0:
        add(solve(fn, k, -al, v, op)[0], rf"$t = {tdef}$ から $\theta$ に戻すときの符号を確かめよう．")
    add(tp if tp != th else None, rf"求めたのは $t = {tdef}$ の値である．$\theta$ に戻そう．")
    if k > 1:
        add(solve(fn, k, al, v, op, laps=1)[0],
            rf"$t$ の範囲は ${pi_tex(lo)} {LEQ} t < {pi_tex(hi)}$ で，{tx(k)} 周分ある．解はほかにもある．")
    if not v.is_zero():
        add(solve(fn, k, al, -v, op)[0], "右辺の符号を確かめよう．")
    if fn != "tan":
        add(solve("cos" if fn == "sin" else "sin", k, al, v, op)[0],
            r"$\sin t$ は単位円周上の点の $y$ 座標，$\cos t$ は $x$ 座標である．")
    if ineq:
        add(solve(fn, k, al, v, OP_REV[op])[0], "不等号の向きが逆の範囲になっている．")
        add(solve(fn, k, al, v, OP_CLOSE[op])[0], "境界の角を含むかどうか(等号の有無)を確かめよう．")
    elif len(th) >= 2:
        add(th[:-1], rf"{DOMAIN} の範囲に解はほかにもある．")
    alts = [(t_, w) for t_, w in alts if t_ != ans]
    kind = "不等式" if ineq else "方程式"
    hints = [rf"$t = {tdef}$ とおく．まず $t$ の範囲を求める．",
             rf"$t$ の範囲で $\{fn} t {OP_TEX[op]} {vt}$ を解き，最後に $\theta$ に戻す．"]
    if k > 1:
        hints.append(rf"$t$ の範囲は $2\pi$ より長い({tx(k)} 周分)．解の個数に注意．")
    return Problem(title, level, rf"{DOMAIN} のとき，次の{kind}を解け．$$ {disp} $$",
                   fill_choices(ans, alts, [], rng),
                   hints=hints, solution=sol,
                   meta={"fn": fn, "k": k, "al": al, "v": v, "op": op, "pieces": th, "t_pieces": tp},
                   exam_short=f"${disp}$", exam_answer=ans,
                   answer_figure={"kind": "eqgraph", "fn": fn, "k": k, "al": al, "v": v, "op": op, "pieces": th,
                                  "width": 6.4})


def _pick(rng, fn, ineq):
    vs = V_TAN if fn == "tan" else V_SC
    if ineq:
        vs = [v for v in vs if fn == "tan" or abs(float(v)) != 1]
    v = rng.choice(vs)
    op = rng.choice(["<", ">", "<=", ">="]) if ineq else "="
    return v, op


def make_gen(kind, ineq=None):
    def gen(rng):
        fn = rng.choice(["sin", "sin", "cos", "cos", "tan"])
        iq = (rng.random() < 0.35) if ineq is None else ineq
        v, op = _pick(rng, fn, iq)
        if kind == "shift":
            k, al = F(1), rng.choice(ALPHAS)
            title = "三角" + ("不等式" if iq else "方程式") + "(位相のずれ)"
        elif kind == "mult":
            k, al = rng.choice(KS), F(0)
            title = "三角" + ("不等式" if iq else "方程式") + "(周期のちがう関数)"
        else:
            k, al = rng.choice([F(2), F(2), F(3)]), rng.choice(ALPHAS)
            title = "三角方程式・不等式(位相のずれと周期)"
        return make_problem(rng, fn, k, al, v, op, title, "標準" if kind == "both" or iq else "基本")
    return gen


REGISTRY = [
    ProblemType("t1_eq_shift", "三角方程式(位相のずれ) sin(θ − α) = v", "基本", make_gen("shift", False),
                intro=EQ_INTRO, points=4, height=1 / 3, unit=UNIT),
    ProblemType("t1_ineq_shift", "三角不等式(位相のずれ) sin(θ − α) > v", "標準", make_gen("shift", True),
                intro=EQ_INTRO, points=4, height=1 / 3, unit=UNIT),
    ProblemType("t1_eq_mult", "三角方程式(周期のちがう関数) sin 2θ = v", "基本", make_gen("mult", False),
                intro=EQ_INTRO, points=4, height=1 / 3, unit=UNIT),
    ProblemType("t1_ineq_mult", "三角不等式(周期のちがう関数) sin 2θ > v", "標準", make_gen("mult", True),
                intro=EQ_INTRO, points=4, height=1 / 3, unit=UNIT),
    ProblemType("t1_eq_both", "三角方程式・不等式(位相のずれと周期) sin(2θ − α) = v", "標準", make_gen("both"),
                intro=EQ_INTRO, points=5, height=1 / 3, unit=UNIT),
]
