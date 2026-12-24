"""グラフの平行移動・拡大縮小(パターン別)と,テントマップ f(f(x)) の問題の型

y = f(x) をもとに,次のパターンでグラフを移した式を,グラフから読み取る(4択)。
    1. y = f(x - a)            x 軸方向に a 平行移動
    2. y = f(x) + b            y 軸方向に b 平行移動
    3. y = f(A(x - a))         y = f(Ax) を x 軸方向に a 平行移動
    4. y = f(Ax) + b           y = f(Ax) を y 軸方向に b 平行移動
    5. y = f(x - a) + b        x 軸方向に a,y 軸方向に b 平行移動
    6. y = f(A(x - a)) + b     y = f(Ax) を x 軸方向に a,y 軸方向に b 平行移動
    7. y = L·(1〜6 のどれか)    y 軸方向に L 倍(中心線・底の線 y = b も y = Lb に移る)

f は次の4種類(sin・cos の変数は θ。ほかの三角関数の問題とそろえる)。
    trig    sin θ,cos θ
    tent    テントマップ f(x) = 2x (0 ≦ x < 1/2),  2 - 2x (1/2 ≦ x ≦ 1),  0 (それ以外)
    square  矩形波       f(x) = 1 (0 ≦ x < 1),  -1 (1 ≦ x < 2),  f(x + 2) = f(x)(周期 2)
    saw     ノコギリ波   f(x) = x (0 ≦ x < 1),  f(x + 1) = f(x)(周期 1)
    vee     f(x) = |x| (-1 ≦ x < 1),  f(x + 2) = f(x)(周期 2 の折れ線。x = 0 で谷)
    cap     f(x) = 1 - |x| (-1 ≦ x < 1),  f(x + 2) = f(x)(周期 2 の折れ線。x = 0 で山)
      (-1 < x < 1 だけでは x = ±1, ±3, … の値が決まらないので,-1 ≦ x < 1 で定める)
テントマップには y = f(f(x)) の問題(式で表す・方程式を解く)も加える。

式の仕様(dict)  {"fam": "trig"/"tent"/"square"/"saw"/"vee"/"cap", "fn": "sin"/"cos"/"f", "pat": 1〜6, "A", "a", "b", "L"}
    y = L · ( f(A(x - a)) + b )。trig の a は π の何倍か。pat はその式の「見た目」(どの項を書くか)。
"""
import math
from fractions import Fraction as F

from .ex_core import Problem, ProblemType, Retry, fill_choices
from .radicals import pi_tex, tx
from .trig_common import fspec

TENT_DEF = (r"関数 $f(x)$ を $f(x) = \begin{cases} 2x & \left(0 \leqq x < \dfrac{1}{2}\right) \\ "
            r"2 - 2x & \left(\dfrac{1}{2} \leqq x \leqq 1\right) \\ 0 & (\text{それ以外}) \end{cases}$ とする．")
SQUARE_DEF = (r"関数 $f(x)$ を $f(x) = \begin{cases} 1 & (0 \leqq x < 1) \\ -1 & (1 \leqq x < 2) \end{cases}$，"
              r"$f(x + 2) = f(x)$ で定める(周期 $2$ の矩形波)．")
SAW_DEF = r"関数 $f(x)$ を $f(x) = x \ (0 \leqq x < 1)$，$f(x + 1) = f(x)$ で定める(周期 $1$ のノコギリ波)．"
VEE_DEF = r"関数 $f(x)$ を $f(x) = |x| \ (-1 \leqq x < 1)$，$f(x + 2) = f(x)$ で定める(周期 $2$)．"
CAP_DEF = r"関数 $f(x)$ を $f(x) = 1 - |x| \ (-1 \leqq x < 1)$，$f(x + 2) = f(x)$ で定める(周期 $2$)．"
# 大問の問題文。小問の「次のグラフを表す関数を…選べ」と重ならないようにする。
# 同じ種類の関数の型どうしは同じ問題文なので,1つの大問にまとめると f の定義が1回だけ出る
TRIG_INTRO = "次の問いに答えよ．"
TENT_INTRO = TENT_DEF + "次の問いに答えよ．"
FF_INTRO = TENT_INTRO
UNIT = "三角関数のグラフ・グラフの拡大と縮小"

PAT_NAME = {1: "y = f(x - a)", 2: "y = f(x) + b", 3: "y = f(A(x - a))", 4: "y = f(Ax) + b",
            5: "y = f(x - a) + b", 6: "y = f(A(x - a)) + b", 7: "y = L × (1〜6)"}
HAS_A = {3, 4, 6}
HAS_SHIFT = {1, 3, 5, 6}
HAS_B = {2, 4, 5, 6}

# 数値の候補(基礎学力に合わせて,読み取りやすい値だけ)
TRIG_A = [F(2), F(3), F(1, 2)]
TRIG_SHIFT = [F(1, 6), F(1, 4), F(1, 3), F(1, 2), F(-1, 6), F(-1, 4), F(-1, 3), F(-1, 2)]
B_VALUES = [F(1), F(2), F(-1), F(-2)]
L_VALUES = [F(2), F(3), F(1, 2), F(-1), F(-2)]

# sin・cos 以外の関数の種類。
#   shift:x 軸方向の平行移動の量,shift_A:A があるとき(図に収まる量),spare:誤答が足りないときのずらし幅
#   period:周期(None は周期関数でない),line:「L 倍で y = Lb に移る線」の呼び方,width:A で変わる長さの呼び方
FAMILY = {
    "tent": dict(label="テントマップ", prefix="t1_tent", define=TENT_DEF,
                 A=[F(2), F(1, 2)], shift=[F(1), F(-1), F(1, 2), F(-1, 2), F(2), F(-2)],
                 shift_A=[F(1), F(-1), F(1, 2), F(-1, 2)], spare=[F(1, 2), F(-1, 2)], period=None,
                 line="三角形以外の部分", width="三角形の幅", width0=F(1),
                 hints=[r"$y = f(x)$ のグラフは $0 \leqq x \leqq 1$ で高さ $1$ の三角形，それ以外は $y = 0$．",
                        r"三角形の左端・頂点・右端の $x$ 座標と，三角形以外の部分の高さを読み取る．",
                        r"$y = f(A(x - a))$ の三角形は $x = a$ から幅 $\dfrac{1}{A}$．"]),
    "square": dict(label="矩形波", prefix="t1_sq", define=SQUARE_DEF,
                   A=[F(2), F(1, 2)], shift=[F(1, 2), F(-1, 2), F(1, 4), F(-1, 4)],
                   shift_A=[F(1, 2), F(-1, 2), F(1, 4), F(-1, 4)], spare=[F(1, 4), F(-1, 4)], period=F(2),
                   line="中心の線", width="周期", width0=F(2),
                   B=[F(2), F(-2), F(3), F(-3)],   # b = ±1 だと片方の値が 0 になり,x 軸と重なって読めない
                   hints=[r"$y = f(x)$ は $0 \leqq x < 1$ で $1$，$1 \leqq x < 2$ で $-1$ をくり返す(周期 $2$)．",
                          r"高い値・低い値から中心の線と $L$ を，高い値に上がる $x$ 座標から平行移動を読み取る．",
                          r"$y = f(Ax)$ の周期は $\dfrac{2}{A}$．"]),
    "saw": dict(label="ノコギリ波", prefix="t1_saw", define=SAW_DEF,
                A=[F(2), F(1, 2)], shift=[F(1, 4), F(-1, 4), F(1, 3), F(-1, 3)],
                shift_A=[F(1, 4), F(-1, 4), F(1, 3), F(-1, 3)], spare=[F(1, 6), F(-1, 6)], period=F(1),
                line="各区間の始まりの値", width="周期", width0=F(1),
                hints=[r"$y = f(x)$ は $0 \leqq x < 1$ で $y = x$ をくり返す(周期 $1$)．",
                       r"各区間の始まり(●)の $x$ 座標と $y$ 座標，傾き,周期を読み取る．",
                       r"$y = f(Ax)$ の周期は $\dfrac{1}{A}$．"]),
    "vee": dict(label="周期関数 |x|", prefix="t1_vee", define=VEE_DEF,
                A=[F(2), F(1, 2)], shift=[F(1, 2), F(-1, 2), F(1, 3), F(-1, 3)],
                shift_A=[F(1, 2), F(-1, 2), F(1, 4), F(-1, 4)], spare=[F(1, 4), F(-1, 4)], period=F(2),
                line="谷の高さ", width="周期", width0=F(2), continuous=True,
                hints=[r"$y = f(x)$ は谷 $(0, 0)$・山 $(1, 1)$ をくり返す折れ線(周期 $2$)．",
                       r"山と谷の $y$ 座標から $L$ と $b$ を，谷の $x$ 座標から平行移動を読み取る．",
                       r"$y = f(Ax)$ の周期は $\dfrac{2}{A}$．"]),
    "cap": dict(label="周期関数 1-|x|", prefix="t1_cap", define=CAP_DEF,
                A=[F(2), F(1, 2)], shift=[F(1, 2), F(-1, 2), F(1, 3), F(-1, 3)],
                shift_A=[F(1, 2), F(-1, 2), F(1, 4), F(-1, 4)], spare=[F(1, 4), F(-1, 4)], period=F(2),
                line="谷の高さ", width="周期", width0=F(2), continuous=True,
                hints=[r"$y = f(x)$ は山 $(0, 1)$・谷 $(1, 0)$ をくり返す折れ線(周期 $2$)．",
                       r"山と谷の $y$ 座標から $L$ と $b$ を，山の $x$ 座標から平行移動を読み取る．",
                       r"$y = f(Ax)$ の周期は $\dfrac{2}{A}$．"]),
}


def intro_of(fam):
    return TRIG_INTRO if fam == "trig" else FAMILY[fam]["define"] + "次の問いに答えよ．"


def spec(fam, fn, pat, A=1, a=0, b=0, L=1):
    return {"fam": fam, "fn": fn, "pat": pat, "A": F(A), "a": F(a), "b": F(b), "L": F(L)}


# ------------------------------------------------------------
# 値・同じグラフかどうか
# ------------------------------------------------------------
def tent(u):
    if 0 <= u < 0.5:
        return 2 * u
    if 0.5 <= u <= 1:
        return 2 - 2 * u
    return 0.0


def tent_n(u, n=1):
    for _ in range(n):
        u = tent(u)
    return u


def base_value(fam, u):
    """もとの y = f(u)(sin・cos 以外)"""
    if fam == "tent":
        return tent(u)
    if fam == "square":
        return 1.0 if (u % 2) < 1 else -1.0
    if fam in ("vee", "cap"):
        v = abs((u + 1) % 2 - 1)                    # -1 ≦ x < 1 の |x| を周期 2 でくり返す
        return v if fam == "vee" else 1 - v
    return u % 1                                    # saw


def evaluate(s, x):
    A, a, b, L = (float(s[k]) for k in "AabL")
    if s["fam"] == "trig":
        inner = (math.sin if s["fn"] == "sin" else math.cos)(A * (x - a * math.pi))
    else:
        inner = base_value(s["fam"], A * (x - a))
    return L * (inner + b)


def same(s1, s2):
    if s1["fam"] == "trig":
        xs = [-2 * math.pi + 0.0731 * i for i in range(260)]
    else:
        xs = [-4 + 0.01 * i + 0.003 for i in range(900)]       # 折れ目・とびの位置(分母の小さい分数)をさける
    return all(abs(evaluate(s1, x) - evaluate(s2, x)) < 1e-6 for x in xs)


# ------------------------------------------------------------
# 式の LaTeX
# ------------------------------------------------------------
def _coef_frac(A):
    """A(x - a) の A の部分"""
    if A == 1:
        return ""
    if A.denominator == 1:
        return str(A)
    return rf"\frac{{{A.numerator}}}{{{A.denominator}}}"


def _shift_tex(s):
    """x - a(θ - aπ)の部分。a が負なら + にする"""
    var = r"\theta" if s["fam"] == "trig" else "x"
    a = s["a"]
    amt = pi_tex(abs(a)) if s["fam"] == "trig" else tx(abs(a))
    return rf"{var} {'-' if a > 0 else '+'} {amt}"


def _arg_tex(s):
    """f の引数(かっこを含む)"""
    var = r"\theta" if s["fam"] == "trig" else "x"
    A, a, pat = s["A"], s["a"], s["pat"]
    trig = s["fam"] == "trig"
    if pat in HAS_SHIFT and a != 0:
        inner = rf"\left({_shift_tex(s)}\right)"
        if A == 1:
            return inner if trig else inner
        body = f"{_coef_frac(A)}{inner}"
        return f" {body}" if trig else rf"\left({body}\right)"
    # 平行移動なし:f(Ax)
    if A == 1:
        return f" {var}" if trig else f"({var})"
    if A.denominator == 1:
        body = f"{A}{var}"
    elif A.numerator == 1:
        body = rf"\frac{{{var}}}{{{A.denominator}}}"
    else:
        body = rf"\frac{{{A.numerator}{var}}}{{{A.denominator}}}"
    return f" {body}" if trig else rf"\left({body}\right)"


def _inner_tex(s):
    """f(A(x - a)) + b(L をかける前)"""
    f = rf"\{s['fn']}" if s["fam"] == "trig" else "f"
    out = f + _arg_tex(s)
    b = s["b"]
    if s["pat"] in HAS_B and b != 0:
        out += f" {'+' if b > 0 else '-'} {tx(abs(b))}"
    return out


def formula_tex(s):
    """y = … の LaTeX。L ≠ 1 のときはパターン7の形 L(…) / L{…} で書く"""
    inner = _inner_tex(s)
    L = s["L"]
    if L == 1:
        return f"y = {inner}"
    if L == -1:
        lc = "-"
    elif L.denominator == 1:
        lc = str(L)
    else:
        lc = (r"-" if L < 0 else "") + rf"\frac{{{abs(L.numerator)}}}{{{L.denominator}}}"
    has_b = s["pat"] in HAS_B and s["b"] != 0
    if has_b:
        return rf"y = {lc}\left\{{ {inner} \right\}}"
    if s["fam"] == "trig":
        return f"y = {lc}{inner}"
    return f"y = {lc}{inner}"


# ------------------------------------------------------------
# 図
# ------------------------------------------------------------
ANSWER_FIG_WIDTH = 6.4     # 解答の図(解説の右に置く)の幅 cm


def figure(s, base=False):
    """base=True は解答用:もとの y = f(x) を破線で重ね,解説の右に収まる幅にする"""
    if s["fam"] == "trig":
        g = fspec(s["fn"], s["L"], s["A"], s["a"], s["L"] * s["b"])
        if base:
            g["base"] = fspec(s["fn"])
    elif s["fam"] == "tent":
        g = {"kind": "tent", "A": s["A"], "a": s["a"], "b": s["b"], "L": s["L"], "comp": 1, "base": base}
    else:
        g = {"kind": "periodic", "fam": s["fam"], "A": s["A"], "a": s["a"], "b": s["b"], "L": s["L"], "base": base}
    if base:
        g["width"] = ANSWER_FIG_WIDTH
    return g


# ------------------------------------------------------------
# 解説(グラフの読み方 → 移し方の順序)
# ------------------------------------------------------------
def _num(s, v):
    return pi_tex(v) if s["fam"] == "trig" else tx(v)


def read_graph(s):
    """グラフから何を読むか"""
    fam, A, a, b, L = s["fam"], s["A"], s["a"], s["b"], s["L"]
    mid = L * b
    if fam == "trig":
        return (rf"最大値 ${tx(mid + abs(L))}$，最小値 ${tx(mid - abs(L))}$ から，"
                rf"グラフは直線 $y = {tx(mid)}$ を中心に振れ，振幅は ${tx(abs(L))}$．"
                rf"周期は ${pi_tex(F(2) / A)}$" + (rf" であるから $A = {tx(A)}$．" if A != 1 else "．"))
    if fam == "tent":
        left, top_x, right = a, a + 1 / (2 * A), a + 1 / A
        return (rf"三角形の部分は $x = {tx(left)}$ から $x = {tx(right)}$ まで(幅 ${tx(1 / A)}$)で，"
                rf"頂点は $x = {tx(top_x)}$ にある．"
                rf"それ以外の部分は直線 $y = {tx(mid)}$ 上にあり，頂点の $y$ 座標は ${tx(mid + L)}$ である．")
    if fam == "square":
        hi, lo = L * (1 + b), L * (-1 + b)
        return (rf"$y = {tx(hi)}$ と $y = {tx(lo)}$ を長さ ${tx(1 / A)}$ ずつ交互にとる(周期 ${tx(2 / A)}$)．"
                rf"中心の線は $y = {tx(mid)}$ で，$x = {tx(a)}$ で $y = {tx(hi)}$ に変わる．")
    if fam in ("vee", "cap"):
        v0, v1 = (L * b, L * (1 + b)) if fam == "vee" else (L * (1 + b), L * b)
        kind0 = "谷" if v0 < v1 else "山"
        return (rf"グラフは $y = {tx(min(v0, v1))}$ と $y = {tx(max(v0, v1))}$ の間を折れ線で上下する(周期 ${tx(2 / A)}$)．"
                rf"$x = {tx(a)}$ に{kind0} $({tx(a)},\ {tx(v0)})$ があり，となりの{'山' if kind0 == '谷' else '谷'}まで $x$ 方向に ${tx(1 / A)}$．")
    slope = L * A
    return (rf"$x = {tx(a)}$ で $y = {tx(mid)}$(●)から始まり，傾き ${tx(slope)}$ の直線で "
            rf"$y = {tx(L * (1 + b))}$ の手前(○)まで進んで，$y = {tx(mid)}$ にもどる．周期は ${tx(1 / A)}$．")


def steps(s):
    """y = f(x) から順に移す手順(パターンの意味)"""
    fam, A, a, b, L, pat = s["fam"], s["A"], s["a"], s["b"], s["L"], s["pat"]
    var = r"\theta" if fam == "trig" else "x"
    f = rf"\{s['fn']}" if fam == "trig" else "f"
    base = f"y = {f} {var}" if fam == "trig" else "y = f(x)"
    out = []
    cur = dict(s, pat=1, A=F(1), a=F(0), b=F(0), L=F(1))
    if pat in HAS_A:
        nxt = dict(cur, pat=4, A=A)
        msg = (rf"$ {formula_tex(nxt)} $ は $ {base} $ のグラフを ${var}$ 軸方向に ${tx(1 / A)}$ 倍に"
               + ("拡大" if A < 1 else "縮小") + "したもの")
        if fam == "trig":
            msg += rf"(周期 ${pi_tex(F(2) / A)}$)"
        else:
            fm = FAMILY[fam]
            msg += rf"({fm['width']}が ${tx(fm['width0'] / A)}$)"
        out.append(msg + "．")
        cur = nxt
    if pat in HAS_SHIFT and a != 0:
        nxt = dict(cur, pat=3 if pat in HAS_A else 1, a=a)
        out.append(rf"${var}$ を $ {_shift_tex(s)} $ におきかえた $ {formula_tex(nxt)} $ は，"
                   rf"$ {formula_tex(cur)} $ のグラフを ${var}$ 軸方向に ${_num(s, a)}$ だけ平行移動したもの．")
        if pat in HAS_A:
            Aa = _num(s, abs(A * a))
            Ax = f"{A}{var}" if A.denominator == 1 else rf"\frac{{{var}}}{{{A.denominator}}}"
            out.append(rf"(かっこを外すと ${Ax} {'-' if A * a > 0 else '+'} {Aa}$ となるが，"
                       rf"移す量は ${Aa}$ ではなく ${_num(s, a)}$．${var}$ の係数 ${tx(A)}$ をくくり出した形で読む．)")
        if fam in FAMILY and FAMILY[fam]["period"]:
            P = FAMILY[fam]["period"] / A
            out.append(rf"(周期 ${tx(P)}$ の関数なので，${tx(P)}$ の整数倍だけずらしても同じグラフになる．"
                       rf"選択肢の中から，グラフと同じものを選ぶ．)")
        cur = nxt
    if pat in HAS_B and b != 0:
        nxt = dict(s, L=F(1))
        out.append(rf"$ {formula_tex(nxt)} $ は，さらに $y$ 軸方向に ${tx(b)}$ だけ平行移動したもの．")
        cur = nxt
    if L != 1:
        msg = rf"全体を ${tx(L)}$ 倍した $ {formula_tex(s)} $ は，$y$ 軸方向に ${tx(L)}$ 倍したもの"
        if L < 0:
            msg += f"(負の数倍なので ${var}$ 軸に関して上下が逆になる)"
        msg += "．"
        if pat in HAS_B and b != 0:
            line = "中心の線" if fam == "trig" else FAMILY[fam]["line"]
            msg += rf"{line} $y = {tx(b)}$ も $y = {tx(L * b)}$ に移ることに注意．"
        out.append(msg)
    return out


# ------------------------------------------------------------
# 誤答
# ------------------------------------------------------------
def wrong_candidates(s):
    """よくある誤り(式の見た目は同じパターン)と,その指摘"""
    fam, A, a, b, L, pat = s["fam"], s["A"], s["a"], s["b"], s["L"], s["pat"]
    var = r"\theta" if fam == "trig" else "x"
    fm = FAMILY.get(fam)
    line = "グラフの中心の線" if fam == "trig" else fm["line"]
    out = []
    if pat in HAS_SHIFT and a != 0:
        out.append((dict(s, a=-a), rf"${var}$ 軸方向に ${_num(s, a)}$ 移すと，式では ${var}$ を "
                                   rf"$ {_shift_tex(s)} $ におきかえる(符号が逆になる)．"))
        if pat in HAS_A:
            out.append((dict(s, a=a * A), rf"かっこの中の ${var}$ の係数をくくり出して，平行移動の量を読もう．"))
            out.append((dict(s, a=a / A), rf"かっこの中の ${var}$ の係数をくくり出して，平行移動の量を読もう．"))
    if pat in HAS_B and b != 0:
        out.append((dict(s, b=-b), r"$y$ 軸方向の平行移動の向き(符号)を確かめよう．"))
    if pat in HAS_A:
        out.append((dict(s, A=1 / A), (r"周期を確かめよう．$y = \sin A\theta$ の周期は $\dfrac{2\pi}{A}$ である．"
                                        if fam == "trig" else
                                        rf"$y = f(Ax)$ の{fm['width']}は $\dfrac{{{tx(fm['width0'])}}}{{A}}$ である．")))
    if L != 1:
        if abs(L) != 1:
            out.append((dict(s, L=1 / L), r"$y$ 軸方向に何倍したか,グラフの高さから読み取ろう．"))
        out.append((dict(s, L=-L), "上下の向きを確かめよう．"))
        if pat in HAS_B and b != 0 and L * b != b:
            out.append((dict(s, b=L * b), rf"{line} $y = {tx(L * b)}$ は,$b$ を $L$ 倍した値である．"))
    if fam == "trig":
        other = "cos" if s["fn"] == "sin" else "sin"
        out.append((dict(s, fn=other), r"$\theta = 0$ のときの値や山・谷の位置から，sin か cos かを確かめよう．"))
    else:
        # x 軸方向と y 軸方向の平行移動の取り違え(sin・cos の入れかえの代わり)
        if pat == 1:
            out.append((dict(s, pat=2, a=F(0), b=a), r"$f(x - a)$ は $x$ 軸方向，$f(x) + b$ は $y$ 軸方向の平行移動．"))
        if pat == 2:
            out.append((dict(s, pat=1, a=b, b=F(0)), r"$f(x) + b$ は $y$ 軸方向，$f(x - a)$ は $x$ 軸方向の平行移動．"))
    # 足りないときの予備
    if pat in HAS_SHIFT and a != 0:
        out.append((dict(s, a=2 * a), rf"${var}$ 軸方向の平行移動の量を確かめよう．"))
    if pat in HAS_B and b != 0:
        out.append((dict(s, b=b + (1 if b > 0 else -1)), r"$y$ 軸方向の平行移動の量を確かめよう．"))
    if pat in HAS_A:
        out.append((dict(s, A=2 * A), r"周期を確かめよう．" if fam == "trig" else rf"{fm['width']}を確かめよう．"))
    if fm and pat in HAS_SHIFT and a != 0:
        for d in fm["spare"]:
            if a + d != 0:
                out.append((dict(s, a=a + d), rf"グラフの始まりの $x$ 座標を読み取ろう．"))
    if pat in HAS_B and b != 0:
        out.append((dict(s, b=2 * b), rf"{line}の高さを読み取ろう．"))
    if fm and pat in (1, 2):
        # 周期関数で平行移動だけのときは,同じグラフになる誤答が多いので L = -1 も候補にする
        out.append((dict(s, pat=pat, L=F(-1)) if pat != 2 else dict(s, b=-b, L=F(-1)), "上下の向きを確かめよう．"))
    return out


def transform_problem(rng, s, title, level):
    pool, seen = [], []
    for w, why in wrong_candidates(s):
        if same(w, s) or any(same(w, t) for t in seen) or formula_tex(w) == formula_tex(s):
            continue
        seen.append(w)
        pool.append((formula_tex(w), why))
    if len(pool) < 3:
        raise Retry
    # 指摘の種類が偏らないように,先頭(典型的な誤り)を優先しつつ混ぜる
    head, tail = pool[:4], pool[4:]
    wrongs = rng.sample(head, min(3, len(head)))
    if len(wrongs) < 3:
        wrongs += rng.sample(tail, 3 - len(wrongs))
    fam = s["fam"]
    sol = [read_graph(s), *steps(s), rf"よって $ {formula_tex(s)} $．"]
    hints = ([r"最大値・最小値から振幅と中心の線を，山から次の山までの長さから周期を読み取る．",
              r"$y = f(A(\theta - a))$ は $y = f(A\theta)$ を $\theta$ 軸方向に $a$ だけ平行移動したもの．",
              r"全体を $L$ 倍すると，中心の線 $y = b$ も $y = Lb$ に移る．"]
             if fam == "trig" else FAMILY[fam]["hints"])
    stmt = ("" if fam == "trig" else FAMILY[fam]["define"]) + "次のグラフを表す関数を選べ．"
    return Problem(title, level, stmt, fill_choices(formula_tex(s), wrongs, [], rng),
                   hints=hints, solution=sol, meta={"spec": s},
                   exam_short="次のグラフを表す関数を，(ア)〜(エ)から1つ選べ．", exam_choices=True,
                   figure=figure(s), answer_figure=figure(s, base=True))


# ------------------------------------------------------------
# パターンごとの生成
# ------------------------------------------------------------
def _params(rng, fam, pat):
    if fam == "trig":
        A_list, sh, sh_A = TRIG_A, TRIG_SHIFT, TRIG_SHIFT
    else:
        fm = FAMILY[fam]
        A_list, sh, sh_A = fm["A"], fm["shift"], fm["shift_A"]
    A = rng.choice(A_list) if pat in HAS_A else F(1)
    a = rng.choice(sh_A if pat in HAS_A else sh) if pat in HAS_SHIFT else F(0)
    b = rng.choice(B_VALUES if fam == "trig" else FAMILY[fam].get("B", B_VALUES)) if pat in HAS_B else F(0)
    return A, a, b


def fam_label(fam):
    return "sin・cos" if fam == "trig" else FAMILY[fam]["label"]


def make_gen(fam, pat):
    def gen(rng):
        fn = rng.choice(["sin", "cos"]) if fam == "trig" else "f"
        p = rng.randint(1, 6) if pat == 7 else pat
        A, a, b = _params(rng, fam, p)
        L = rng.choice(L_VALUES) if pat == 7 else F(1)
        s = spec(fam, fn, p, A, a, b, L)
        return transform_problem(rng, s, f"{fam_label(fam)}:{PAT_NAME[pat]}", "標準" if pat in (6, 7) else "基本")
    return gen


# ------------------------------------------------------------
# テントマップ:y = f(f(x))
# ------------------------------------------------------------
FF_PIECES = [("4x", F(0), F(1, 4), False), ("2 - 4x", F(1, 4), F(1, 2), False),
             ("4x - 2", F(1, 2), F(3, 4), False), ("4 - 4x", F(3, 4), F(1), True)]


def cases_tex(pieces):
    rows = []
    for e, lo, hi, closed in pieces:
        op = r"\leqq" if closed else "<"
        rows.append(rf"{e} & \left({tx(lo)} \leqq x {op} {tx(hi)}\right)")
    return r"\begin{cases} " + r" \\ ".join(rows) + r" \end{cases}"


def g_tent_ff(rng):
    mode = rng.choice(["expr", "expr", "solve"])
    fig = {"kind": "tent", "A": F(1), "a": F(0), "b": F(0), "L": F(1), "comp": 2, "base": True,
           "width": ANSWER_FIG_WIDTH}
    expl = [r"$0 \leqq x < \dfrac{1}{2}$ のとき $f(x) = 2x$．"
            r"$0 \leqq 2x < \dfrac{1}{2}$,つまり $0 \leqq x < \dfrac{1}{4}$ なら $f(f(x)) = 2 \cdot 2x = 4x$，"
            r"$\dfrac{1}{2} \leqq 2x < 1$,つまり $\dfrac{1}{4} \leqq x < \dfrac{1}{2}$ なら $f(f(x)) = 2 - 2 \cdot 2x = 2 - 4x$．",
            r"$\dfrac{1}{2} \leqq x \leqq 1$ のとき $f(x) = 2 - 2x$．"
            r"$2 - 2x$ が $\dfrac{1}{2}$ 以上(つまり $x \leqq \dfrac{3}{4}$)なら $f(f(x)) = 2 - 2(2 - 2x) = 4x - 2$，"
            r"$2 - 2x < \dfrac{1}{2}$(つまり $x > \dfrac{3}{4}$)なら $f(f(x)) = 2(2 - 2x) = 4 - 4x$．",
            r"グラフは高さ $1$ の三角形が2つ並んだ形(もとの $y = f(x)$ の三角形を横に $\dfrac{1}{2}$ 倍して2つ並べた形)になる．"]
    hints = [r"まず $f(x)$ の場合分け($x < \dfrac{1}{2}$ か $x \geqq \dfrac{1}{2}$ か)をする．",
             r"次に $f(x)$ の値が $\dfrac{1}{2}$ より小さいか大きいかで，もう一度場合分けする．"]
    if mode == "expr":
        ans = cases_tex(FF_PIECES)
        w1 = [("4x", F(0), F(1, 2), False), ("4 - 4x", F(1, 2), F(1), True)]
        w2 = [("2x", F(0), F(1, 4), False), ("1 - 2x", F(1, 4), F(1, 2), False),
              ("2x - 1", F(1, 2), F(3, 4), False), ("2 - 2x", F(3, 4), F(1), True)]
        w3 = [("4x", F(0), F(1, 4), False), ("2 - 4x", F(1, 4), F(1, 2), False),
              ("4 - 4x", F(1, 2), F(3, 4), False), ("4x - 2", F(3, 4), F(1), True)]
        wrongs = [(cases_tex(w1), r"$f(x)$ の値が $\dfrac{1}{2}$ をこえるかどうかで，さらに場合分けが必要．"),
                  (cases_tex(w2), r"$f(f(x))$ は $f$ を2回使う．$f(2x) = 2 \cdot 2x$ のように傾きは $4$ になる．"),
                  (cases_tex(w3), r"$\dfrac{1}{2} \leqq x \leqq 1$ では $f(x) = 2 - 2x$ は減っていく．"
                                  r"$x$ が $\dfrac{3}{4}$ より小さいほうが $f(x) \geqq \dfrac{1}{2}$ である．")]
        stmt = TENT_DEF + r"$0 \leqq x \leqq 1$ における $f(f(x))$ を表す式を選べ．"
        return Problem("テントマップ:y = f(f(x)) の式", "標準", stmt, fill_choices(ans, wrongs, [], rng),
                       hints=hints, solution=expl, meta={"mode": mode},
                       exam_short=r"$0 \leqq x \leqq 1$ の範囲で $f(f(x))$ を $x$ の式で表し，$y = f(f(x))$ のグラフをかけ．",
                       exam_answer=rf"f(f(x)) = {ans}", answer_figure=fig)
    k = rng.choice([F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(2, 5)])
    sols = [k / 4, (2 - k) / 4, (2 + k) / 4, (4 - k) / 4]
    lst = lambda v: r",\ ".join(rf"x = {tx(t)}" for t in v)
    ans = lst(sols)
    wrongs = [(lst([k / 2, 1 - k / 2]), r"それは $f(x) = k$ の解．$f(f(x)) = k$ はグラフの山が2つあるので解は4つ．"),
              (lst([k / 4, (4 - k) / 4]), r"グラフの山は2つある．直線 $y = k$ との交点を数えよう．"),
              (lst([k / 4, (1 - k) / 4, (1 + k) / 4, (2 - k) / 4]), r"各区間の式($4x$,$2 - 4x$,$4x - 2$,$4 - 4x$)$= k$ を解き直そう．")]
    fig2 = dict(fig, hline=k)
    sol = expl[:2] + [r"$y = f(f(x))$ のグラフと直線 " + rf"$y = {tx(k)}$ は4点で交わる．各区間で解くと "
                      rf"$4x = {tx(k)}$,$2 - 4x = {tx(k)}$,$4x - 2 = {tx(k)}$,$4 - 4x = {tx(k)}$ より $ {ans} $．"]
    stmt = TENT_DEF + rf"$0 \leqq x \leqq 1$ で，方程式 $f(f(x)) = {tx(k)}$ の解を選べ．"
    return Problem("テントマップ:f(f(x)) = k", "標準", stmt, fill_choices(ans, wrongs, [], rng),
                   hints=hints + [rf"$y = f(f(x))$ のグラフと直線 $y = {tx(k)}$ の交点を考える．"],
                   solution=sol, meta={"mode": mode, "k": k, "sols": sols},
                   exam_short=rf"$0 \leqq x \leqq 1$ で，方程式 $f(f(x)) = {tx(k)}$ を解け．",
                   exam_answer=ans, answer_figure=fig2)


# ------------------------------------------------------------
# 登録
# ------------------------------------------------------------
def _reg(fam, pat):
    pre = "t1_tr" if fam == "trig" else FAMILY[fam]["prefix"]
    return ProblemType(f"{pre}_p{pat}", f"{fam_label(fam)}のグラフ {pat}. {PAT_NAME[pat]}",
                       "標準" if pat in (6, 7) else "基本", make_gen(fam, pat),
                       intro=intro_of(fam), points=5, height=1 / 2, unit=UNIT)


REGISTRY = ([_reg(fam, p) for fam in ("trig", "tent") for p in range(1, 8)]
            + [ProblemType("t1_tent_ff", "テントマップ y = f(f(x))(式で表す・方程式)", "標準", g_tent_ff,
                           intro=FF_INTRO, points=6, height=1 / 2, unit=UNIT)]
            + [_reg(fam, p) for fam in ("square", "saw", "vee", "cap") for p in range(1, 8)])
