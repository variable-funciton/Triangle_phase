"""三角関数 第1章(後期中間の範囲)の問題の型

一般角と三角関数・弧度法・三角関数の性質・グラフ(拡大と縮小・平行移動)・方程式と不等式。
後期中間試験の自動作問(Auto_Exam_Trig.py)の問題を、4択の演習と記述式の試験の両方で使える形に移したもの。
"""
import math
from fractions import Fraction as F

from .ex_core import Problem, ProblemType, Retry, fill_choices
from .radicals import R, Rad, TRIG_EX, coef_tex, pi_tex, poly_tex, sq_tex, sqrt_rad, tx
from .trig_common import (FN2_TEX, FN_TEX, LEQ, OP_CLOSE, OP_REV, OP_TEX, OP_WORD, TH, UNIT_WORD,
                                deg_tex, explain_value, fspec, graph_diff_reason, is_full_domain, pieces_tex,
                                same_graph, solve_t, solve_theta, spec_tex, theta_tex)

DOMAIN = rf"$0 {LEQ} \theta < 2\pi$"
EQ_INTRO = rf"$0 {LEQ} \theta < 2\pi$ のとき，次の方程式・不等式を解け．"

# 値の選択肢の候補(特別な角の三角関数の値)
SPECIAL = [R(0), R(F(1, 2)), Rad({2: F(1, 2)}), Rad({3: F(1, 2)}), R(1), Rad({3: 1}), Rad({3: F(1, 3)})]
SPECIAL = SPECIAL + [-v for v in SPECIAL if not v.is_zero()]


# ======================================================================
#  三角関数の値(0〜720°, 0〜4π)
# ======================================================================
def g_value(rng):
    fn = rng.choice(["sin", "cos", "tan"])
    mode = rng.choice(["deg", "rad"])
    if mode == "deg":
        a = F(rng.choice([d for d in range(0, 721, 15) if d % 30 == 0 or d % 45 == 0]), 180)
        arg = deg_tex(a)
    else:
        a = rng.choice([F(k, 12) for k in range(0, 49) if k % 2 == 0 or k % 3 == 0])
        arg = pi_tex(a)
    return value_problem(rng, fn, a, mode, arg)


def value_problem(rng, fn, a, mode, arg, title="三角関数の値", hints=None):
    """\\fn(a) の値を求める問題(a は π の何倍か)。三角関数の値・三角比の値の型で共通に使う"""
    if (2 * a).denominator == 1 and rng.random() < 0.75:     # 軸上の角は少なめに
        raise Retry
    val = TRIG_EX[fn](a)
    if val is None:
        raise Retry
    r = a % 2
    q = 0 if (2 * r).denominator == 1 else (1 if r < F(1, 2) else 2 if r < 1 else 3 if r < F(3, 2) else 4)
    beta = {0: r, 1: r, 2: 1 - r, 3: r - 1, 4: 2 - r}[q]
    wrongs = []
    if not val.is_zero():
        wrongs.append(((-val).tex(), f"符号を確かめよう．動径が第{q}象限にあるとき，{fn} の符号は…？" if q
                       else "単位円周上の点の座標の符号を確かめよう．"))
    other = {"sin": "cos", "cos": "sin", "tan": None}[fn]
    if other:
        ov = TRIG_EX[other](a)
        wrongs.append((ov.tex(), r"$\sin\theta$ は $y$ 座標，$\cos\theta$ は $x$ 座標である．入れかわっていないか確かめよう．"))
    else:
        if not val.is_zero():
            wrongs.append(((1 / val).tex(), r"$\tan\theta = \dfrac{\sin\theta}{\cos\theta}$($\dfrac{y}{x}$)である．逆数になっていないか確かめよう．"))
    if q:
        bv = TRIG_EX[fn](beta)
        if bv is not None:
            wrongs.append(((-bv if bv == val else bv).tex(), "基準の角の値は合っている．象限による符号の変化を確かめよう．"))
    pool = [(v.tex(), "単位円をかいて，動径と単位円の交点の座標を確かめよう．") for v in SPECIAL]
    choices = fill_choices(val.tex(), wrongs, pool, rng, correct_value=float(val))
    st = rf"$\{fn} {arg}$ の値を求めよ．"
    return Problem(
        title, "基本", st, choices,
        hints=hints or ["一般角は $360^\\circ$($2\\pi$)の整数倍を引いて，$0^\\circ$ 以上 $360^\\circ$ 未満の角に直す．",
                        "動径がどの象限にあるかで符号が決まる．基準となる鋭角の値を使う．"],
        solution=explain_value(fn, a, mode),
        meta={"fn": fn, "a": a, "value": val},
        exam_short=rf"$\displaystyle \{fn} {arg}$", exam_answer=val.tex(),
    )


def g_value_easy(rng):
    """三角関数の値(0°〜360°, 0〜2π):再試験など易しい試験用"""
    fn = rng.choice(["sin", "cos", "tan"])
    mode = rng.choice(["deg", "rad"])
    if mode == "deg":
        a = F(rng.choice([d for d in range(0, 360, 15) if d % 30 == 0 or d % 45 == 0]), 180)
        arg = deg_tex(a)
    else:
        a = rng.choice([F(k, 12) for k in range(0, 24) if k % 2 == 0 or k % 3 == 0])
        arg = pi_tex(a)
    return value_problem(rng, fn, a, mode, arg, title="三角関数の値(0〜2π)",
                         hints=["単位円をかき，動径と単位円の交点の座標を読む($x$ 座標が cos，$y$ 座標が sin)．",
                                "動径がどの象限にあるかで符号が決まる．基準となる鋭角の値を使う．"])


def g_ratio_value(rng):
    """三角比の値(0°〜180°,度数法)"""
    fn = rng.choice(["sin", "cos", "tan"])
    a = F(rng.choice([0, 30, 45, 60, 90, 120, 135, 150, 180]), 180)
    return value_problem(rng, fn, a, "deg", deg_tex(a), title="三角比の値(0°〜180°)",
                         hints=["半径 1 の半円をかき，角 $\\theta$ の線と半円の交点の座標を読む．",
                                r"$\cos\theta = x$，$\sin\theta = y$，$\tan\theta = \dfrac{y}{x}$．"])


# ======================================================================
#  三角関数の値(-720〜0°, -4π〜0) — 負の角
# ======================================================================
def g_value_neg(rng):
    """負の角(-720°〜0, -4π〜0)の三角関数の値"""
    fn = rng.choice(["sin", "cos", "tan"])
    mode = rng.choice(["deg", "rad"])
    if mode == "deg":
        # -720°〜0° の特別な角(30°・45°の倍数)から 0° を除く
        a = F(rng.choice([d for d in range(-720, 0, 15) if d % 30 == 0 or d % 45 == 0]), 180)
        arg = rf"\left({deg_tex(a)}\right)"
    else:
        # -4π〜0 の特別な角から 0 を除く
        a = rng.choice([F(k, 12) for k in range(-48, 0) if k % 2 == 0 or k % 3 == 0])
        arg = rf"\left({pi_tex(a)}\right)"
    if (2 * (a % 2)).denominator == 1 and rng.random() < 0.75:   # 軸上の角は少なめに
        raise Retry
    val = TRIG_EX[fn](a)
    if val is None:
        raise Retry
    r = a % 2
    q = 0 if (2 * r).denominator == 1 else (1 if r < F(1, 2) else 2 if r < 1 else 3 if r < F(3, 2) else 4)
    beta = {0: r, 1: r, 2: 1 - r, 3: r - 1, 4: 2 - r}[q]
    wrongs = []
    if not val.is_zero():
        wrongs.append(((-val).tex(), f"符号を確かめよう．動径が第{q}象限にあるとき，{fn} の符号は…？" if q
                       else "単位円周上の点の座標の符号を確かめよう．"))
    other = {"sin": "cos", "cos": "sin", "tan": None}[fn]
    if other:
        ov = TRIG_EX[other](a)
        wrongs.append((ov.tex(), r"$\sin\theta$ は $y$ 座標，$\cos\theta$ は $x$ 座標である．入れかわっていないか確かめよう．"))
    else:
        if not val.is_zero():
            wrongs.append(((1 / val).tex(), r"$\tan\theta = \dfrac{\sin\theta}{\cos\theta}$($\dfrac{y}{x}$)である．逆数になっていないか確かめよう．"))
    if q:
        bv = TRIG_EX[fn](beta)
        if bv is not None:
            wrongs.append(((-bv if bv == val else bv).tex(), "基準の角の値は合っている．象限による符号の変化を確かめよう．"))
    pool = [(v.tex(), "単位円をかいて，動径と単位円の交点の座標を確かめよう．") for v in SPECIAL]
    choices = fill_choices(val.tex(), wrongs, pool, rng, correct_value=float(val))
    st = rf"$\{fn} {arg}$ の値を求めよ．"
    return Problem(
        "三角関数の値(負の角)", "基本", st, choices,
        hints=[r"負の角は $360^\circ$($2\pi$)の整数倍を\textbf{足して}，$0^\circ$ 以上 $360^\circ$ 未満の角に直す．",
               "動径がどの象限にあるかで符号が決まる．基準となる鋭角の値を使う．"],
        solution=explain_value(fn, a, mode, arg_tex=arg),
        meta={"fn": fn, "a": a, "value": val},
        exam_short=rf"$\displaystyle \{fn} {arg}$", exam_answer=val.tex(),
    )


# ======================================================================
#  三角方程式・不等式
# ======================================================================
SQ2, SQ3 = Rad({2: 1}), Rad({3: 1})
LIN_SC = [("", R(1), R(0)),
          ("2", R(2), R(1)), ("2", R(2), R(-1)),
          ("2", R(2), SQ3), ("2", R(2), -SQ3),
          (r"\sqrt{2}", SQ2, R(1)), (r"\sqrt{2}", SQ2, R(-1)),
          ("", R(1), R(1)), ("", R(1), R(-1))]
LIN_TAN = [("", R(1), R(0)), ("", R(1), R(1)), ("", R(1), R(-1)),
           ("", R(1), SQ3), ("", R(1), -SQ3),
           (r"\sqrt{3}", SQ3, R(1)), (r"\sqrt{3}", SQ3, R(-1))]


def _sol(fn, f, op):
    return theta_tex(solve_theta(fn, f, op))


def _eq_choices(rng, ans, alts):
    """alts: [(pieces の tex, why)]"""
    pool = []
    return fill_choices(ans, alts, pool, rng)


def g_eq_basic(rng, inequality=False):
    fn = rng.choice(["sin", "cos", "tan"])
    c_tex, c, rhs = rng.choice(LIN_TAN if fn == "tan" else LIN_SC)
    v = rhs / c
    if inequality and fn != "tan" and abs(float(v)) == 1:
        raise Retry
    op = rng.choice(["<", ">", "<=", ">="]) if inequality else "="
    vf = float(v)
    pieces = solve_theta(fn, lambda t: t - vf, op)
    if not pieces or is_full_domain(pieces):
        raise Retry
    lhs = c_tex + FN_TEX[fn]
    if not rhs.is_zero() and rng.random() < 0.5:
        disp = f"{lhs} {'-' if float(rhs) > 0 else '+'} {abs(rhs).tex()} {OP_TEX[op]} 0"
    else:
        disp = f"{lhs} {OP_TEX[op]} {rhs.tex()}"
    eq_pieces = solve_theta(fn, lambda t: t - vf, "=")
    ans = theta_tex(pieces)
    if inequality:
        pro = (rf"$ {FN_TEX[fn]} {OP_TEX[op]} {v.tex()} $ である．"
               rf"まず $ {FN_TEX[fn]} = {v.tex()} $ となるのは $ {theta_tex(eq_pieces)} $．"
               rf"{UNIT_WORD[fn]}が ${v.tex()}$ {OP_WORD[op]}となる範囲を考えて，$ {ans} $．")
    else:
        pro = rf"$ {FN_TEX[fn]} = {v.tex()} $ である．{UNIT_WORD[fn]}が ${v.tex()}$ となる点を考えて，$ {ans} $．"
    alts = []
    if not v.is_zero():
        alts.append((_sol(fn, lambda t: t + vf, op), rf"${FN_TEX[fn]} = {v.tex()}$ の符号を確かめよう．"))
    other = {"sin": "cos", "cos": "sin", "tan": "sin"}[fn]
    if not (other == "sin" and fn == "tan") and abs(vf) <= 1:
        alts.append((_sol(other, lambda t: t - vf, op), UNIT_WORD[fn] + "で考えよう．sin と cos を取りちがえていないか．"))
    if inequality:
        alts.append((_sol(fn, lambda t: t - vf, OP_REV[op]), "不等号の向きが逆の範囲になっている．"))
        alts.append((_sol(fn, lambda t: t - vf, OP_CLOSE[op]), "境界の角を含むかどうか(等号の有無)を確かめよう．"))
    else:
        if len(pieces) >= 2:
            alts.append((theta_tex(pieces[:1]), rf"{DOMAIN} の範囲に解はもう1つある．単位円で確かめよう．"))
        if fn == "tan" and len(pieces) >= 1:
            alts.append((theta_tex([("point", pieces[0][1]), ("point", pieces[0][1] + F(1, 2))]),
                         r"$\tan\theta$ の周期は $\pi$ である．"))
    choices = fill_choices(ans, alts, [], rng)
    kind = "不等式" if inequality else "方程式"
    return Problem(
        f"三角{kind}(基本)", "基本",
        rf"{DOMAIN} のとき，次の{kind}を解け．$$ {disp} $$", choices,
        hints=[rf"まず ${FN_TEX[fn]} = (\text{{数}})$ の形に直す．",
               f"{UNIT_WORD[fn]}を考える．単位円をかこう．"],
        solution=[pro],
        meta={"fn": fn, "f": ("lin", vf), "op": op, "pieces": pieces},
        exam_short=f"${disp}$", exam_answer=ans,
        answer_figure={"kind": "unit_circle", "fn": fn, "vals": [v], "pieces": pieces},
    )


def g_ineq_basic(rng):
    return g_eq_basic(rng, inequality=True)


def _factor_tex(fac, var="t"):
    p, q = fac
    return poly_tex([(p, var), (q, "")])


def _prod_tex(f1, f2, var="t"):
    s1, s2 = _factor_tex(f1, var), _factor_tex(f2, var)
    if f2[1] == 0 and f2[0] == 1:
        return f"{var}({s1})"
    if f1[1] == 0 and f1[0] == 1:
        return f"{var}({s2})"
    return f"({s1})({s2})"


def quad_core(fn, f1, f2, op):
    """因数 f1, f2((p,q): pt+q)から2次方程式・不等式の解説と解を作る"""
    a, b, c = f1[0] * f2[0], f1[0] * f2[1] + f1[1] * f2[0], f1[1] * f2[1]
    f = lambda t: a * t * t + b * t + c
    roots = sorted({F(-f1[1], f1[0]), F(-f2[1], f2[0])})
    pieces = solve_theta(fn, f, op)
    tpoly = poly_tex([(a, "t^2"), (b, "t"), (c, "")])
    pro = (rf"$t = {FN_TEX[fn]}$ とおくと $-1 {LEQ} t {LEQ} 1$ であり，"
           rf"$ {tpoly} {OP_TEX[op]} 0 $ より $ {_prod_tex(f1, f2)} {OP_TEX[op]} 0 $．")
    if op == "=":
        good = [r for r in roots if -1 <= r <= 1]
        bad = [r for r in roots if not -1 <= r <= 1]
        pro += r"よって $t = " + r",\ ".join(tx(r) for r in roots) + "$．"
        if bad:
            pro += rf"$-1 {LEQ} t {LEQ} 1$ より $t = " + r",\ ".join(tx(r) for r in bad) + r"$ は不適．"
        for r in good:
            sub = solve_theta(fn, lambda t, r=r: t - float(r), "=")
            pro += rf"$ {FN_TEX[fn]} = {tx(r)} $ より $ {theta_tex(sub)} $．"
        pro += "以上より，"
    else:
        for fac in (f1, f2):
            if not -1 <= F(-fac[1], fac[0]) <= 1:
                sgn = ">" if fac[1] > 0 else "<"
                pro += rf"$-1 {LEQ} t {LEQ} 1$ のとき ${_factor_tex(fac)} {sgn} 0$ であることに注意する．"
        tp = solve_t(f, roots, op)
        pro += (rf"$-1 {LEQ} t {LEQ} 1$ の範囲で解くと $ {pieces_tex(tp, 't', tx)} $．"
                rf"これを満たす $\theta$ は，")
    ans = theta_tex(pieces)
    pro += rf"$ {ans} $．"
    viz = {"kind": "unit_circle", "fn": fn, "vals": [R(r) for r in roots if -1 <= r <= 1], "pieces": pieces}
    return pieces, ans, pro, (a, b, c), viz, roots


def _quad_alts(fn, roots, op, pieces):
    """2次方程式・不等式の誤答"""
    alts = []
    good = [r for r in roots if -1 <= r <= 1]
    if op == "=":
        if len(good) == 2:
            for r in good:
                alts.append((_sol(fn, lambda t, r=r: t - float(r), "="),
                             "もう一方の因数からも解が出る．$t$ の値をすべて調べよう．"))
        alts.append((_sol(fn, lambda t: (t + float(roots[0])) * (t + float(roots[1])), "="),
                     r"因数分解の結果から $t$ の値を求めるときの符号を確かめよう．"))
        other = "cos" if fn == "sin" else "sin"
        alts.append((_sol(other, lambda t: (t - float(roots[0])) * (t - float(roots[1])), "="),
                     UNIT_WORD[fn] + "で考えよう．"))
    else:
        f = lambda t: (t - float(roots[0])) * (t - float(roots[1]))
        alts.append((_sol(fn, f, OP_REV[op]), "不等号の向きが逆の範囲になっている．"))
        alts.append((_sol(fn, f, OP_CLOSE[op]), "境界の角を含むかどうか(等号の有無)を確かめよう．"))
        alts.append((_sol(fn, lambda t: (t + float(roots[0])) * (t + float(roots[1])), op),
                     r"因数分解の結果から $t$ の範囲を求めるときの符号を確かめよう．"))
    return alts


QUAD_HINTS = [r"$t = \sin\theta$(または $\cos\theta$)とおいて，$t$ の2次方程式・不等式にする．",
              r"$t$ の範囲は $-1 \leqq t \leqq 1$ である．この範囲にない解は捨てる．"]


def g_quad_direct(rng):
    fn = rng.choice(["sin", "cos"])
    f1 = (2, rng.choice([1, -1]))
    f2 = rng.choice([(1, 1), (1, -1), (1, 0), (1, 2), (1, -2), (2, 3), (2, -3), (2, 1), (2, -1)])
    if F(-f1[1], f1[0]) == F(-f2[1], f2[0]):
        raise Retry
    pieces, ans, pro, (a, b, c), viz, roots = quad_core(fn, f1, f2, "=")
    if not pieces:
        raise Retry
    disp = poly_tex([(a, FN2_TEX[fn]), (b, FN_TEX[fn]), (c, "")]) + " = 0"
    return Problem("三角方程式(2次)", "標準", rf"{DOMAIN} のとき，次の方程式を解け．$$ {disp} $$",
                   fill_choices(ans, _quad_alts(fn, roots, "=", pieces), [], rng),
                   hints=QUAD_HINTS, solution=[pro],
                   meta={"fn": fn, "f": ("quad", a, b, c), "op": "=", "pieces": pieces},
                   exam_short=f"${disp}$", exam_answer=ans, answer_figure=viz)


def g_quad_subst(rng):
    """2cos^2θ + B sinθ + C = 0 型(相互関係で1種類の関数にそろえる)"""
    fn = rng.choice(["sin", "cos"])
    other = "cos" if fn == "sin" else "sin"
    f1 = (2, rng.choice([1, -1]))
    f2 = rng.choice([(1, 1), (1, -1), (1, 0), (1, 2), (1, -2)])
    if F(-f1[1], f1[0]) == F(-f2[1], f2[0]):
        raise Retry
    pieces, ans, pro, (a, b, c), viz, roots = quad_core(fn, f1, f2, "=")
    if not pieces:
        raise Retry
    B, C = -b, -c - 2          # 2(1 - t^2) + B t + C = -(2t^2 + b t + c)
    disp = poly_tex([(2, FN2_TEX[other]), (B, FN_TEX[fn]), (C, "")]) + " = 0"
    sub = poly_tex([(B, FN_TEX[fn]), (C, "")])
    sub = ("+ " + sub) if not sub.startswith("-") else ("- " + sub[1:])
    pre = (rf"${FN2_TEX[other]} = 1 - {FN2_TEX[fn]}$ を代入すると "
           rf"$2(1 - {FN2_TEX[fn]}) {sub} = 0$．"
           rf"整理して $ {poly_tex([(a, FN2_TEX[fn]), (b, FN_TEX[fn]), (c, '')])} = 0 $．")
    return Problem("三角方程式(相互関係で1種類にそろえる)", "標準",
                   rf"{DOMAIN} のとき，次の方程式を解け．$$ {disp} $$",
                   fill_choices(ans, _quad_alts(fn, roots, "=", pieces), [], rng),
                   hints=[rf"$\sin^2\theta + \cos^2\theta = 1$ を使って，${FN2_TEX[other]}$ を ${FN_TEX[fn]}$ で表す．"]
                   + QUAD_HINTS,
                   solution=[pre + pro],
                   meta={"fn": fn, "f": ("quad", a, b, c), "op": "=", "pieces": pieces},
                   exam_short=f"${disp}$", exam_answer=ans, answer_figure=viz)


def g_quad_ineq(rng):
    fn = rng.choice(["sin", "cos"])
    f1 = (2, rng.choice([1, -1]))
    f2 = rng.choice([(1, 1), (1, -1), (1, 2), (1, -2), (2, 3), (2, -3), (1, 0)])
    if F(-f1[1], f1[0]) == F(-f2[1], f2[0]):
        raise Retry
    op = rng.choice(["<", ">", "<=", ">="])
    pieces, ans, pro, (a, b, c), viz, roots = quad_core(fn, f1, f2, op)
    if not pieces or is_full_domain(pieces):
        raise Retry
    disp = poly_tex([(a, FN2_TEX[fn]), (b, FN_TEX[fn]), (c, "")]) + f" {OP_TEX[op]} 0"
    return Problem("三角不等式(2次)", "標準", rf"{DOMAIN} のとき，次の不等式を解け．$$ {disp} $$",
                   fill_choices(ans, _quad_alts(fn, roots, op, pieces), [], rng),
                   hints=QUAD_HINTS, solution=[pro],
                   meta={"fn": fn, "f": ("quad", a, b, c), "op": op, "pieces": pieces},
                   exam_short=f"${disp}$", exam_answer=ans, answer_figure=viz)


def g_quad_tan(rng):
    k, disp = rng.choice([
        (R(1), r"\tan^2\theta = 1"), (R(1), r"\tan^2\theta - 1 = 0"),
        (SQ3, r"\tan^2\theta = 3"), (SQ3, r"\tan^2\theta - 3 = 0"),
        (SQ3 / 3, r"3\tan^2\theta = 1"), (SQ3 / 3, r"3\tan^2\theta - 1 = 0")])
    kf = float(k)
    pieces = solve_theta("tan", lambda t: t * t - kf * kf, "=")
    ans = theta_tex(pieces)
    p1 = solve_theta("tan", lambda t: t - kf, "=")
    p2 = solve_theta("tan", lambda t: t + kf, "=")
    pro = (rf"$\tan^2\theta = {(k * k).tex()}$ より $\tan\theta = \pm {k.tex()}$．"
           rf"$\tan\theta = {k.tex()}$ より $ {theta_tex(p1)} $，"
           rf"$\tan\theta = -{k.tex()}$ より $ {theta_tex(p2)} $．以上より，$ {ans} $．")
    alts = [(theta_tex(p1), r"$\tan\theta$ は負の値もとる．$\tan\theta = \pm(\text{数})$ の両方を考えよう．"),
            (theta_tex(p2), r"$\tan\theta$ は正の値もとる．$\tan\theta = \pm(\text{数})$ の両方を考えよう．"),
            (theta_tex(p1[:1] + p2[:1]), r"$\tan\theta$ の周期は $\pi$ である．$0 \leqq \theta < 2\pi$ には解が4つある．")]
    return Problem("三角方程式(tan の2次)", "標準", rf"{DOMAIN} のとき，次の方程式を解け．$$ {disp} $$",
                   fill_choices(ans, alts, [], rng),
                   hints=[r"$\tan^2\theta = a$ なら $\tan\theta = \pm\sqrt{a}$．"],
                   solution=[pro],
                   meta={"fn": "tan", "f": ("quad", 1, 0, -kf * kf), "op": "=", "pieces": pieces},
                   exam_short=f"${disp}$", exam_answer=ans,
                   answer_figure={"kind": "unit_circle", "fn": "tan", "vals": [k, -k], "pieces": pieces})


# ======================================================================
#  三角関数のグラフ(拡大・縮小/平行移動)
# ======================================================================
def _graph_problem(rng, correct, cands, title, level):
    pool = []
    for s in cands:
        if s["b"] <= 0:
            continue
        if same_graph(s, correct) or any(same_graph(s, t) for t in pool):
            continue
        pool.append(s)
    if len(pool) < 3:
        raise Retry
    wrong = rng.sample(pool, 3)
    a, b, c, d, fn = correct["a"], correct["b"], correct["c"], correct["d"], correct["fn"]
    top, bot = F(d) + abs(a), F(d) - abs(a)
    pro = rf"グラフより最大値 ${tx(top)}$，最小値 ${tx(bot)}$ であるから，"
    if d:
        pro += rf"グラフは $y = {d}$ を中心に上下に振れ，振幅は ${tx(abs(a))}$．"
    else:
        pro += rf"振幅は ${tx(abs(a))}$．"
    pro += rf"周期は ${pi_tex(F(2) / b)}$($\dfrac{{2\pi}}{{{tx(b)}}}$)．"
    base = fspec(fn, abs(a), b)
    if a < 0:
        pro += rf"山・谷の向きが $ {spec_tex(base)} $ と上下逆である．"
    if c:
        pro += (rf"グラフは $ {spec_tex(fspec(fn, a, b))} $ のグラフを $\theta$ 軸方向に "
                rf"${pi_tex(c)}$ だけ平行移動したものである．")
        if correct["expand"]:
            pro += rf"$ {spec_tex(correct)} $ は $ {spec_tex(dict(correct, expand=False))} $ と変形できる．"
    if d:
        pro += rf"グラフは $ {spec_tex(fspec(fn, a, b))} $ を $y$ 軸方向に ${d}$ だけ平行移動したものである．"
    choices = fill_choices(spec_tex(correct), [(spec_tex(s), graph_diff_reason(s, correct)) for s in wrong], [], rng)
    return Problem(title, level, "次のグラフを表す関数を選べ．", choices,
                   hints=["最大値・最小値から振幅と上下の平行移動を読み取る．",
                          r"山から次の山までの長さが周期．$y = \sin b\theta$ の周期は $\dfrac{2\pi}{b}$．",
                          r"$\theta = 0$ での値や山・谷の位置から，$\theta$ 軸方向の平行移動を考える．"],
                   solution=[pro], meta={"spec": correct},
                   exam_short="次のグラフを表す関数を，(ア)〜(エ)から1つ選べ．", exam_choices=True,
                   figure=correct)


def g_graph_scale(rng):
    fn = rng.choice(["sin", "cos"])
    other = "cos" if fn == "sin" else "sin"
    a = rng.choice([F(2), F(3), F(1, 2), F(-2), F(-1), F(1)])
    b = rng.choice([F(2), F(3), F(1, 2), F(1)])
    if abs(a) == 1 and b == 1:
        raise Retry
    cands = [fspec(fn, a, 1 / b), fspec(other, a, b), fspec(fn, -a, b), fspec(fn, a, 2 * b), fspec(other, -a, b)]
    if a > 0:
        cands.append(fspec(fn, b, a))
    return _graph_problem(rng, fspec(fn, a, b), cands, "グラフの拡大・縮小", "基本")


def g_graph_shift(rng):
    fn = rng.choice(["sin", "cos"])
    other = "cos" if fn == "sin" else "sin"
    mode = rng.choice(["h", "h", "v", "comb"])
    if mode == "h":
        a = rng.choice([1, 1, 2])
        c = rng.choice([F(1, 6), F(1, 4), F(1, 3)]) * rng.choice([1, -1])
        correct = fspec(fn, a, 1, c)
        cands = [fspec(fn, a, 1, -c), fspec(other, a, 1, c), fspec(other, a, 1, -c),
                 fspec(fn, a, 1, 2 * c), fspec(fn, -a, 1, c)]
    elif mode == "v":
        d = rng.choice([1, -1, 2, -2])
        correct = fspec(fn, 1, 1, 0, d)
        cands = [fspec(fn, 1, 1, 0, -d), fspec(other, 1, 1, 0, d),
                 fspec(fn, abs(d) + 1, 1, 0, 0), fspec(fn, 1, 2, 0, d), fspec(fn, -1, 1, 0, d)]
    else:
        a = rng.choice([1, 2])
        c = rng.choice([F(1, 6), F(1, 4)]) * rng.choice([1, -1])
        correct = fspec(fn, a, 2, c, expand=True)
        cands = [fspec(fn, a, 2, c / 2, expand=True), fspec(fn, a, 2, -c, expand=True),
                 fspec(other, a, 2, c, expand=True), fspec(fn, a, 1, 2 * c)]
    return _graph_problem(rng, correct, cands, "グラフの平行移動", "標準")


# ======================================================================
#  三角関数の相互関係
# ======================================================================
QUAD_RANGE = {1: r"0 < \theta < \frac{\pi}{2}", 2: r"\frac{\pi}{2} < \theta < \pi",
              3: r"\pi < \theta < \frac{3}{2}\pi", 4: r"\frac{3}{2}\pi < \theta < 2\pi"}
SIGN = {"sin": {1: 1, 2: 1, 3: -1, 4: -1}, "cos": {1: 1, 2: -1, 3: -1, 4: 1},
        "tan": {1: 1, 2: -1, 3: 1, 4: -1}}
SIN_VALUES = [F(3, 5), F(4, 5), F(5, 13), F(12, 13), F(8, 17), F(15, 17),
              F(1, 3), F(2, 3), F(1, 4), F(3, 4)]
TAN_VALUES = [F(2), F(3), F(1, 2), F(1, 3), F(3, 4), F(4, 3), F(5, 12), F(12, 5)]


def _cond(rng, q):
    if rng.random() < 0.5:
        return rf"${QUAD_RANGE[q]}$ で", rf"${QUAD_RANGE[q]}$ では"
    return rf"$\theta$ が第{q}象限の角で", rf"第{q}象限では"


def _pair(n1, v1, n2, v2):
    return rf"\{n1}\theta = {R(v1).tex()},\ \{n2}\theta = {R(v2).tex()}"


def g_given_sincos(rng):
    given = rng.choice(["sin", "cos"])
    other = "cos" if given == "sin" else "sin"
    q = rng.choice([1, 2, 2, 3, 3, 4, 4])
    p = rng.choice(SIN_VALUES) * SIGN[given][q]
    o_sq = 1 - p * p
    o = Rad.sqrt(o_sq) * SIGN[other][q]
    s, c = (R(p), o) if given == "sin" else (o, R(p))
    t = s / c
    cond, where = _cond(rng, q)
    st = rf"{cond}，$\{given}\theta = {tx(p)}$ のとき，$\{other}\theta$，$\tan\theta$ の値を求めよ．"
    ans = _pair(other, o, "tan", t)
    pro = (rf"$\sin^2\theta + \cos^2\theta = 1$ より "
           rf"$\{other}^2\theta = 1 - {sq_tex(p)} = {tx(o_sq)}$．"
           rf"{where} $\{other}\theta {'>' if SIGN[other][q] > 0 else '<'} 0$ であるから "
           rf"$\{other}\theta = {o.tex()}$．"
           rf"$\tan\theta = \dfrac{{\sin\theta}}{{\cos\theta}} = {t.tex()}$．")
    o2 = -o
    s2, c2 = (R(p), o2) if given == "sin" else (o2, R(p))
    alts = [(_pair(other, o2, "tan", s2 / c2), rf"$\theta$ の範囲(象限)から $\{other}\theta$ の符号を確かめよう．"),
            (_pair(other, o, "tan", c / s), r"$\tan\theta = \dfrac{\sin\theta}{\cos\theta}$ である．分母と分子が逆になっていないか．"),
            (_pair(other, R(o_sq) * SIGN[other][q], "tan", R(p) / (R(o_sq) * SIGN[other][q]) if given == "sin"
                   else (R(o_sq) * SIGN[other][q]) / R(p)),
             rf"$\{other}^2\theta$ の値のままになっている．平方根をとろう．")]
    return Problem("相互関係(sin・cos から)", "基本", st, fill_choices(ans, alts, [], rng),
                   hints=[r"$\sin^2\theta + \cos^2\theta = 1$ を使う．",
                          "θ の範囲(象限)から，求める値の符号を決める．",
                          r"$\tan\theta = \dfrac{\sin\theta}{\cos\theta}$．"],
                   solution=[pro], meta={"q": q, "s": s, "c": c}, exam_answer=ans)


def g_given_tan(rng):
    q = rng.choice([1, 2, 3, 4])
    t = rng.choice(TAN_VALUES) * SIGN["tan"][q]
    c2 = 1 / (1 + t * t)
    c = Rad.sqrt(c2) * SIGN["cos"][q]
    s = c * t
    cond, where = _cond(rng, q)
    st = rf"{cond}，$\tan\theta = {tx(t)}$ のとき，$\cos\theta$，$\sin\theta$ の値を求めよ．"
    ans = _pair("cos", c, "sin", s)
    pro = (rf"$1 + \tan^2\theta = \dfrac{{1}}{{\cos^2\theta}}$ より "
           rf"$\cos^2\theta = \dfrac{{1}}{{1 + {sq_tex(t)}}} = {tx(c2)}$．"
           rf"{where} $\cos\theta {'>' if SIGN['cos'][q] > 0 else '<'} 0$ であるから "
           rf"$\cos\theta = {c.tex()}$．"
           rf"$\sin\theta = \tan\theta\cos\theta = {tx(t, True)} \times {c.tex(True)} = {s.tex()}$．")
    alts = [(_pair("cos", -c, "sin", -s), "象限から cos の符号を確かめよう．"),
            (_pair("cos", s, "sin", c), "sin と cos が入れかわっていないか確かめよう．"),
            (_pair("cos", c, "sin", c / R(t)), r"$\sin\theta = \tan\theta\cos\theta$ である(割るのではなく掛ける)．"),
            (_pair("cos", R(c2) * SIGN["cos"][q], "sin", R(c2) * SIGN["cos"][q] * R(t)),
             r"$\cos^2\theta$ の値のままになっている．平方根をとろう．")]
    return Problem("相互関係(tan から)", "標準", st, fill_choices(ans, alts, [], rng),
                   hints=[r"$1 + \tan^2\theta = \dfrac{1}{\cos^2\theta}$ を使う．",
                          "θ の範囲(象限)から cos の符号を決める．",
                          r"$\sin\theta = \tan\theta\cos\theta$．"],
                   solution=[pro], meta={"q": q, "s": s, "c": c}, exam_answer=ans)


def g_sum_product(rng):
    k = rng.choice([R(F(1, 2)), R(F(1, 3)), R(F(2, 3)), R(F(1, 4)), Rad({2: F(1, 2)}), Rad({3: F(1, 2)})])
    plus = rng.random() < 0.6
    k2 = (k * k).rational()
    if plus:
        sc = (k2 - 1) / 2
        cube = k * (1 - sc)
        lhs, cube_l = r"\sin\theta + \cos\theta", r"\sin^3\theta + \cos^3\theta"
        pro = (rf"両辺を2乗すると $\sin^2\theta + 2\sin\theta\cos\theta + \cos^2\theta = {tx(k2)}$．"
               rf"$\sin^2\theta + \cos^2\theta = 1$ より $1 + 2\sin\theta\cos\theta = {tx(k2)}$，"
               rf"よって $\sin\theta\cos\theta = {tx(sc)}$．"
               rf"また $\sin^3\theta + \cos^3\theta = (\sin\theta + \cos\theta)"
               rf"(\sin^2\theta - \sin\theta\cos\theta + \cos^2\theta) = {k.tex()}\left(1 - {tx(sc, True)}\right) = {cube.tex()}$．")
        bad_sc, bad_cube = (1 - k2) / 2, k * (1 + sc)
        bad2 = k2 - 1
    else:
        sc = (1 - k2) / 2
        cube = k * (1 + sc)
        lhs, cube_l = r"\sin\theta - \cos\theta", r"\sin^3\theta - \cos^3\theta"
        pro = (rf"両辺を2乗すると $\sin^2\theta - 2\sin\theta\cos\theta + \cos^2\theta = {tx(k2)}$．"
               rf"$\sin^2\theta + \cos^2\theta = 1$ より $1 - 2\sin\theta\cos\theta = {tx(k2)}$，"
               rf"よって $\sin\theta\cos\theta = {tx(sc)}$．"
               rf"また $\sin^3\theta - \cos^3\theta = (\sin\theta - \cos\theta)"
               rf"(\sin^2\theta + \sin\theta\cos\theta + \cos^2\theta) = {k.tex()}\left(1 + {tx(sc, True)}\right) = {cube.tex()}$．")
        bad_sc, bad_cube = (k2 - 1) / 2, k * (1 - sc)
        bad2 = 1 - k2
    pair = lambda a, b: rf"\sin\theta\cos\theta = {tx(a)},\ {cube_l} = {R(b).tex()}"
    ans = pair(sc, cube)
    alts = [(pair(bad_sc, k * (1 - bad_sc) if plus else k * (1 + bad_sc)),
             r"2乗したあとの符号に注意．$(\sin\theta \pm \cos\theta)^2 = 1 \pm 2\sin\theta\cos\theta$．"),
            (pair(sc, bad_cube), r"$a^3 \pm b^3 = (a \pm b)(a^2 \mp ab + b^2)$ の符号を確かめよう．"),
            (pair(bad2, k * (1 - bad2) if plus else k * (1 + bad2)), r"$2\sin\theta\cos\theta$ の 2 で割るのを忘れていないか．")]
    st = rf"$ {lhs} = {k.tex()} $ のとき，$\sin\theta\cos\theta$，$ {cube_l} $ の値を求めよ．"
    return Problem("相互関係(和と積)", "標準", st, fill_choices(ans, alts, [], rng),
                   hints=["両辺を2乗する．", r"$\sin^2\theta + \cos^2\theta = 1$ を使う．",
                          r"$a^3 + b^3 = (a + b)(a^2 - ab + b^2)$．"],
                   solution=[pro], meta={"k": k, "plus": plus, "sc": sc, "cube": cube}, exam_answer=ans)


SIMPLIFY = {
    "tan_sin": [(r"(1 + \tan^2\theta)(1 - \sin^2\theta)", "1",
                 r"$1 + \tan^2\theta = \dfrac{1}{\cos^2\theta}$，$1 - \sin^2\theta = \cos^2\theta$ より "
                 r"$\dfrac{1}{\cos^2\theta}\cdot\cos^2\theta = 1$．",
                 [r"\cos^2\theta", r"\sin^2\theta", r"\tan^2\theta", "0"])],
    "frac": [(r"\dfrac{\sin^2\theta}{1 - \cos\theta}", r"1 + \cos\theta",
              r"$\sin^2\theta = 1 - \cos^2\theta = (1 - \cos\theta)(1 + \cos\theta)$ より "
              r"$\dfrac{(1 - \cos\theta)(1 + \cos\theta)}{1 - \cos\theta} = 1 + \cos\theta$．",
              [r"1 - \cos\theta", r"\cos\theta", r"1 + \sin\theta"]),
             (r"\dfrac{\cos^2\theta}{1 + \sin\theta}", r"1 - \sin\theta",
              r"$\cos^2\theta = 1 - \sin^2\theta = (1 - \sin\theta)(1 + \sin\theta)$ より "
              r"$\dfrac{(1 - \sin\theta)(1 + \sin\theta)}{1 + \sin\theta} = 1 - \sin\theta$．",
              [r"1 + \sin\theta", r"\sin\theta", r"1 - \cos\theta"])],
    "diff_frac": [(r"\dfrac{\cos\theta}{1 - \sin\theta} - \dfrac{\cos\theta}{1 + \sin\theta}", r"2\tan\theta",
                   r"通分すると $\dfrac{\cos\theta(1 + \sin\theta) - \cos\theta(1 - \sin\theta)}{1 - \sin^2\theta}"
                   r" = \dfrac{2\sin\theta\cos\theta}{\cos^2\theta} = \dfrac{2\sin\theta}{\cos\theta} = 2\tan\theta$．",
                   [r"\dfrac{2}{\tan\theta}", r"2\sin\theta", "0"])],
    "recip": [(r"\dfrac{1}{1 + \sin\theta} + \dfrac{1}{1 - \sin\theta}", r"\dfrac{2}{\cos^2\theta}",
               r"通分すると $\dfrac{(1 - \sin\theta) + (1 + \sin\theta)}{1 - \sin^2\theta} = \dfrac{2}{\cos^2\theta}$．",
               [r"\dfrac{2}{\sin^2\theta}", r"\dfrac{2\sin\theta}{\cos^2\theta}", "2"]),
              (r"\dfrac{1}{1 + \cos\theta} + \dfrac{1}{1 - \cos\theta}", r"\dfrac{2}{\sin^2\theta}",
               r"通分すると $\dfrac{(1 - \cos\theta) + (1 + \cos\theta)}{1 - \cos^2\theta} = \dfrac{2}{\sin^2\theta}$．",
               [r"\dfrac{2}{\cos^2\theta}", r"\dfrac{2\cos\theta}{\sin^2\theta}", "2"])],
}


def g_simplify(rng):
    kind = rng.choice(["sq_sum", "sq_sum", "tan_sin", "frac", "diff_frac", "recip"])
    if kind == "sq_sum":
        a, b = rng.choice([1, 2, 3]), rng.choice([1, 2, 3])
        A, B = coef_tex(a), coef_tex(b)
        expr = rf"({A}\sin\theta + {B}\cos\theta)^2 + ({B}\sin\theta - {A}\cos\theta)^2"
        ans = str(a * a + b * b)
        pro = (rf"展開すると $({a*a}\sin^2\theta + {2*a*b}\sin\theta\cos\theta + {b*b}\cos^2\theta)"
               rf" + ({b*b}\sin^2\theta - {2*a*b}\sin\theta\cos\theta + {a*a}\cos^2\theta)"
               rf" = {a*a + b*b}(\sin^2\theta + \cos^2\theta) = {a*a + b*b}$．")
        pro = pro.replace(r"(1\sin", r"(\sin").replace(r" 1\sin", r" \sin").replace(r" 1\cos", r" \cos")
        wr = [str(a * a - b * b) if a != b else str(2 * a * b), str((a + b) ** 2), str(2 * (a * a + b * b))]
        wrongs = [(w, r"展開して $\sin^2\theta + \cos^2\theta = 1$ を使おう．") for w in wr]
    else:
        expr, ans, pro, wr = rng.choice(SIMPLIFY[kind])
        wrongs = [(w, r"$\sin^2\theta + \cos^2\theta = 1$ を使って式を変形しよう．") for w in wr]
    return Problem("相互関係(式の簡単化)", "基本", rf"次の式を簡単にせよ．$$ {expr} $$",
                   fill_choices(ans, wrongs, [], rng),
                   hints=[r"$\sin^2\theta + \cos^2\theta = 1$，$1 + \tan^2\theta = \dfrac{1}{\cos^2\theta}$ を使う．",
                          "分数の式は通分する．"],
                   solution=[pro], meta={"kind": kind}, exam_answer=ans)


# ======================================================================
#  扇形(弧の長さ・面積)
# ======================================================================
SECTOR_ANGLES = [F(1, 6), F(1, 4), F(1, 3), F(1, 2), F(2, 3), F(3, 4), F(5, 6),
                 F(5, 4), F(4, 3), F(3, 2)]
CM, CM2 = r"\,\mathrm{cm}", r"\,\mathrm{cm}^2"


def _sector(deg, r_label, ang_label, arc_label=None):
    return {"kind": "sector", "deg": float(deg), "r_label": r_label, "ang_label": ang_label, "arc_label": arc_label}


def g_arc(rng):
    kind = rng.choice(["rad", "deg", "angle", "perimeter"])
    r = rng.randint(2, 12)
    th = rng.choice(SECTOR_ANGLES)
    deg = int(th * 180)
    ell = F(r) * th
    deg_wrong = (rf"{r * deg}\pi", r"中心角は弧度法(ラジアン)に直してから $\ell = r\theta$ に代入しよう．")
    if kind == "rad":
        st = rf"半径 ${r}{CM}$，中心角 ${pi_tex(th)}$ の扇形の弧の長さ $\ell$ を求めよ．"
        fig = _sector(th * 180, f"{r}{CM}", pi_tex(th), r"\ell")
        ans = rf"\ell = {pi_tex(ell)}{CM}"
        pro = rf"$\ell = r\theta = {r} \times {pi_tex(th)} = {pi_tex(ell)}$ より $ {pi_tex(ell)}{CM} $．"
        alts = [(rf"\ell = {pi_tex(F(r * r) * th / 2)}{CM}", r"それは面積の公式である．弧の長さは $\ell = r\theta$．"),
                (rf"\ell = {pi_tex(2 * F(r) * th)}{CM}", r"$\ell = r\theta$ である(直径ではなく半径を掛ける)．"),
                (rf"\ell = {pi_tex(F(r) * th / 2)}{CM}", r"$\ell = r\theta$ である．")]
    elif kind == "deg":
        st = rf"半径 ${r}{CM}$，中心角 ${deg}^\circ$ の扇形の弧の長さ $\ell$ を求めよ．"
        fig = _sector(th * 180, f"{r}{CM}", rf"{deg}^\circ", r"\ell")
        ans = rf"\ell = {pi_tex(ell)}{CM}"
        pro = (rf"${deg}^\circ = {deg} \times \dfrac{{\pi}}{{180}} = {pi_tex(th)}$ であるから，"
               rf"$\ell = r\theta = {r} \times {pi_tex(th)} = {pi_tex(ell)}$ より $ {pi_tex(ell)}{CM} $．")
        alts = [(rf"\ell = {r * deg}{CM}", deg_wrong[1]),
                (rf"\ell = {pi_tex(F(r * r) * th / 2)}{CM}", r"それは面積の公式である．弧の長さは $\ell = r\theta$．"),
                (rf"\ell = {pi_tex(2 * F(r) * th)}{CM}", r"$\ell = r\theta$ である．")]
    elif kind == "angle":
        st = rf"半径 ${r}{CM}$，弧の長さ ${pi_tex(ell)}{CM}$ の扇形の中心角 $\theta$ を弧度法で求めよ．"
        fig = _sector(th * 180, f"{r}{CM}", TH, pi_tex(ell) + CM)
        ans = rf"\theta = {pi_tex(th)}"
        pro = rf"$\ell = r\theta$ より $\theta = \dfrac{{\ell}}{{r}} = {pi_tex(ell)} \div {r} = {pi_tex(th)}$．"
        alts = [(rf"\theta = {pi_tex(ell * r)}", r"$\theta = \dfrac{\ell}{r}$ である(掛けるのではなく割る)．"),
                (rf"\theta = {pi_tex(2 * th)}", r"$\ell = r\theta$ である．"),
                (rf"\theta = {pi_tex(th / 2)}", r"$\ell = r\theta$ である．")]
    else:
        st = rf"半径 ${r}{CM}$，中心角 ${pi_tex(th)}$ の扇形の周の長さを求めよ．"
        fig = _sector(th * 180, f"{r}{CM}", pi_tex(th))
        ans = rf"{2 * r} + {pi_tex(ell)}\ (\mathrm{{cm}})"
        pro = (rf"弧の長さは $\ell = r\theta = {r} \times {pi_tex(th)} = {pi_tex(ell)}$．"
               rf"周の長さは(半径2本)+(弧)$= 2 \times {r} + {pi_tex(ell)} = {2 * r} + {pi_tex(ell)}$ より "
               rf"$ {2 * r} + {pi_tex(ell)}\ (\mathrm{{cm}}) $．")
        alts = [(rf"{pi_tex(ell)}\ (\mathrm{{cm}})", "周の長さには半径2本も含まれる．"),
                (rf"{r} + {pi_tex(ell)}\ (\mathrm{{cm}})", "扇形の周には半径が2本ある．"),
                (rf"{2 * r} + {pi_tex(2 * ell)}\ (\mathrm{{cm}})", r"弧の長さは $\ell = r\theta$．")]
    return Problem("扇形の弧の長さ", "基本", st, fill_choices(ans, alts, [], rng),
                   hints=[r"中心角は弧度法(ラジアン)で表す．$180^\circ = \pi$．", r"弧の長さは $\ell = r\theta$．"],
                   solution=[pro], meta={"r": r, "th": th, "kind": kind}, exam_answer=ans,
                   figure=fig, figure_side=True)


def g_area(rng):
    kind = rng.choice(["rad", "deg", "rl"])
    r = rng.randint(2, 12)
    th = rng.choice(SECTOR_ANGLES)
    deg = int(th * 180)
    S = F(r * r) * th / 2
    if kind == "rad":
        st = rf"半径 ${r}{CM}$，中心角 ${pi_tex(th)}$ の扇形の面積 $S$ を求めよ．"
        fig = _sector(th * 180, f"{r}{CM}", pi_tex(th))
        ans = rf"S = {pi_tex(S)}{CM2}"
        pro = (rf"$S = \dfrac{{1}}{{2}}r^2\theta = \dfrac{{1}}{{2}} \times {r}^2 \times {pi_tex(th)}"
               rf" = {pi_tex(S)}$ より $ {pi_tex(S)}{CM2} $．")
        alts = [(rf"S = {pi_tex(2 * S)}{CM2}", r"$S = \dfrac{1}{2}r^2\theta$ である．$\dfrac{1}{2}$ を忘れていないか．"),
                (rf"S = {pi_tex(F(r) * th)}{CM2}", r"それは弧の長さである．面積は $S = \dfrac{1}{2}r^2\theta$．"),
                (rf"S = {pi_tex(F(r) * th / 2)}{CM2}", r"$S = \dfrac{1}{2}r^2\theta$ である($r$ は2乗)．")]
    elif kind == "deg":
        st = rf"半径 ${r}{CM}$，中心角 ${deg}^\circ$ の扇形の面積 $S$ を求めよ．"
        fig = _sector(th * 180, f"{r}{CM}", rf"{deg}^\circ")
        ans = rf"S = {pi_tex(S)}{CM2}"
        pro = (rf"${deg}^\circ = {pi_tex(th)}$ であるから，"
               rf"$S = \dfrac{{1}}{{2}}r^2\theta = \dfrac{{1}}{{2}} \times {r}^2 \times {pi_tex(th)}"
               rf" = {pi_tex(S)}$ より $ {pi_tex(S)}{CM2} $．")
        alts = [(rf"S = {tx(F(r * r * deg, 2))}{CM2}", r"中心角は弧度法(ラジアン)に直してから代入しよう．"),
                (rf"S = {pi_tex(2 * S)}{CM2}", r"$S = \dfrac{1}{2}r^2\theta$ である．"),
                (rf"S = {pi_tex(F(r) * th)}{CM2}", r"それは弧の長さである．")]
    else:
        ell = rng.randint(2, 4 * r)
        S = F(r * ell, 2)
        st = rf"半径 ${r}{CM}$，弧の長さ ${ell}{CM}$ の扇形の面積 $S$ を求めよ．"
        fig = _sector(math.degrees(ell / r), f"{r}{CM}", "", f"{ell}{CM}")
        ans = rf"S = {tx(S)}{CM2}"
        pro = (rf"$S = \dfrac{{1}}{{2}}r\ell = \dfrac{{1}}{{2}} \times {r} \times {ell} = {tx(S)}$ より "
               rf"$ {tx(S)}{CM2} $．")
        alts = [(rf"S = {r * ell}{CM2}", r"$S = \dfrac{1}{2}r\ell$ である．$\dfrac{1}{2}$ を忘れていないか．"),
                (rf"S = {tx(F(r * r * ell, 2))}{CM2}", r"$S = \dfrac{1}{2}r\ell$ である．"),
                (rf"S = {tx(F(ell * ell, 2))}{CM2}", r"$S = \dfrac{1}{2}r\ell$ である．")]
    if len({a[0] for a in alts} | {ans}) < 4:
        raise Retry
    return Problem("扇形の面積", "基本", st, fill_choices(ans, alts, [], rng),
                   hints=[r"中心角は弧度法で表す．", r"面積は $S = \dfrac{1}{2}r^2\theta = \dfrac{1}{2}r\ell$．"],
                   solution=[pro], meta={"r": r, "th": th, "kind": kind}, exam_answer=ans,
                   figure=fig, figure_side=True)


AREA_HINTS = [r"扇形の面積は $S = \dfrac{1}{2}r^2\theta$(中心角 $\theta$ は弧度法)．",
              r"わかっている数値を公式に代入して，求めたい文字についての式にする．"]


def g_area_r(rng):
    """面積 S と中心角 θ から半径 r を求める"""
    kind = rng.choice(["rad", "deg"])
    r = rng.randint(2, 12)
    th = rng.choice(SECTOR_ANGLES)
    deg = int(th * 180)
    S = F(r * r) * th / 2
    ang = pi_tex(th) if kind == "rad" else rf"{deg}^\circ"
    st = rf"面積 ${pi_tex(S)}{CM2}$，中心角 ${ang}$ の扇形の半径 $r$ を求めよ．"
    fig = _sector(th * 180, "r", ang)
    ans = rf"r = {r}{CM}"
    pro = (rf"${deg}^\circ = {deg} \times \dfrac{{\pi}}{{180}} = {pi_tex(th)}$ である．" if kind == "deg" else "")
    pro += (rf"$S = \dfrac{{1}}{{2}}r^2\theta$ より $ {pi_tex(S)} = \dfrac{{1}}{{2}} \times r^2 \times {pi_tex(th)}"
            rf" = {pi_tex(th / 2)} r^2 $．"
            rf"両辺を ${pi_tex(th / 2)}$ で割って $r^2 = {pi_tex(S)} \div {pi_tex(th / 2)} = {r * r}$．"
            rf"$r > 0$ より $r = \sqrt{{{r * r}}} = {r}$．よって $ {r}{CM} $．")
    alts = [(rf"r = {r * r}{CM}", r"$r^2$ の値が求まったら，最後に $r > 0$ の平方根をとろう．"),
            (rf"r = {tx(sqrt_rad(F(r * r, 2)))}{CM}", r"$S = \dfrac{1}{2}r^2\theta$ の $\dfrac{1}{2}$ を忘れていないか．"),
            (rf"r = {tx(F(r * r, 2))}{CM}", r"$S = r\theta$ ではない．面積は $S = \dfrac{1}{2}r^2\theta$．")]
    if len({a[0] for a in alts} | {ans}) < 4:
        raise Retry
    return Problem("扇形の半径(面積と中心角から)", "基本", st, fill_choices(ans, alts, [], rng),
                   hints=AREA_HINTS, solution=[pro], meta={"r": r, "th": th, "S": S, "kind": kind},
                   exam_answer=ans, figure=fig, figure_side=True)


def g_area_th(rng):
    """面積 S と半径 r から中心角 θ を求める"""
    r = rng.randint(2, 12)
    th = rng.choice(SECTOR_ANGLES)
    S = F(r * r) * th / 2
    st = rf"半径 ${r}{CM}$，面積 ${pi_tex(S)}{CM2}$ の扇形の中心角 $\theta$ を弧度法で求めよ．"
    fig = _sector(th * 180, f"{r}{CM}", TH)
    ans = rf"\theta = {pi_tex(th)}"
    pro = (rf"$S = \dfrac{{1}}{{2}}r^2\theta$ より $ {pi_tex(S)} = \dfrac{{1}}{{2}} \times {r}^2 \times \theta "
           rf"= {tx(F(r * r, 2))}\theta $．"
           rf"両辺を ${tx(F(r * r, 2))}$ で割って $\theta = {pi_tex(S)} \div {tx(F(r * r, 2))} = {pi_tex(th)}$．")
    alts = [(rf"\theta = {pi_tex(th / 2)}", r"$S = \dfrac{1}{2}r^2\theta$ である．割る数を確かめよう．"),
            (rf"\theta = {pi_tex(2 * th)}", r"$S = \dfrac{1}{2}r^2\theta$ の $\dfrac{1}{2}$ を忘れていないか．"),
            (rf"\theta = {pi_tex(th * r)}", r"$S = \dfrac{1}{2}r^2\theta$ である($r$ は2乗)．")]
    if len({a[0] for a in alts} | {ans}) < 4:
        raise Retry
    return Problem("扇形の中心角(面積と半径から)", "基本", st, fill_choices(ans, alts, [], rng),
                   hints=AREA_HINTS, solution=[pro], meta={"r": r, "th": th, "S": S, "kind": "angle"},
                   exam_answer=ans, figure=fig, figure_side=True)


# ======================================================================
#  登録
# ======================================================================
REGISTRY = [
    ProblemType("t1_value", "三角関数の値(0°〜720°, 0〜4π)", "基本", g_value,
                intro="次の値を求めよ．", points=2, layout="grid", cols=5, unit="一般角と三角関数・弧度法"),
    ProblemType("t1_value_easy", "三角関数の値(0°〜360°, 0〜2π)", "基本", g_value_easy, intro="次の値を求めよ．",
                points=2, layout="grid", cols=5, unit="一般角と三角関数・弧度法"),
    ProblemType("t1_value_neg", "三角関数の値(-720°〜0°, -4π〜0)", "基本", g_value_neg,
                intro="次の値を求めよ．", points=2, layout="grid", cols=5, unit="一般角と三角関数・弧度法"),
    ProblemType("t1_eq", "三角方程式(基本)", "基本", g_eq_basic, intro=EQ_INTRO, points=4, height=1 / 3,
                unit="三角関数の方程式と不等式"),
    ProblemType("t1_ineq", "三角不等式(基本)", "基本", g_ineq_basic, intro=EQ_INTRO, points=4, height=1 / 3,
                unit="三角関数の方程式と不等式"),
    ProblemType("t1_quad", "三角方程式(2次)", "標準", g_quad_direct, intro=EQ_INTRO, points=4, height=1 / 3,
                unit="三角関数の方程式と不等式"),
    ProblemType("t1_quad_sub", "三角方程式(相互関係で1種類にそろえる)", "標準", g_quad_subst, intro=EQ_INTRO,
                points=4, height=1 / 3, unit="三角関数の方程式と不等式"),
    ProblemType("t1_quad_ineq", "三角不等式(2次)", "標準", g_quad_ineq, intro=EQ_INTRO, points=4, height=1 / 3,
                unit="三角関数の方程式と不等式"),
    ProblemType("t1_quad_tan", "三角方程式(tan の2次)", "標準", g_quad_tan, intro=EQ_INTRO, points=4, height=1 / 3,
                unit="三角関数の方程式と不等式"),
    ProblemType("t1_graph_scale", "グラフの拡大・縮小", "基本", g_graph_scale, intro="次の問いに答えよ．", points=5,
                height=1 / 2, unit="三角関数のグラフ・グラフの拡大と縮小"),
    ProblemType("t1_graph_shift", "グラフの平行移動", "標準", g_graph_shift, intro="次の問いに答えよ．", points=5,
                height=1 / 2, unit="三角関数のグラフ・グラフの拡大と縮小"),
    ProblemType("t1_id_sincos", "相互関係(sin・cos から)", "基本", g_given_sincos, intro="次の問いに答えよ．",
                points=5, height=1 / 2, unit="三角関数の性質"),
    ProblemType("t1_id_tan", "相互関係(tan から)", "標準", g_given_tan, intro="次の問いに答えよ．", points=5,
                height=1 / 2, unit="三角関数の性質"),
    ProblemType("t1_id_sum", "相互関係(和と積)", "標準", g_sum_product, intro="次の問いに答えよ．", points=5,
                height=1 / 2, unit="三角関数の性質"),
    ProblemType("t1_id_simplify", "相互関係(式の簡単化)", "基本", g_simplify, intro="次の問いに答えよ．", points=5,
                height=1 / 2, unit="三角関数の性質"),
    ProblemType("t1_arc", "扇形の弧の長さ", "基本", g_arc, intro="", points=5, height=1 / 2, unit="弧度法"),
    ProblemType("t1_area", "扇形の面積", "基本", g_area, intro="", points=5, height=1 / 2, unit="弧度法"),
    ProblemType("t1_area_r", "扇形の半径(面積と中心角から)", "基本", g_area_r, intro="", points=5, height=1 / 2,
                unit="弧度法"),
    ProblemType("t1_area_th", "扇形の中心角(面積と半径から)", "基本", g_area_th, intro="", points=5, height=1 / 2,
                unit="弧度法"),
]
