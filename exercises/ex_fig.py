"""図:1つの仕様(dict)から、Web では plotly、LaTeX では TikZ を作る

仕様の種類
  {"kind": "graph", "fn": "sin", "a": 2, "b": 1, "c": 0, "d": 0}
        y = a fn(b(θ - cπ)) + d のグラフ(c は π の何倍か)
  {"kind": "unit_circle", "fn": "sin", "vals": [Rad, ...], "pieces": [...], "var": "\\theta"}
        三角方程式・不等式の解を単位円に描く。pieces は ex_trig1.solve_theta の返り値
        (角は π の何倍か)。● = 含む、○ = 含まない
  {"kind": "sector", "deg": 120, "r_label": "...", "ang_label": "...", "arc_label": "..."}
        扇形
  {"kind": "tent", "A", "a", "b", "L", "comp": 1 or 2, "base": bool, "hline": k or None}
        テントマップ y = L(f^comp(A(x - a)) + b)(comp = 2 は f(f(x)))。base はもとの y = f(x) を破線で重ねる
  {"kind": "periodic", "fam": "square"/"saw"/"vee"/"cap", "A", "a", "b", "L", "base": bool}
        矩形波(周期 2)・ノコギリ波(周期 1)・|x| と 1-|x| の折れ線(周期 2)を移したグラフ。
        矩形波・ノコギリ波は ● = 含む(区間の左端),○ = 含まない(右端)。折れ線は山・谷に小さい点
  {"kind": "eqgraph", "fn", "k", "al", "v", "op", "pieces", "width"}
        三角方程式・不等式 f(kθ - α) op v の解:y = f(kθ - α) と y = v のグラフ(0 ≦ θ < 2π)。
        解は θ 軸上に太線・●(含む)・○(含まない)でかく
  {"kind": "sphere_cut", "R", "h", "rho", "C", "H", "n", "lab": {"R": tex, "h": tex, "r": tex}, "answer": bool}
        球を平面で切った切り口の円。LaTeX は見取り図(実際の R・h・ρ の比で,平面が斜めに見える向きに描く),
        Web は実際の座標の3次元図。answer = True のとき球の中心 C・垂線 CH・直角の印・R・h も描く
  {"kind": "paths", "curves": [{"pts", "color": "blue" | "red" | "gray", "lab"}], "points", "arrows", "hlines", "equal", "ticks", "legend", "caption", "ymin", "ymax"}
        複数の曲線・点・速度の矢印を1つの座標平面にかく(equal = True で縦横の比をそろえる)
  {"kind": "water_plate", "shape": "rect" | "rect_d" | "tri_down" | "tri_up", "w", "H", "d"}  水中に鉛直に立てた板と深さ h の帯
  {"kind": "circ_motion", "r", "arrows": bool}  等速円運動の点 P と角 ωt(arrows で速度・加速度の矢印)
  {"kind": "polygon_circle", "n", "mode": "in" | "out", "r"}  円に内接・外接する正 n 角形と,中心と1辺の二等辺三角形
  {"kind": "curve", "pts": [(x, y), ...], "x": "t", "y": "v", "hlines": [(値, TeX)]}  関数のグラフ(微分方程式の解など)
"""
import math
from fractions import Fraction as F

from .radicals import pi_tex, tx

TRIG_F = {"sin": math.sin, "cos": math.cos, "tan": math.tan}


def plain(tex):
    """plotly の目盛り・注記用に LaTeX を普通の文字にする(streamlit の plotly は数式を描けないため)"""
    import re
    s = str(tex)
    s = re.sub(r"\\sqrt\{([^{}]*)\}", r"√\1", s)
    s = re.sub(r"\\frac\{(\d+)\}\{(\d+)\}\\pi", r"\1π/\2", s)
    for _ in range(3):
        s = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}",
                   lambda m: (f"({m.group(1)})" if any(c in m.group(1) for c in "+- ") else m.group(1)) + "/" + m.group(2), s)
    rep = {r"\pi": "π", r"\theta": "θ", r"\ell": "ℓ", r"^\circ": "°", r"\,\mathrm{cm}": " cm", r"\left": "",
           r"\right": "", "{": "", "}": "", "\\": ""}
    for a, b in rep.items():
        s = s.replace(a, b)
    return s.replace("-", "−")


# ------------------------------------------------------------
# 三角関数のグラフ
# ------------------------------------------------------------
def f_eval(s, x):
    return float(s["a"]) * TRIG_F[s["fn"]](float(s["b"]) * (x - float(s["c"]) * math.pi)) + float(s["d"])


def _graph_keys(s):
    a, b, c, d = F(s["a"]), F(s["b"]), F(s["c"]), s["d"]
    period = F(2) / b
    keys = [c + k * period / 4 for k in range(5)]
    xmin = min(-0.5 * math.pi, float(c) * math.pi) - 0.25
    xmax = max(2 * math.pi, float(c + period) * math.pi) + 0.45
    top, bot = F(d) + abs(a), F(d) - abs(a)
    return keys, xmin, xmax, top, bot


def graph_tikz(s):
    a, b, c, d, fn = F(s["a"]), F(s["b"]), F(s["c"]), s["d"], s["fn"]
    keys, xmin, xmax, top, bot = _graph_keys(s)
    U = s.get("width", 11.0) / (xmax - xmin)
    Y = min(1.3, 2.2 / max(abs(float(top)), abs(float(bot)))) * min(1.0, s.get("width", 11.0) / 9.0)
    ytop, ybot = max(float(top), 0) + 0.5 / Y, min(float(bot), 0) - 0.5 / Y
    hlines = sorted({top, bot} | ({F(d)} if d else set()))
    L = [rf"\begin{{tikzpicture}}[x={U:.4f}cm, y={Y:.4f}cm, >=stealth]"]
    for yv in hlines:
        L.append(rf"\draw[gray, dashed, very thin] ({xmin:.3f},{float(yv):.3f}) -- ({xmax - 0.3:.3f},{float(yv):.3f});")
    for xk in keys:
        xf = float(xk) * math.pi
        yk = f_eval(s, xf)
        if abs(yk - d) > 1e-9:
            L.append(rf"\draw[gray, dashed, very thin] ({xf:.4f},0) -- ({xf:.4f},{yk:.4f});")
    L.append(rf"\draw[->] ({xmin:.3f},0) -- ({xmax:.3f},0) node[right] {{$\theta$}};")
    L.append(rf"\draw[->] (0,{ybot:.3f}) -- (0,{ytop:.3f}) node[above] {{$y$}};")
    if s.get("base"):
        bs = s["base"]
        bexpr = rf"{float(bs['a']):.6f}*{bs['fn']}(deg({float(bs['b']):.6f}*\x))"
        L.append(rf"\draw[gray, dashed, thick, domain={xmin + 0.05:.4f}:{xmax - 0.35:.4f}, samples=200, smooth, variable=\x] "
                 rf"plot (\x, {{{bexpr}}});")
    expr = rf"{float(a):.6f}*{fn}(deg({float(b):.6f}*(\x-({float(c) * math.pi:.6f})))) + ({float(d):.6f})"
    L.append(rf"\draw[very thick, domain={xmin + 0.05:.4f}:{xmax - 0.35:.4f}, samples=300, smooth, variable=\x] "
             rf"plot (\x, {{{expr}}});")
    lab = r"fill=white, inner sep=1pt, font=\scriptsize"
    L.append(rf"\node[below left, {lab}] at (0,0) {{$O$}};")
    for yv in hlines:
        if yv != 0:
            L.append(rf"\node[left, {lab}] at (-0.08,{float(yv):.3f}) {{${tx(yv)}$}};")
    for xk in keys:
        if xk == 0:
            continue
        xf = float(xk) * math.pi
        yk = f_eval(s, xf)
        pos = "above" if yk < -1e-9 else "below"
        L.append(rf"\node[{pos}=2pt, {lab}] at ({xf:.4f},0) {{${pi_tex(xk)}$}};")
        L.append(rf"\fill ({xf:.4f},{yk:.4f}) circle (1.2pt);")
    L.append(r"\end{tikzpicture}")
    return "\n".join(L)


def graph_plotly(s, height=360):
    import plotly.graph_objects as go
    keys, xmin, xmax, top, bot = _graph_keys(s)
    n = 600
    xs = [xmin + (xmax - xmin) * i / n for i in range(n + 1)]
    ys = [f_eval(s, x) for x in xs]
    fig = go.Figure()
    for yv in sorted({top, bot} | ({F(s["d"])} if s["d"] else set())):
        fig.add_hline(y=float(yv), line_dash="dash", line_color="gray", line_width=1)
    if s.get("base"):
        fig.add_trace(go.Scatter(x=xs, y=[f_eval(s["base"], x) for x in xs], mode="lines",
                                 line=dict(width=2, dash="dash", color="gray"), hoverinfo="skip", showlegend=False))
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(width=3), hoverinfo="skip", showlegend=False))
    kx = [float(k) * math.pi for k in keys]
    fig.add_trace(go.Scatter(x=kx, y=[f_eval(s, x) for x in kx], mode="markers", marker=dict(size=7),
                             hoverinfo="skip", showlegend=False))
    ticks = sorted(set(k for k in keys) | {F(0)})
    fig.update_xaxes(tickvals=[float(k) * math.pi for k in ticks],
                     ticktext=[plain(pi_tex(k)) for k in ticks], zeroline=True, zerolinewidth=2,
                     title_text="θ", range=[xmin, xmax])
    yt = sorted({top, bot, F(0)} | ({F(s["d"])} if s["d"] else set()))
    fig.update_yaxes(tickvals=[float(v) for v in yt], ticktext=[plain(tx(v)) for v in yt],
                     zeroline=True, zerolinewidth=2, title_text="y")
    fig.update_layout(height=height, margin=dict(l=40, r=20, t=20, b=40))
    return fig


# ------------------------------------------------------------
# 単位円(三角方程式・不等式の解)
# ------------------------------------------------------------
def _labels_marks(pieces):
    zero_in = any((p[0] == "point" and p[1] == 0) or (p[0] == "interval" and p[1] == 0 and p[2]) for p in pieces)
    marks, labels, arcs = [], set(), []
    for p in pieces:
        if p[0] == "point":
            marks.append((F(p[1]), True))
            labels.add(F(p[1]))
            continue
        _, lo, lc, hi, hc = p
        lo, hi = F(lo), F(hi)
        arcs.append((lo, hi))
        marks.append((lo, lc))
        labels.add(lo)
        if hi % 2 == 0 and hi != lo:        # 1周した位置は始点と同じ
            if not zero_in:
                marks.append((hi, False) if not hc else (hi, True))
                labels.add(hi)
        else:
            marks.append((hi, hc))
            labels.add(hi)
    return marks, labels, arcs


def unit_circle_tikz(spec):
    fn, vals, pieces = spec["fn"], spec["vals"], spec["pieces"]
    R = 1.8
    L = [r"\begin{tikzpicture}[>=stealth, baseline=(current bounding box.center)]"]
    tmax = max([abs(float(v)) for v in vals] + [1]) if fn == "tan" else 1
    ext = max(R + 0.6, tmax * R + 0.5) if fn == "tan" else R + 0.6
    L.append(rf"\draw[->] ({-R - 0.6},0) -- ({R + 0.8},0) node[right] {{\scriptsize $x$}};")
    L.append(rf"\draw[->] (0,{-ext:.3f}) -- (0,{ext:.3f}) node[above] {{\scriptsize $y$}};")
    L.append(rf"\draw (0,0) circle ({R});")
    L.append(r"\node[below left, inner sep=1pt] at (0,0) {\scriptsize $O$};")
    for v in vals:
        vf, vt = float(v), tx(v)
        if fn == "sin":
            L.append(rf"\draw[dashed] ({-R - 0.3},{vf * R:.4f}) -- ({R + 1.0},{vf * R:.4f}) "
                     rf"node[right, inner sep=1pt] {{\scriptsize $y = {vt}$}};")
        elif fn == "cos":
            L.append(rf"\draw[dashed] ({vf * R:.4f},{-R - 0.3}) -- ({vf * R:.4f},{R + 1.0}) "
                     rf"node[above, inner sep=1pt] {{\scriptsize $x = {vt}$}};")
        else:
            k = R / math.sqrt(1 + vf * vf)
            L.append(rf"\draw[dashed] ({-k:.4f},{-k * vf:.4f}) -- ({R},{R * vf:.4f});")
            L.append(rf"\fill ({R},{R * vf:.4f}) circle (1.3pt) node[right, inner sep=2pt] {{\scriptsize ${vt}$}};")
    if fn == "tan":
        L.append(rf"\draw ({R},{-ext + 0.2:.3f}) -- ({R},{ext - 0.2:.3f}) node[above] {{\scriptsize $x = 1$}};")
    marks, labels, arcs = _labels_marks(pieces)
    for lo, hi in arcs:
        L.append(rf"\draw[line width=2.4pt] ({float(lo * 180):.2f}:{R}) "
                 rf"arc[start angle={float(lo * 180):.2f}, end angle={float(hi * 180):.2f}, radius={R}cm];")
    shown = set()
    for a in sorted(labels):
        pos = a % 2
        if pos in shown and a != pos:
            continue
        shown.add(pos)
        deg = float(a * 180)
        L.append(rf"\draw[gray, thin] (0,0) -- ({deg:.2f}:{R});")
        if fn == "tan":
            L.append(rf"\node at ({deg + 14:.2f}:{0.62 * R:.3f}) {{\scriptsize ${pi_tex(a)}$}};")
        else:
            dx, dy = {0: (0, 0.3), 1: (-0.05, 0.3), F(1, 2): (0.35, 0), F(3, 2): (0.4, 0)}.get(pos, (0, 0))
            px = (R + 0.45) * math.cos(math.radians(deg)) + dx
            py = (R + 0.45) * math.sin(math.radians(deg)) + dy
            L.append(rf"\node[fill=white, inner sep=1pt] at ({px:.3f},{py:.3f}) {{\scriptsize ${pi_tex(a)}$}};")
    for a, closed in marks:
        deg = float(a * 180)
        style = r"\fill" if closed else r"\filldraw[fill=white]"
        L.append(rf"{style} ({deg:.2f}:{R}) circle (2.4pt);")
    L.append(r"\end{tikzpicture}")
    return "\n".join(L)


def unit_circle_plotly(spec, height=360):
    import plotly.graph_objects as go
    fn, vals, pieces = spec["fn"], spec["vals"], spec["pieces"]
    fig = go.Figure()
    ts = [2 * math.pi * i / 360 for i in range(361)]
    fig.add_trace(go.Scatter(x=[math.cos(t) for t in ts], y=[math.sin(t) for t in ts], mode="lines",
                             line=dict(color="gray", width=1.5), hoverinfo="skip", showlegend=False))
    for v in vals:
        vf = float(v)
        if fn == "sin":
            fig.add_trace(go.Scatter(x=[-1.4, 1.4], y=[vf, vf], mode="lines", line=dict(dash="dash", color="black"),
                                     name=f"y = {float(v):.3g}", hoverinfo="skip", showlegend=False))
        elif fn == "cos":
            fig.add_trace(go.Scatter(x=[vf, vf], y=[-1.4, 1.4], mode="lines", line=dict(dash="dash", color="black"),
                                     hoverinfo="skip", showlegend=False))
        else:
            k = 1 / math.sqrt(1 + vf * vf)
            fig.add_trace(go.Scatter(x=[-k, 1], y=[-k * vf, vf], mode="lines+markers",
                                     line=dict(dash="dash", color="black"), hoverinfo="skip", showlegend=False))
    if fn == "tan":
        fig.add_trace(go.Scatter(x=[1, 1], y=[-2, 2], mode="lines", line=dict(color="gray"), hoverinfo="skip",
                                 showlegend=False))
    marks, labels, arcs = _labels_marks(pieces)
    for lo, hi in arcs:
        tt = [float(lo) * math.pi + (float(hi) - float(lo)) * math.pi * i / 100 for i in range(101)]
        fig.add_trace(go.Scatter(x=[math.cos(t) for t in tt], y=[math.sin(t) for t in tt], mode="lines",
                                 line=dict(color="#d62728", width=6), hoverinfo="skip", showlegend=False))
    for a, closed in marks:
        t = float(a) * math.pi
        fig.add_trace(go.Scatter(x=[math.cos(t)], y=[math.sin(t)], mode="markers",
                                 marker=dict(size=13, color="#d62728" if closed else "white",
                                             line=dict(color="#d62728", width=2.5)),
                                 hoverinfo="skip", showlegend=False))
    seen = set()
    for a in sorted(labels):
        if a % 2 in seen and a != a % 2:
            continue
        seen.add(a % 2)
        t = float(a) * math.pi
        fig.add_annotation(x=1.28 * math.cos(t), y=1.22 * math.sin(t), text=plain(pi_tex(a)), showarrow=False)
        fig.add_trace(go.Scatter(x=[0, math.cos(t)], y=[0, math.sin(t)], mode="lines",
                                 line=dict(color="lightgray", width=1), hoverinfo="skip", showlegend=False))
    lim = 1.6 if fn != "tan" else max(1.6, max([abs(float(v)) for v in vals] + [1]) + 0.3)
    fig.update_xaxes(range=[-1.6, 1.6], zeroline=True, zerolinewidth=2, scaleanchor="y", scaleratio=1)
    fig.update_yaxes(range=[-lim, lim], zeroline=True, zerolinewidth=2)
    fig.update_layout(height=height, margin=dict(l=20, r=20, t=20, b=20))
    return fig


# ------------------------------------------------------------
# 扇形
# ------------------------------------------------------------
def sector_tikz(spec):
    deg = float(spec["deg"])
    R = 1.8
    L = [r"\begin{tikzpicture}",
         rf"\draw[thick] (0,0) -- ({R},0) arc[start angle=0, end angle={deg:.1f}, radius={R}cm] -- cycle;",
         rf"\draw (0.4,0) arc[start angle=0, end angle={deg:.1f}, radius=0.4cm];"]
    if spec.get("ang_label"):
        L.append(rf"\node at ({deg / 2:.1f}:0.8) {{\scriptsize ${spec['ang_label']}$}};")
    L.append(rf"\node[below] at ({R / 2},0) {{\scriptsize ${spec['r_label']}$}};")
    L.append(r"\fill (0,0) circle (1pt);")
    if spec.get("arc_label"):
        L.append(rf"\node at ({deg / 2:.1f}:{R + 0.5}) {{\scriptsize ${spec['arc_label']}$}};")
    L.append(r"\end{tikzpicture}")
    return "\n".join(L)


def sector_plotly(spec, height=300):
    import plotly.graph_objects as go
    deg = float(spec["deg"])
    ts = [math.radians(deg) * i / 100 for i in range(101)]
    xs = [0] + [math.cos(t) for t in ts] + [0]
    ys = [0] + [math.sin(t) for t in ts] + [0]
    fig = go.Figure(go.Scatter(x=xs, y=ys, fill="toself", mode="lines", line=dict(width=3),
                               hoverinfo="skip", showlegend=False))
    m = math.radians(deg / 2)
    if spec.get("ang_label"):
        fig.add_annotation(x=0.3 * math.cos(m), y=0.3 * math.sin(m), text=plain(spec['ang_label']), showarrow=False)
    if spec.get("arc_label"):
        fig.add_annotation(x=1.2 * math.cos(m), y=1.2 * math.sin(m), text=plain(spec['arc_label']), showarrow=False)
    fig.add_annotation(x=0.5, y=-0.12, text=plain(spec['r_label']), showarrow=False)
    fig.update_xaxes(visible=False, range=[-1.3, 1.4], scaleanchor="y", scaleratio=1)
    fig.update_yaxes(visible=False, range=[-1.3, 1.4])
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10))
    return fig


# ------------------------------------------------------------
# テントマップ y = L(f^comp(A(x - a)) + b)
# ------------------------------------------------------------
def _tent_val(u, comp):
    for _ in range(comp):
        u = 2 * u if 0 <= u < F(1, 2) else (2 - 2 * u if F(1, 2) <= u <= 1 else F(0))
    return u


def tent_points(s):
    """折れ線の頂点(x, y)(Fraction)と表示範囲"""
    A, a, b, L, comp = F(s["A"]), F(s["a"]), F(s["b"]), F(s["L"]), s.get("comp", 1)
    n = 2 ** comp
    us = [F(k, n) for k in range(n + 1)]
    pts = [(a + u / A, L * (_tent_val(u, comp) + b)) for u in us]
    pad = max(F(1, 4), 1 / A / 3)
    xmin = min(F(0), a) - pad
    xmax = max(F(0), a + 1 / A) + pad
    if s.get("base"):
        xmin, xmax = min(xmin, F(-1, 4)), max(xmax, F(5, 4))
    return pts, xmin, xmax, L * b


def tent_tikz(s):
    pts, xmin, xmax, low = tent_points(s)
    ys = [y for _, y in pts] + [F(0), low] + ([F(1)] if s.get("base") else [])
    if s.get("hline") is not None:
        ys.append(F(s["hline"]))
    ymax, ymin = max(ys), min(ys)
    W = s.get("width", 10.0)
    U = (W - 0.8) / (float(xmax - xmin) + 0.4)      # 矢印・x のラベルの分(約 0.8cm)を引いておく
    Y = min(3.0, (3.6 if W >= 9 else 3.0) / float(max(ymax - ymin, F(1, 2))))
    xa, xb = float(xmin) - 0.2, float(xmax) + 0.2
    ya, yb = float(ymin) - 0.5 / Y * 1.2, float(ymax) + 0.5 / Y * 1.2
    L = [rf"\begin{{tikzpicture}}[x={U:.4f}cm, y={Y:.4f}cm, >=stealth]"]
    lab = r"fill=white, inner sep=1pt, font=\scriptsize"
    # 目盛りの補助線(頂点・折れ目)
    for x, y in pts:
        if y != 0:
            L.append(rf"\draw[gray, dashed, very thin] ({float(x):.4f},0) -- ({float(x):.4f},{float(y):.4f});")
    for yv in sorted({y for _, y in pts} - {F(0)}):
        L.append(rf"\draw[gray, dashed, very thin] (0,{float(yv):.4f}) -- ({float(max(x for x, y in pts if y == yv)):.4f},{float(yv):.4f});")
    if s.get("hline") is not None:
        k = float(s["hline"])
        L.append(rf"\draw[thick, dashed] ({xa:.3f},{k:.4f}) -- ({xb - 0.2:.3f},{k:.4f}) node[right, {lab}] {{$y = {tx(F(s['hline']))}$}};")
    L.append(rf"\draw[->] ({xa:.3f},0) -- ({xb:.3f},0) node[right] {{$x$}};")
    L.append(rf"\draw[->] (0,{ya:.3f}) -- (0,{yb:.3f}) node[above] {{$y$}};")
    if s.get("base"):
        L.append(rf"\draw[gray, dashed, thick] ({xa:.3f},0) -- (0,0) -- (0.5,1) -- (1,0) -- ({xb - 0.1:.3f},0);")
    path = [(xa + 0.05, float(low))] + [(float(x), float(y)) for x, y in pts] + [(xb - 0.15, float(low))]
    L.append(r"\draw[very thick] " + " -- ".join(f"({x:.4f},{y:.4f})" for x, y in path) + ";")
    L.append(rf"\node[below left, {lab}] at (0,0) {{$O$}};")
    for x, y in pts:
        if x != 0:
            pos = "above" if y < 0 else "below"
            L.append(rf"\node[{pos}=2pt, {lab}] at ({float(x):.4f},0) {{${tx(x)}$}};")
        L.append(rf"\fill ({float(x):.4f},{float(y):.4f}) circle (1.3pt);")
    for yv in sorted({y for _, y in pts} - {F(0)}):
        L.append(rf"\node[left, {lab}] at (-0.03,{float(yv):.4f}) {{${tx(yv)}$}};")
    L.append(r"\end{tikzpicture}")
    return "\n".join(L)


def tent_plotly(s, height=360):
    import plotly.graph_objects as go
    pts, xmin, xmax, low = tent_points(s)
    xs = [float(xmin)] + [float(x) for x, _ in pts] + [float(xmax)]
    ys = [float(low)] + [float(y) for _, y in pts] + [float(low)]
    fig = go.Figure()
    if s.get("base"):
        fig.add_trace(go.Scatter(x=[float(xmin), 0, 0.5, 1, float(xmax)], y=[0, 0, 1, 0, 0], mode="lines",
                                 line=dict(width=2, dash="dash", color="gray"), hoverinfo="skip", showlegend=False))
    if s.get("hline") is not None:
        fig.add_hline(y=float(s["hline"]), line_dash="dash", line_color="black", line_width=1)
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(width=3), hoverinfo="skip", showlegend=False))
    fig.add_trace(go.Scatter(x=[float(x) for x, _ in pts], y=[float(y) for _, y in pts], mode="markers",
                             marker=dict(size=7), hoverinfo="skip", showlegend=False))
    xt = sorted({x for x, _ in pts} | {F(0)})
    yt = sorted({y for _, y in pts} | {F(0)})
    fig.update_xaxes(tickvals=[float(v) for v in xt], ticktext=[plain(tx(v)) for v in xt], zeroline=True,
                     zerolinewidth=2, title_text="x", range=[float(xmin), float(xmax)])
    fig.update_yaxes(tickvals=[float(v) for v in yt], ticktext=[plain(tx(v)) for v in yt], zeroline=True,
                     zerolinewidth=2, title_text="y")
    fig.update_layout(height=height, margin=dict(l=40, r=20, t=20, b=40))
    return fig


# ------------------------------------------------------------
# 周期関数(矩形波・ノコギリ波) y = L(f(A(x - a)) + b)
# ------------------------------------------------------------
def periodic_window(spec):
    A, a = F(spec["A"]), F(spec["a"])
    P = (F(1) if spec["fam"] == "saw" else F(2)) / A
    xmin = min(F(0), a) - P / 2
    xmax = max(F(0), a) + 2 * P
    if spec.get("base"):
        xmax = max(xmax, F(3, 2) if spec["fam"] == "saw" else F(5, 2))
    return xmin, xmax


def periodic_segments(spec, xmin, xmax, base=False):
    """[(x0, y0, x1, y1)](Fraction)。区間は x0 ≦ x < x1(左端を含み右端を含まない)"""
    fam = spec["fam"]
    A, a, b, L = (F(1), F(0), F(0), F(1)) if base else (F(spec["A"]), F(spec["a"]), F(spec["b"]), F(spec["L"]))
    seg = 1 / A                                     # 矩形波・折れ線は半周期,ノコギリ波は1周期ごとに区切る
    k0 = math.floor((xmin - a) / seg) - 1
    k1 = math.ceil((xmax - a) / seg) + 1
    out = []
    for k in range(k0, k1 + 1):
        x0, x1 = a + k * seg, a + (k + 1) * seg
        if x1 <= xmin or x0 >= xmax:
            continue
        if fam == "square":
            v = L * ((1 if k % 2 == 0 else -1) + b)
            out.append((x0, v, x1, v))
        elif fam in ("vee", "cap"):
            lo_hi = (0, 1) if (k % 2 == 0) == (fam == "vee") else (1, 0)   # x = a で vee は谷,cap は山
            out.append((x0, L * (lo_hi[0] + b), x1, L * (lo_hi[1] + b)))
        else:
            out.append((x0, L * b, x1, L * (1 + b)))
    return out


def _clip(seg, xmin, xmax):
    x0, y0, x1, y1 = seg
    def at(x):
        return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    cx0, cx1 = max(x0, xmin), min(x1, xmax)
    return cx0, at(cx0), cx1, at(cx1), x0 >= xmin, x1 <= xmax


def periodic_tikz(spec):
    xmin, xmax = periodic_window(spec)
    segs = periodic_segments(spec, xmin, xmax)
    ys = [y for g in segs for y in (g[1], g[3])] + [F(0)]
    if spec.get("base"):
        ys += [F(1), F(-1) if spec["fam"] == "square" else F(0)]
    cont = spec["fam"] in ("vee", "cap")            # つながった折れ線(●○ ではなく,山・谷に小さい点)
    ymax, ymin = max(ys), min(ys)
    W = spec.get("width", 10.0)
    U = (W - 0.8) / (float(xmax - xmin) + 0.4)
    Y = min(1.6, (3.6 if W >= 9 else 3.0) / float(max(ymax - ymin, F(1))))
    xa, xb = float(xmin) - 0.15, float(xmax) + 0.15
    ya, yb = float(ymin) - 0.45 / Y, float(ymax) + 0.45 / Y
    lab = r"fill=white, inner sep=1pt, font=\scriptsize"
    L = [rf"\begin{{tikzpicture}}[x={U:.4f}cm, y={Y:.4f}cm, >=stealth]"]
    levels = sorted({y for g in segs for y in (g[1], g[3])} - {F(0)})
    mid = F(spec["L"]) * F(spec["b"])
    if spec["fam"] == "square" and mid != 0:
        levels = sorted(set(levels) | {mid})
    for yv in levels:
        L.append(rf"\draw[gray, dashed, very thin] ({xa:.3f},{float(yv):.4f}) -- ({xb - 0.1:.3f},{float(yv):.4f});")
    ticks = sorted({g[0] for g in segs if xmin < g[0] < xmax} - {F(0)})
    for xk in ticks:
        L.append(rf"\draw[gray, dashed, very thin] ({float(xk):.4f},{ya + 0.1:.3f}) -- ({float(xk):.4f},{yb - 0.1:.3f});")
    L.append(rf"\draw[->] ({xa:.3f},0) -- ({xb:.3f},0) node[right] {{$x$}};")
    L.append(rf"\draw[->] (0,{ya:.3f}) -- (0,{yb:.3f}) node[above] {{$y$}};")
    if spec.get("base"):
        for g in periodic_segments(spec, xmin, xmax, base=True):
            x0, y0, x1, y1, _, _ = _clip(g, xmin, xmax)
            L.append(rf"\draw[gray, dashed, thick] ({float(x0):.4f},{float(y0):.4f}) -- ({float(x1):.4f},{float(y1):.4f});")
    for g in segs:
        x0, y0, x1, y1, show0, show1 = _clip(g, xmin, xmax)
        L.append(rf"\draw[very thick] ({float(x0):.4f},{float(y0):.4f}) -- ({float(x1):.4f},{float(y1):.4f});")
        if cont:
            if show0:
                L.append(rf"\fill ({float(x0):.4f},{float(y0):.4f}) circle (1.2pt);")
            continue
        if show0:
            L.append(rf"\fill ({float(x0):.4f},{float(y0):.4f}) circle (1.6pt);")
        if show1:
            L.append(rf"\filldraw[fill=white] ({float(x1):.4f},{float(y1):.4f}) circle (1.6pt);")
    L.append(rf"\node[below left, {lab}] at (0,0) {{$O$}};")
    # x の目盛りは図の下端に置く(縦の破線があるので対応がわかる。x 軸の近くのグラフの線を隠さない)
    yl = min(float(ymin), 0.0) - 0.1 / Y
    for xk in ticks:
        L.append(rf"\node[below=1pt, {lab}] at ({float(xk):.4f},{yl:.4f}) {{${tx(xk)}$}};")
    for yv in levels:
        L.append(rf"\node[left, {lab}] at (-0.03,{float(yv):.4f}) {{${tx(yv)}$}};")
    L.append(r"\end{tikzpicture}")
    return "\n".join(L)


def periodic_plotly(spec, height=360):
    import plotly.graph_objects as go
    xmin, xmax = periodic_window(spec)
    segs = periodic_segments(spec, xmin, xmax)
    fig = go.Figure()
    if spec.get("base"):
        bx, by = [], []
        for g in periodic_segments(spec, xmin, xmax, base=True):
            x0, y0, x1, y1, _, _ = _clip(g, xmin, xmax)
            bx += [float(x0), float(x1), None]
            by += [float(y0), float(y1), None]
        fig.add_trace(go.Scatter(x=bx, y=by, mode="lines", line=dict(width=2, dash="dash", color="gray"),
                                 hoverinfo="skip", showlegend=False))
    xs, ys, cx, cy, ox, oy = [], [], [], [], [], []
    cont = spec["fam"] in ("vee", "cap")
    for g in segs:
        x0, y0, x1, y1, show0, show1 = _clip(g, xmin, xmax)
        xs += [float(x0), float(x1)] + ([] if cont else [None])
        ys += [float(y0), float(y1)] + ([] if cont else [None])
        if show0:
            cx.append(float(x0)); cy.append(float(y0))
        if show1 and not cont:
            ox.append(float(x1)); oy.append(float(y1))
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(width=3, color="#1f77b4"),
                             hoverinfo="skip", showlegend=False))
    fig.add_trace(go.Scatter(x=cx, y=cy, mode="markers", marker=dict(size=9, color="#1f77b4"),
                             hoverinfo="skip", showlegend=False))
    fig.add_trace(go.Scatter(x=ox, y=oy, mode="markers", marker=dict(size=9, color="white", line=dict(color="#1f77b4", width=2)),
                             hoverinfo="skip", showlegend=False))
    xt = sorted({g[0] for g in segs if xmin < g[0] < xmax} | {F(0)})
    yt = sorted({y for g in segs for y in (g[1], g[3])} | {F(0)})
    fig.update_xaxes(tickvals=[float(v) for v in xt], ticktext=[plain(tx(v)) for v in xt], zeroline=True,
                     zerolinewidth=2, title_text="x", range=[float(xmin), float(xmax)])
    fig.update_yaxes(tickvals=[float(v) for v in yt], ticktext=[plain(tx(v)) for v in yt], zeroline=True,
                     zerolinewidth=2, title_text="y")
    fig.update_layout(height=height, margin=dict(l=40, r=20, t=20, b=40))
    return fig


# ------------------------------------------------------------
# 三角方程式・不等式の解のグラフ y = f(kθ - α) と y = v(0 ≦ θ < 2π)
# ------------------------------------------------------------
TAN_CLIP = 2.4


def _eq_parts(spec):
    """曲線をかく θ の区間(tan は漸近線で切る)と漸近線の θ"""
    fn, k, al = spec["fn"], F(spec["k"]), F(spec["al"])
    if fn != "tan":
        return [(0.0, 2 * math.pi)], []
    poles = []
    n = math.floor(-al - F(1, 2)) - 1
    while True:
        th = (F(1, 2) + n + al) / k              # kθ - α = π/2 + nπ
        if th >= 2:
            break
        if th > 0:
            poles.append(th)
        n += 1
    d = (math.pi / 2 - math.atan(TAN_CLIP)) / float(k)
    edges = [0.0] + [float(p) * math.pi for p in poles] + [2 * math.pi]
    parts = []
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        a2 = a + (d if i > 0 else 0)
        b2 = b - (d if i < len(edges) - 2 else 0)
        # 左端・右端が漸近線でないときも,値が大きすぎるところは切る
        parts.append((a2, b2))
    return parts, poles


def _eq_val(spec, x):
    fn, k, al = spec["fn"], float(spec["k"]), float(spec["al"]) * math.pi
    y = {"sin": math.sin, "cos": math.cos, "tan": math.tan}[fn](k * x - al)
    return max(-TAN_CLIP - 0.3, min(TAN_CLIP + 0.3, y)) if fn == "tan" else y


def _eq_marks(pieces):
    """θ 軸上の点・区間 [(lo, lo閉, hi, hi閉)] と,目盛りに出す角"""
    ivs, ticks = [], set()
    for p in pieces:
        if p[0] == "point":
            ivs.append((p[1], True, p[1], True))
            ticks.add(p[1])
        else:
            _, lo, lc, hi, hc = p
            ivs.append((lo, lc, hi, hc))
            ticks |= {lo, hi}
    return ivs, sorted(ticks)


TICK_ROW_CM = 0.62          # 目盛りの数値の段の間隔(分数1つ分の高さ)
TICK_GAP_CM = 0.62          # 同じ段に並べるときに,となりの数値との間にとる幅


def tick_rows(xs_cm):
    """θ 軸の目盛りの数値をどの段に書くか(0 が θ 軸のすぐ下)。
    左から順に,前の数値と TICK_GAP_CM 以上はなれている段のうち,いちばん上の段に置く"""
    last, rows = [], []
    for x in xs_cm:
        r = 0
        while r < len(last) and x - last[r] < TICK_GAP_CM:
            r += 1
        if r == len(last):
            last.append(x)
        last[r] = x
        rows.append(r)
    return rows


def eqgraph_tikz(spec):
    fn, v, pieces = spec["fn"], spec["v"], spec["pieces"]
    W = spec.get("width", 10.0)
    U = (W - 0.9) / (2 * math.pi + 0.5)
    ymax = TAN_CLIP if fn == "tan" else 1.0
    Y = (1.0 if W < 9 else 1.2) * (1.0 if fn != "tan" else 0.55)
    vf = float(v)
    L = [rf"\begin{{tikzpicture}}[x={U:.4f}cm, y={Y:.4f}cm, >=stealth]"]
    lab = r"fill=white, inner sep=1pt, font=\scriptsize"
    parts, poles = _eq_parts(spec)
    for pth in poles:
        x = float(pth) * math.pi
        L.append(rf"\draw[gray, dashed, very thin] ({x:.4f},{-ymax - 0.3:.3f}) -- ({x:.4f},{ymax + 0.3:.3f});")
    if vf != 0:                                  # y = 0 は θ 軸そのもの
        L.append(rf"\draw[dashed] (-0.2,{vf:.4f}) -- ({2 * math.pi + 0.15:.4f},{vf:.4f}) "
                 rf"node[right, {lab}] {{$y = {v.tex()}$}};")
    L.append(rf"\draw[->] (-0.25,0) -- ({2 * math.pi + 0.45:.4f},0) node[right] {{$\theta$}};")
    L.append(rf"\draw[->] (0,{-ymax - 0.45:.3f}) -- (0,{ymax + 0.5:.3f}) node[above] {{$y$}};")
    L.append(rf"\draw[gray, very thin] ({2 * math.pi:.4f},-0.08) -- ({2 * math.pi:.4f},0.08);")
    two_pi_line = len(L)                            # 2π の段は,ほかの目盛りが決まったあとで決める
    L.append("")
    fexpr = {"sin": "sin", "cos": "cos", "tan": "tan"}[fn]
    k, al = float(spec["k"]), float(spec["al"]) * math.pi
    for a, b in parts:
        L.append(rf"\draw[thick, domain={a:.4f}:{b:.4f}, samples=160, smooth, variable=\x] "
                 rf"plot (\x, {{{fexpr}(deg({k:.6f}*\x - {al:.6f}))}});")
    if fn != "tan":
        for yv in (1, -1):
            L.append(rf"\node[left, {lab}] at (-0.05,{yv}) {{${yv}$}};")
    # 解:θ 軸の上に太線(区間)・点。曲線上にも点
    ivs, ticks = _eq_marks(pieces)
    for lo, lc, hi, hc in ivs:
        xl, xh = float(lo) * math.pi, float(hi) * math.pi
        if hi != lo:
            L.append(rf"\draw[line width=2.2pt] ({xl:.4f},0) -- ({xh:.4f},0);")
        for x, closed in ((xl, lc), (xh, hc)):
            if x >= 2 * math.pi - 1e-9:
                closed = False
            style = r"\fill" if closed else r"\filldraw[fill=white]"
            L.append(rf"{style} ({x:.4f},0) circle (1.7pt);")
    pole_set = set(poles)
    # tan の漸近線の角は図の上に,それ以外(y = v との交点)は図の下に段をずらして書く
    for t in ticks:
        if t in pole_set:
            x = float(t) * math.pi
            L.append(rf"\node[above=1pt, {lab}] at ({x:.4f},{ymax + 0.3:.3f}) {{${pi_tex(t)}$}};")
    shown = [t for t in ticks if t != 0 and t < 2 and t not in pole_set]
    rows_of = tick_rows([float(t) * math.pi * U for t in shown] + [2 * math.pi * U])
    for t in ticks:
        x = float(t) * math.pi
        if 0 < x < 2 * math.pi - 1e-9 and t not in pole_set:
            y = _eq_val(spec, x)
            L.append(rf"\draw[gray, dotted] ({x:.4f},0) -- ({x:.4f},{y:.4f});")
            L.append(rf"\fill ({x:.4f},{y:.4f}) circle (1.3pt);")
        if t in shown:
            # θ 軸のすぐ下に書く。となりの数値と重なるときだけ,下の段にずらす
            dy = -rows_of[shown.index(t)] * TICK_ROW_CM / Y
            L.append(rf"\node[below=1pt, {lab}] at ({x:.4f},{dy:.3f}) {{${pi_tex(t)}$}};")
    L[two_pi_line] = rf"\node[below=2pt, {lab}] at ({2 * math.pi:.4f},{-rows_of[-1] * TICK_ROW_CM / Y:.3f}) {{$2\pi$}};"
    L.append(rf"\node[below left, {lab}] at (0,0) {{$O$}};")
    L.append(r"\end{tikzpicture}")
    return "\n".join(L)


def eqgraph_plotly(spec, height=360):
    import plotly.graph_objects as go
    fn, v, pieces = spec["fn"], spec["v"], spec["pieces"]
    parts, poles = _eq_parts(spec)
    fig = go.Figure()
    for a, b in parts:
        xs = [a + (b - a) * i / 300 for i in range(301)]
        fig.add_trace(go.Scatter(x=xs, y=[_eq_val(spec, x) for x in xs], mode="lines", line=dict(width=3, color="#1f77b4"),
                                 hoverinfo="skip", showlegend=False))
    for pth in poles:
        fig.add_vline(x=float(pth) * math.pi, line_dash="dot", line_color="gray", line_width=1)
    fig.add_hline(y=float(v), line_dash="dash", line_color="black", line_width=1)
    ivs, ticks = _eq_marks(pieces)
    for lo, lc, hi, hc in ivs:
        xl, xh = float(lo) * math.pi, float(hi) * math.pi
        if hi != lo:
            fig.add_trace(go.Scatter(x=[xl, xh], y=[0, 0], mode="lines", line=dict(width=7, color="#d62728"),
                                     hoverinfo="skip", showlegend=False))
        for x, closed in ((xl, lc), (xh, hc)):
            closed = closed and x < 2 * math.pi - 1e-9
            fig.add_trace(go.Scatter(x=[x], y=[0], mode="markers",
                                     marker=dict(size=10, color="#d62728" if closed else "white",
                                                 line=dict(color="#d62728", width=2)),
                                     hoverinfo="skip", showlegend=False))
    tk = sorted(set(ticks) | {F(0), F(2)})
    fig.update_xaxes(tickvals=[float(t) * math.pi for t in tk], ticktext=[plain(pi_tex(t)) for t in tk],
                     zeroline=True, zerolinewidth=2, title_text="θ", range=[-0.3, 2 * math.pi + 0.3])
    fig.update_yaxes(zeroline=True, zerolinewidth=2, title_text="y")
    fig.update_layout(height=height, margin=dict(l=40, r=20, t=20, b=40))
    return fig


# ------------------------------------------------------------
# 2次関数 y = A t^2 + B t + C(t の範囲 tlo ≦ t ≦ thi)。最大・最小の点に印
# ------------------------------------------------------------
def _parab_range(spec):
    lo, hi = float(spec["tlo"]), float(spec["thi"])
    A, B, C = (float(spec[k]) for k in "ABC")
    t0 = -B / (2 * A)
    xa = min(lo, 0.0) - 0.3                       # 破線の延長は少しだけ(図の高さは t の範囲の中で決める)
    xb = max(hi, 0.0) + 0.3
    f = lambda t: A * t * t + B * t + C
    ys = [f(x) for x in (lo, hi)] + ([f(t0)] if lo <= t0 <= hi else []) + [0.0]
    return lo, hi, xa, xb, f, min(ys), max(ys)


def parabola_tikz(spec):
    lo, hi, xa, xb, f, ymin, ymax = _parab_range(spec)
    W = spec.get("width", 5.5)
    U = (W - 0.8) / (xb - xa)
    Y = min(1.4 * U, 3.2 / max(ymax - ymin, 1.0))
    lab = r"fill=white, inner sep=1pt, font=\scriptsize"
    L = [rf"\begin{{tikzpicture}}[x={U:.4f}cm, y={Y:.4f}cm, >=stealth]"]
    L.append(rf"\draw[->] ({xa:.3f},0) -- ({xb + 0.2:.3f},0) node[right] {{$t$}};")
    L.append(rf"\draw[->] (0,{ymin - 0.3:.3f}) -- (0,{ymax + 0.4:.3f}) node[above] {{$y$}};")
    L.append(rf"\begin{{scope}}\clip ({xa:.3f},{ymin - 0.25:.3f}) rectangle ({xb:.3f},{ymax + 0.25:.3f});")
    L.append(rf"\draw[gray, dashed, domain={xa:.3f}:{xb:.3f}, samples=80, smooth, variable=\x] plot (\x, {{{float(spec['A']):.6f}*\x*\x + {float(spec['B']):.6f}*\x + {float(spec['C']):.6f}}});")
    L.append(r"\end{scope}")
    L.append(rf"\draw[very thick, domain={lo:.4f}:{hi:.4f}, samples=60, smooth, variable=\x] plot (\x, {{{float(spec['A']):.6f}*\x*\x + {float(spec['B']):.6f}*\x + {float(spec['C']):.6f}}});")
    for t in sorted({F(spec["tlo"]), F(spec["thi"])}):
        x = float(t)
        L.append(rf"\draw[gray, very thin] ({x:.4f},0) -- ({x:.4f},{f(x):.4f});")
        if t != 0:
            L.append(rf"\node[below=2pt, {lab}] at ({x:.4f},0) {{${tx(t)}$}};")
    for key, word in (("tM", "最大"), ("tm", "最小")):
        x = float(spec[key])
        y = f(x)
        L.append(rf"\fill ({x:.4f},{y:.4f}) circle (1.8pt);")
        L.append(rf"\draw[gray, dotted] (0,{y:.4f}) -- ({x:.4f},{y:.4f});")
        L.append(rf"\node[left, {lab}] at (-0.03,{y:.4f}) {{${tx(F(spec['A']) * F(spec[key]) ** 2 + F(spec['B']) * F(spec[key]) + F(spec['C']))}$}};")
        L.append(rf"\node[{'above' if word == '最大' else 'below'}=2pt, {lab}] at ({x:.4f},{y:.4f}) {{\tiny {word}}};")
    L.append(rf"\node[below left, {lab}] at (0,0) {{$O$}};")
    L.append(r"\end{tikzpicture}")
    return "\n".join(L)


def parabola_plotly(spec, height=320):
    import plotly.graph_objects as go
    lo, hi, xa, xb, f, ymin, ymax = _parab_range(spec)
    fig = go.Figure()
    xs = [xa + (xb - xa) * i / 200 for i in range(201)]
    fig.add_trace(go.Scatter(x=xs, y=[f(x) for x in xs], mode="lines", line=dict(width=1, dash="dash", color="gray"),
                             hoverinfo="skip", showlegend=False))
    xs = [lo + (hi - lo) * i / 100 for i in range(101)]
    fig.add_trace(go.Scatter(x=xs, y=[f(x) for x in xs], mode="lines", line=dict(width=3, color="#1f77b4"),
                             hoverinfo="skip", showlegend=False))
    for key, word in (("tM", "最大"), ("tm", "最小")):
        x = float(spec[key])
        fig.add_trace(go.Scatter(x=[x], y=[f(x)], mode="markers+text", text=[word], textposition="top center",
                                 marker=dict(size=10, color="#d62728"), hoverinfo="skip", showlegend=False))
    fig.update_xaxes(zeroline=True, zerolinewidth=2, title_text="t")
    fig.update_yaxes(zeroline=True, zerolinewidth=2, title_text="y")
    fig.update_layout(height=height, margin=dict(l=40, r=20, t=20, b=40))
    return fig


# ------------------------------------------------------------
# くもの巣図(テントマップの漸化式 x_{n+1} = f(x_n))
# ------------------------------------------------------------
def _tent1(x):
    x = F(x)
    return 2 * x if x < F(1, 2) else 2 - 2 * x


def cobweb_path(spec):
    """[(x, y)]:(x1, 0) → (x1, x2) → (x2, x2) → (x2, x3) → …"""
    if spec.get("x1") is None:
        return [], []
    xs = [F(spec["x1"])]
    for _ in range(spec.get("steps", 4)):
        xs.append(_tent1(xs[-1]))
    path = [(xs[0], F(0))]
    for a, b in zip(xs, xs[1:]):
        path += [(a, b), (b, b)]
    return path, xs


def cobweb_tikz(spec):
    W = spec.get("width", 5.0)
    U = (W - 1.0)
    lab = r"fill=white, inner sep=1pt, font=\scriptsize"
    L = [rf"\begin{{tikzpicture}}[x={U:.4f}cm, y={U:.4f}cm, >=stealth]"]
    L.append(r"\draw[->] (-0.08,0) -- (1.15,0) node[right] {$x$};")
    L.append(r"\draw[->] (0,-0.08) -- (0,1.15) node[above] {$y$};")
    L.append(r"\draw[gray, very thin] (1,0) -- (1,1) -- (0,1);")
    L.append(rf"\draw[dashed] (0,0) -- (1.05,1.05) node[above right, {lab}] {{$y = x$}};")
    if spec.get("comp", 1) == 2:
        L.append(r"\draw[gray, thick] (0,0) -- (0.25,1) -- (0.5,0) -- (0.75,1) -- (1,0);")
        L.append(rf"\node[gray, {lab}] at (0.87,0.95) {{\tiny $y = f(f(x))$}};")
    L.append(r"\draw[very thick] (0,0) -- (0.5,1) -- (1,0);")
    L.append(rf"\node[{lab}] at (0.5,1.09) {{\tiny $y = f(x)$}};")
    path, xs = cobweb_path(spec)
    if path:
        pts = " -- ".join(f"({float(x):.4f},{float(y):.4f})" for x, y in path)
        L.append(rf"\draw[->, thick, red!70!black] {pts};")
        L.append(rf"\fill ({float(xs[0]):.4f},0) circle (1.3pt);")
    ticks = sorted(set(xs) | set(spec.get("marks", [])) | {F(1)})
    for m in spec.get("marks", []):
        L.append(rf"\draw[gray, dotted] ({float(m):.4f},0) -- ({float(m):.4f},{float(m):.4f});")
        L.append(rf"\fill ({float(m):.4f},{float(m):.4f}) circle (1.6pt);")
    for i, t in enumerate(ticks):
        if t == 0:
            continue
        dy = -0.06 - (0.11 if i % 2 else 0)
        L.append(rf"\node[below, {lab}] at ({float(t):.4f},{dy:.3f}) {{${tx(t)}$}};")
    L.append(rf"\node[left, {lab}] at (0,1) {{$1$}};")
    L.append(rf"\node[below left, {lab}] at (0,0) {{$O$}};")
    L.append(r"\end{tikzpicture}")
    return "\n".join(L)


def cobweb_plotly(spec, height=360):
    import plotly.graph_objects as go
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[0, 1.05], y=[0, 1.05], mode="lines", line=dict(dash="dash", color="black", width=1),
                             name="y = x", hoverinfo="skip"))
    if spec.get("comp", 1) == 2:
        fig.add_trace(go.Scatter(x=[0, .25, .5, .75, 1], y=[0, 1, 0, 1, 0], mode="lines", line=dict(color="gray", width=2),
                                 name="y = f(f(x))", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=[0, .5, 1], y=[0, 1, 0], mode="lines", line=dict(color="#1f77b4", width=3),
                             name="y = f(x)", hoverinfo="skip"))
    path, xs = cobweb_path(spec)
    if path:
        fig.add_trace(go.Scatter(x=[float(x) for x, _ in path], y=[float(y) for _, y in path], mode="lines+markers",
                                 line=dict(color="#d62728", width=2), marker=dict(size=5), name="x₁ → x₂ → …",
                                 hoverinfo="skip"))
    for m in spec.get("marks", []):
        fig.add_trace(go.Scatter(x=[float(m)], y=[float(m)], mode="markers", marker=dict(size=10, color="black"),
                                 showlegend=False, hoverinfo="skip"))
    tk = sorted(set(xs) | set(spec.get("marks", [])) | {F(0), F(1)})
    fig.update_xaxes(tickvals=[float(t) for t in tk], ticktext=[plain(tx(t)) for t in tk], range=[-0.05, 1.12],
                     zeroline=True, title_text="x")
    fig.update_yaxes(range=[-0.05, 1.12], zeroline=True, title_text="y", scaleanchor="x")
    fig.update_layout(height=height, margin=dict(l=40, r=20, t=20, b=40))
    return fig


# ------------------------------------------------------------
# 斜方投射・モンキーハンティングの図(数値は書かない:答えにつながるので記号だけ)
# ------------------------------------------------------------
def _proj_curve(spec):
    v0, th = float(spec["v0"]), math.radians(float(spec["th"]))
    g = 9.8
    if spec.get("mode") == "monkey":
        L = float(spec["L"])
        t1 = L / (v0 * math.cos(th))
        T = t1
    else:
        T = 2 * v0 * math.sin(th) / g
    pts = []
    for i in range(61):
        t = T * i / 60
        pts.append((v0 * math.cos(th) * t, v0 * math.sin(th) * t - g * t * t / 2))
    return pts


def projectile_tikz(spec):
    pts = _proj_curve(spec)
    monkey = spec.get("mode") == "monkey"
    xs = [p[0] for p in pts] + ([float(spec["L"])] if monkey else [])
    ys = [p[1] for p in pts] + ([float(spec["H"])] if monkey else [])
    xmax, ymax = max(xs), max(max(ys), 0.1)
    W = spec.get("width", 6.0)
    S = min((W - 1.0) / xmax, 3.2 / ymax)
    lab = r"fill=white, inner sep=1pt, font=\scriptsize"
    L = [rf"\begin{{tikzpicture}}[scale={S:.5f}, >=stealth]"]
    L.append(rf"\draw[->] (0,0) -- ({xmax * 1.12:.3f},0) node[right] {{$x$}};")
    L.append(rf"\draw[->] (0,0) -- (0,{ymax * 1.2:.3f}) node[above] {{$y$}};")
    L.append(r"\draw[very thick] " + " -- ".join(f"({x:.4f},{y:.4f})" for x, y in pts) + ";")
    th = math.radians(float(spec["th"]))
    r = xmax * 0.16
    L.append(rf"\draw[->, thick] (0,0) -- ({1.6 * r * math.cos(th):.4f},{1.6 * r * math.sin(th):.4f}) "
             rf"node[above left, {lab}] {{$v_0$}};")
    L.append(rf"\draw ({r * 0.7:.4f},0) arc (0:{float(spec['th']):.1f}:{r * 0.7:.4f});")
    L.append(rf"\node[{lab}] at ({r * 1.0 * math.cos(th / 2):.4f},{r * 1.0 * math.sin(th / 2):.4f}) {{$\theta$}};")
    L.append(rf"\node[below left, {lab}] at (0,0) {{O}};")
    if monkey:
        Lx, H = float(spec["L"]), float(spec["H"])
        hx, hy = pts[-1]
        L.append(rf"\draw[thick, brown!60!black] ({Lx:.4f},0) -- ({Lx:.4f},{H * 1.12:.4f});")
        L.append(rf"\draw[dashed] (0,0) -- ({Lx:.4f},{H:.4f});")
        L.append(rf"\draw[->, dashed, gray] ({Lx + xmax * 0.03:.4f},{H:.4f}) -- ({Lx + xmax * 0.03:.4f},{hy + 0.05 * H:.4f});")
        L.append(rf"\fill ({Lx:.4f},{H:.4f}) circle (2.2pt) node[right=2pt, {lab}] {{P(サル)}};")
        L.append(rf"\fill ({hx:.4f},{hy:.4f}) circle (1.6pt);")
        L.append(rf"\node[below, {lab}] at ({Lx:.4f},0) {{$L$}};")
        L.append(rf"\draw[gray, dotted] (0,{H:.4f}) -- ({Lx:.4f},{H:.4f});")
        L.append(rf"\node[left, {lab}] at (0,{H:.4f}) {{$H$}};")
    else:
        L.append(rf"\node[below, {lab}] at ({pts[-1][0]:.4f},0) {{落下点}};")
    L.append(r"\end{tikzpicture}")
    return "\n".join(L)


def projectile_plotly(spec, height=340):
    import plotly.graph_objects as go
    pts = _proj_curve(spec)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[p[0] for p in pts], y=[p[1] for p in pts], mode="lines", line=dict(width=3),
                             name="弾" if spec.get("mode") == "monkey" else "小球", hoverinfo="skip"))
    if spec.get("mode") == "monkey":
        Lx, H = float(spec["L"]), float(spec["H"])
        fig.add_trace(go.Scatter(x=[0, Lx], y=[0, H], mode="lines", line=dict(dash="dash", color="gray"),
                                 name="ねらう向き", hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=[Lx, Lx], y=[H, pts[-1][1]], mode="lines+markers", line=dict(dash="dot", color="brown"),
                                 name="サル", hoverinfo="skip"))
    fig.update_xaxes(title_text="x [m]", zeroline=True, rangemode="tozero")
    fig.update_yaxes(title_text="y [m]", zeroline=True, rangemode="tozero", scaleanchor="x")
    fig.update_layout(height=height, margin=dict(l=40, r=20, t=20, b=40))
    return fig


# ------------------------------------------------------------
# 道路網(最短経路):横 w 区画・縦 h 区画の格子,A(左下)・B(右上)・C
# ------------------------------------------------------------
def lattice_tikz(spec):
    w, h = spec["w"], spec["h"]
    cx, cy = spec["c"]
    return "\n".join([
        r"\begin{tikzpicture}[scale=0.55]",
        rf"\draw (0,0) grid ({w},{h});",
        r"\fill (0,0) circle (3pt) node[below left] {A};",
        rf"\fill ({w},{h}) circle (3pt) node[above right] {{B}};",
        rf"\fill ({cx},{cy}) circle (3pt) node[above left, fill=white, inner sep=1pt] {{C}};",
        r"\end{tikzpicture}"])


def lattice_plotly(spec, height=300):
    import plotly.graph_objects as go
    w, h = spec["w"], spec["h"]
    cx, cy = spec["c"]
    fig = go.Figure()
    for i in range(w + 1):
        fig.add_trace(go.Scatter(x=[i, i], y=[0, h], mode="lines", line=dict(color="black", width=1),
                                 hoverinfo="skip", showlegend=False))
    for j in range(h + 1):
        fig.add_trace(go.Scatter(x=[0, w], y=[j, j], mode="lines", line=dict(color="black", width=1),
                                 hoverinfo="skip", showlegend=False))
    fig.add_trace(go.Scatter(x=[0, w, cx], y=[0, h, cy], mode="markers+text", text=["A", "B", "C"],
                             textposition=["bottom left", "top right", "top left"],
                             marker=dict(size=9, color="black"), hoverinfo="skip", showlegend=False))
    fig.update_xaxes(visible=False, range=[-0.8, w + 0.8], scaleanchor="y", scaleratio=1)
    fig.update_yaxes(visible=False, range=[-0.8, h + 0.8])
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10))
    return fig


# ------------------------------------------------------------
# 道の選び方:P, Q, R, S を横に並べ,地点の間の道を本数だけ曲線で描く
# ------------------------------------------------------------
ROAD_X = {"P": 0.0, "Q": 2.0, "R": 5.0, "S": 8.0}


def _road_bends(u, v, k):
    if abs("PQRS".index(v) - "PQRS".index(u)) > 1:        # 1つとばす道は上に大きく
        return [38] * k
    return {1: [0], 2: [22, -22], 3: [24, 0, -24], 4: [28, 10, -10, -28]}.get(k, [0] * k)


def roads_tikz(spec):
    L = [r"\begin{tikzpicture}[scale=0.8]"]
    for u, v, k in spec["edges"]:
        for b in _road_bends(u, v, k):
            bend = "" if b == 0 else (f"bend left={b}" if b > 0 else f"bend right={-b}")
            L.append(rf"\draw ({ROAD_X[u]:.2f},0) to[{bend}] ({ROAD_X[v]:.2f},0);" if bend else
                     rf"\draw ({ROAD_X[u]:.2f},0) -- ({ROAD_X[v]:.2f},0);")
    for p, x in ROAD_X.items():
        L.append(rf"\fill ({x:.2f},0) circle (3pt) node[below=2pt] {{{p}}};")
    L.append(r"\end{tikzpicture}")
    return "\n".join(L)


def roads_plotly(spec, height=200):
    import math as _m
    import plotly.graph_objects as go
    fig = go.Figure()
    for u, v, k in spec["edges"]:
        x0, x1 = ROAD_X[u], ROAD_X[v]
        for b in _road_bends(u, v, k):
            h = (x1 - x0) / 2 * _m.tan(_m.radians(b))
            ts = [i / 30 for i in range(31)]
            xs = [(1 - t) ** 2 * x0 + 2 * (1 - t) * t * (x0 + x1) / 2 + t * t * x1 for t in ts]
            ys = [2 * (1 - t) * t * h for t in ts]
            fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color="black", width=1.5),
                                     hoverinfo="skip", showlegend=False))
    fig.add_trace(go.Scatter(x=list(ROAD_X.values()), y=[0] * 4, mode="markers+text", text=list(ROAD_X),
                             textposition="bottom center", marker=dict(size=10, color="black"),
                             hoverinfo="skip", showlegend=False))
    fig.update_xaxes(visible=False, range=[-0.6, 8.6])
    fig.update_yaxes(visible=False, range=[-1.6, 3.2], scaleanchor="x", scaleratio=1)
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10))
    return fig


# ------------------------------------------------------------
# 球を平面で切った切り口の円
# ------------------------------------------------------------
def _v_add(a, b, k=1.0):
    return [x + k * y for x, y in zip(a, b)]


def _v_unit(a):
    m = math.sqrt(sum(x * x for x in a))
    return [x / m for x in a]


def _v_cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


_CUT_N = _v_unit([-0.20, 0.92, 0.33])     # 見取り図での平面の法線(画面の右 = x,上 = y,手前 = z)


def _cut_geom(spec):
    R, h, rho = float(spec["R"]), float(spec["h"]), float(spec["rho"])
    n = _CUT_N
    e1 = _v_unit(_v_cross(n, [0, 0, 1]))
    e2 = _v_cross(n, e1)
    C = [0.0, 0.0, 0.0]
    H = [h * x for x in n]
    return R, h, rho, n, e1, e2, C, H


def sphere_cut_section_tikz(spec):
    """解答用:球の中心を通り平面に垂直な断面(円と弦)。直角三角形 C-H-Q で R・h・r を示す"""
    R, h, rho = float(spec["R"]), float(spec["h"]), float(spec["rho"])
    lab = spec.get("lab", {})
    sc = 1.85 / R
    al = math.radians(25)                       # 平面(弦)を傾けて描く
    u = (math.cos(al), math.sin(al))            # 弦の向き
    nn = (-math.sin(al), math.cos(al))          # 平面の法線(上向き)
    H = (h * nn[0], h * nn[1])
    Q = (H[0] + rho * u[0], H[1] + rho * u[1])
    Q2 = (H[0] - rho * u[0], H[1] - rho * u[1])
    L = 1.35 * R
    A = (H[0] - L * u[0], H[1] - L * u[1])
    B = (H[0] + L * u[0], H[1] + L * u[1])
    P = lambda q: f"({q[0]:.3f},{q[1]:.3f})"  # noqa: E731
    m = 0.09 * R
    c1 = (H[0] - m * nn[0], H[1] - m * nn[1])
    c2 = (c1[0] + m * u[0], c1[1] + m * u[1])
    c3 = (H[0] + m * u[0], H[1] + m * u[1])
    d = 0.05 / sc
    return "\n".join([
        rf"\begin{{tikzpicture}}[scale={sc:.3g}]",
        rf"  \fill[blue!8] (0,0) circle ({R:.3f});",
        rf"  \draw[thick] (0,0) circle ({R:.3f});",
        rf"  \draw[gray, thick] {P(A)} -- {P(B)} node[right, inner sep=1pt] {{\small 平面}};",
        rf"  \draw[very thick, red!80!black] {P(Q2)} -- {P(Q)};",
        rf"  \draw[thick, dashed] (0,0) -- {P(H)} node[pos=0.45, left, inner sep=3pt] {{${lab.get('h', 'h')}$}};",
        rf"  \draw[thick] (0,0) -- {P(Q)} node[pos=0.5, below right, inner sep=1pt] {{${lab.get('R', 'R')}$}};",
        rf"  \draw[very thick, blue!70!black] {P(H)} -- {P(Q)} node[pos=0.6, above, inner sep=2pt] {{${lab.get('r', 'r')}$}};",
        rf"  \draw {P(c1)} -- {P(c2)} -- {P(c3)};",
        rf"  \fill (0,0) circle ({d:.3f}); \node[below, inner sep=2pt] at (0,0) {{$\mathrm{{C}}$}};",
        rf"  \fill {P(H)} circle ({d:.3f}); \node[above left, inner sep=3pt] at {P(H)} {{$\mathrm{{H}}$}};",
        rf"  \fill {P(Q)} circle ({d:.3f});",
        r"\end{tikzpicture}"])


def _hull2(P):
    P = sorted(set(P))
    if len(P) < 3:
        return P
    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def sphere_cut_3d_tikz(spec, sc=None):
    """見取り図:球・平面・切り口の円と,球の中心 C を頂点とし切り口の円を底面とする円錐(点線)。
    answer = True なら R・h・r の値と直角の印も入れる"""
    R, h, rho, n, e1, e2, C, H = _cut_geom(spec)
    lab = spec.get("lab", {})
    ans = spec.get("answer", False)
    sc = sc or 1.75 / R
    P = lambda q: f"({q[0]:.3f},{q[1]:.3f})"  # noqa: E731
    N = 96
    circ = [_v_add(H, _v_add([rho * math.cos(t) * x for x in e1], e2, rho * math.sin(t))) for t in [2 * math.pi * k / N for k in range(N)]]
    a = 1.2 * R
    corners = [_v_add(_v_add(H, e1, sx * a), e2, sy * a) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    hull = _hull2([(round(q[0], 4), round(q[1], 4)) for q in circ] + [(0.0, 0.0)])
    d = 0.045 / sc
    out = [rf"\begin{{tikzpicture}}[scale={sc:.3g}]",
           rf"  \fill[blue!7] (0,0) circle ({R:.3f});",
           r"  \fill[gray!35, opacity=0.45] " + " -- ".join(P(q) for q in corners) + " -- cycle;",
           r"  \draw[gray!70] " + " -- ".join(P(q) for q in corners) + " -- cycle;",
           r"  \fill[orange!35, opacity=0.55] " + " -- ".join(f"({x:.3f},{y:.3f})" for x, y in hull) + " -- cycle;",
           rf"  \draw[thick] (0,0) circle ({R:.3f});"]
    # 円錐の母線(点線):輪郭になる2本と,円周を等分した何本か
    k0 = hull.index((0.0, 0.0))
    for q in (hull[k0 - 1], hull[(k0 + 1) % len(hull)]):
        out.append(rf"  \draw[densely dashed, orange!60!black, thick] (0,0) -- ({q[0]:.3f},{q[1]:.3f});")
    for k in range(0, N, N // 8):
        out.append(rf"  \draw[densely dotted, orange!60!black] (0,0) -- {P(circ[k])};")
    # 切り口の円(球の手前は実線,奥は破線)
    vis = [q[2] >= 0 for q in circ]
    start = next((i for i in range(N) if not vis[i]), 0)
    runs, cur = [], []
    for jj in range(1, N + 2):
        i = (start + jj) % N
        if cur and vis[i] != vis[cur[-1]]:
            runs.append((vis[cur[-1]], cur + [i]))
            cur = []
        cur.append(i)
    if cur:
        runs.append((vis[cur[-1]], cur))
    for v, idx in runs:
        out.append(rf"  \draw[{'very thick' if v else 'thick, dashed'}, red!80!black] " + " -- ".join(P(circ[i]) for i in idx) + ";")
    # 円錐の軸 CH と,半径 HQ・母線 CQ(Q は円の右手前の点)
    Q = max(circ, key=lambda q: q[0] + 0.4 * q[2])
    out.append(rf"  \draw[thick, dashed] (0,0) -- {P(H)}" + (rf" node[pos=0.5, left, inner sep=2pt] {{${lab.get('h', 'h')}$}}" if ans else "") + ";")
    out.append(rf"  \draw[very thick, blue!70!black] {P(H)} -- {P(Q)} node[pos=0.55, above, inner sep=2pt] {{${lab.get('r', 'r')}$}};")
    out.append(rf"  \draw[thick] (0,0) -- {P(Q)}" + (rf" node[pos=0.5, below right, inner sep=1pt] {{${lab.get('R', 'R')}$}}" if ans else "") + ";")
    if ans:
        u1 = _v_unit(_v_add(C, H, -1))
        u2 = _v_unit(_v_add(Q, H, -1))
        m = 0.09 * R
        m1, m2 = _v_add(H, u1, m), _v_add(H, u2, m)
        out.append(rf"  \draw {P(m1)} -- {P(_v_add(m1, u2, m))} -- {P(m2)};")
    out += [rf"  \fill (0,0) circle ({d:.3f}); \node[below, inner sep=2pt] at (0,0) {{$\mathrm{{C}}$}};",
            rf"  \fill {P(H)} circle ({d:.3f}); \node[above left, inner sep=2pt] at {P(H)} {{$\mathrm{{H}}$}};",
            rf"  \fill[blue!70!black] {P(Q)} circle ({d:.3f});",
            r"\end{tikzpicture}"]
    return "\n".join(out)


def sphere_cut_tikz(spec):
    if spec.get("answer"):
        # 解答:見取り図(円錐つき)と,中心を通る断面図を縦に並べる
        R = float(spec["R"])
        sec = sphere_cut_section_tikz(spec).replace(f"scale={1.85 / R:.3g}", f"scale={1.3 / R:.3g}")
        return sphere_cut_3d_tikz(spec, 1.55 / R) + "\n\n\\medskip\n" + sec
    return sphere_cut_3d_tikz(spec)


def sphere_cut_plotly(spec, height=420):
    import numpy as np
    import plotly.graph_objects as go
    R, rho = float(spec["R"]), float(spec["rho"])
    C = [float(x) for x in spec["C"]]
    H = [float(x) for x in spec["H"]]
    n = _v_unit([float(x) for x in spec["n"]])
    e1 = _v_unit(_v_cross(n, [1.0, 0, 0] if abs(n[0]) < 0.9 else [0, 1.0, 0]))
    e2 = _v_cross(n, e1)
    u, v = np.meshgrid(np.linspace(0, np.pi, 30), np.linspace(0, 2 * np.pi, 60))
    fig = go.Figure()
    fig.add_trace(go.Surface(x=C[0] + R * np.sin(u) * np.cos(v), y=C[1] + R * np.sin(u) * np.sin(v), z=C[2] + R * np.cos(u),
                             opacity=0.25, showscale=False, colorscale="Blues", hoverinfo="skip"))
    s, t = np.meshgrid(np.linspace(-1.3 * R, 1.3 * R, 2), np.linspace(-1.3 * R, 1.3 * R, 2))
    fig.add_trace(go.Surface(x=H[0] + s * e1[0] + t * e2[0], y=H[1] + s * e1[1] + t * e2[1], z=H[2] + s * e1[2] + t * e2[2],
                             opacity=0.35, showscale=False, colorscale=[[0, "gray"], [1, "gray"]], hoverinfo="skip"))
    th = np.linspace(0, 2 * np.pi, 160)
    X = [H[k] + rho * (np.cos(th) * e1[k] + np.sin(th) * e2[k]) for k in range(3)]
    fig.add_trace(go.Scatter3d(x=X[0], y=X[1], z=X[2], mode="lines", line=dict(color="#d62728", width=6), name="切り口の円"))
    Q = [H[k] + rho * e1[k] for k in range(3)]
    fig.add_trace(go.Scatter3d(x=[C[0], H[0], Q[0], C[0]], y=[C[1], H[1], Q[1], C[1]], z=[C[2], H[2], Q[2], C[2]],
                               mode="lines+markers+text", text=["C", "H", "", ""], line=dict(color="#1f3b73", width=4),
                               marker=dict(size=3), name="中心・垂線"))
    fig.update_layout(height=height, margin=dict(l=0, r=0, t=10, b=0), scene=dict(aspectmode="data"), showlegend=False)
    return fig


# ------------------------------------------------------------
# 円に内接・外接する正多角形(アルキメデスの方法)
# ------------------------------------------------------------
def _poly_pts(spec):
    n, mode = spec["n"], spec["mode"]
    rho = 1.0 if mode == "in" else 1.0 / math.cos(math.pi / n)
    off = math.pi / 2 - math.pi / n          # 底辺 AB が水平(下側)になる向き
    return [(rho * math.cos(off + 2 * math.pi * k / n - math.pi), rho * math.sin(off + 2 * math.pi * k / n - math.pi)) for k in range(n)], rho


def polygon_circle_tikz(spec):
    """円と内接(外接)正 n 角形。中心 O と1辺 AB の二等辺三角形を塗り,垂線 OM と角を示す(半径を 1.5cm で描く)"""
    n, mode, r = spec["n"], spec["mode"], spec["r"]
    pts, rho = _poly_pts(spec)
    sc = 1.9
    # 1辺 AB:一番下の辺
    i = min(range(n), key=lambda k: pts[k][1] + pts[(k + 1) % n][1])
    A, B = pts[i], pts[(i + 1) % n]
    M = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    P = lambda q: f"({q[0]:.3f},{q[1]:.3f})"  # noqa: E731
    half = {6: r"30^{\circ}", 8: r"22.5^{\circ}", 12: r"15^{\circ}"}[n]
    out = [rf"\begin{{tikzpicture}}[scale={sc}]",
           r"  \fill[orange!25] (0,0) -- " + P(A) + " -- " + P(B) + " -- cycle;",
           r"  \draw[thick] (0,0) circle (1);",
           r"  \draw[very thick, blue!70!black] " + " -- ".join(P(q) for q in pts) + " -- cycle;",
           rf"  \draw (0,0) -- {P(A)}; \draw (0,0) -- {P(B)};",
           rf"  \draw[dashed] (0,0) -- {P(M)};"]
    # 直角の印(M で)
    ux, uy = -M[0], -M[1]
    L = math.hypot(ux, uy)
    ux, uy = ux / L * 0.09, uy / L * 0.09
    vx, vy = (B[0] - M[0]), (B[1] - M[1])
    L2 = math.hypot(vx, vy)
    vx, vy = vx / L2 * 0.09, vy / L2 * 0.09
    out.append(rf"  \draw ({M[0] + ux:.3f},{M[1] + uy:.3f}) -- ({M[0] + ux + vx:.3f},{M[1] + uy + vy:.3f}) -- ({M[0] + vx:.3f},{M[1] + vy:.3f});")
    # 角 AOM
    a0 = math.degrees(math.atan2(M[1], M[0]))
    a1 = math.degrees(math.atan2(A[1], A[0]))
    lo, hi = sorted([a0, a1])
    out.append(rf"  \draw ({0.28 * math.cos(math.radians(lo)):.3f},{0.28 * math.sin(math.radians(lo)):.3f}) arc ({lo:.2f}:{hi:.2f}:0.28);")
    mid = math.radians((lo + hi) / 2)
    # 角の値は三角形の左外に引き出して書く(細い三角形でも重ならないように)
    px, py = 0.3 * math.cos(mid), 0.3 * math.sin(mid)
    out.append(rf"  \draw[gray] ({px:.3f},{py:.3f}) -- (-0.42,{py - 0.05:.3f}) node[left, inner sep=1pt, text=black, font=\scriptsize] {{${half}$}};")
    out += [r"  \fill (0,0) circle (0.025); \node[above] at (0,0) {$\mathrm{O}$};",
            rf"  \node[below left, inner sep=1pt] at {P(A)} {{$\mathrm{{A}}$}};",
            rf"  \node[below right, inner sep=1pt] at {P(B)} {{$\mathrm{{B}}$}};",
            rf"  \node[below, inner sep=1.5pt] at {P(M)} {{$\mathrm{{M}}$}};"]
    # 半径の表示:内接なら OA,外接なら OM
    if mode == "in":
        out.append(rf"  \node[font=\scriptsize, right, inner sep=2pt] at ({B[0] * 0.55:.3f},{B[1] * 0.55:.3f}) {{$\mathrm{{OB}} = {r}$}};")
    else:
        out.append(rf"  \draw[gray] ({M[0] * 0.6:.3f},{M[1] * 0.6:.3f}) -- (0.45,{M[1] * 0.6:.3f}) node[right, inner sep=1pt, text=black, font=\scriptsize] {{$\mathrm{{OM}} = {r}$}};")
    out.append(r"\end{tikzpicture}")
    return "\n".join(out)


def polygon_circle_plotly(spec, height=320):
    import plotly.graph_objects as go
    pts, rho = _poly_pts(spec)
    t = [2 * math.pi * k / 200 for k in range(201)]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[math.cos(a) for a in t], y=[math.sin(a) for a in t], mode="lines", line=dict(color="black"), name="円"))
    fig.add_trace(go.Scatter(x=[p[0] for p in pts + pts[:1]], y=[p[1] for p in pts + pts[:1]], mode="lines", line=dict(color="#1f3b73", width=3), name="正多角形"))
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), showlegend=False, xaxis=dict(visible=False), yaxis=dict(visible=False, scaleanchor="x"))
    return fig


# ------------------------------------------------------------
# 関数のグラフ(点列で与える。微分方程式の解など)
# ------------------------------------------------------------
def _nice_ticks(lo, hi, n=4):
    span = hi - lo
    if span <= 0:
        return [lo]
    raw = span / n
    mag = 10 ** math.floor(math.log10(raw))
    step = min((m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw), default=mag * 10)
    t = math.ceil(lo / step) * step
    out = []
    while t <= hi + 1e-9:
        out.append(round(t, 10))
        t += step
    return out


def _fmt(v):
    return f"{v:g}"


def curve_tikz(spec):
    """{"kind": "curve", "pts": [(x, y), ...], "x": "t", "y": "v", "hlines": [(値, TeX)], "xlim": (a, b), "ylim": (c, d)}"""
    pts = spec["pts"]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, x1 = spec.get("xlim", (min(0, min(xs)), max(xs)))
    hv = [h for h, _ in spec.get("hlines", [])]
    y0, y1 = spec.get("ylim", (min(0, min(ys + hv)), max(ys + hv)))
    if y1 - y0 < 1e-12:
        y1 = y0 + 1
    pad = 0.08 * (y1 - y0)
    y0, y1 = (y0 - pad if y0 < 0 else y0), y1 + pad
    W, H = 4.6, 2.8
    X = lambda x: (x - x0) / (x1 - x0) * W  # noqa: E731
    Y = lambda y: (y - y0) / (y1 - y0) * H  # noqa: E731
    out = [r"\begin{tikzpicture}[font=\footnotesize]"]
    ya = Y(0) if y0 <= 0 <= y1 else 0.0
    out.append(rf"  \draw[->] (0,{ya:.3f}) -- ({W + 0.3:.3f},{ya:.3f}) node[right] {{${spec.get('x', 'x')}$}};")
    out.append(rf"  \draw[->] ({X(0) if x0 <= 0 <= x1 else 0:.3f},0) -- ({X(0) if x0 <= 0 <= x1 else 0:.3f},{H + 0.3:.3f}) node[above] {{${spec.get('y', 'y')}$}};")
    for t in _nice_ticks(x0, x1):
        if abs(t) < 1e-12:
            continue
        out.append(rf"  \draw ({X(t):.3f},{ya - 0.05:.3f}) -- ({X(t):.3f},{ya + 0.05:.3f}) node[below=2pt, font=\scriptsize] {{${_fmt(t)}$}};")
    for t in _nice_ticks(y0, y1):
        if abs(t) < 1e-12:
            continue
        xa = X(0) if x0 <= 0 <= x1 else 0
        out.append(rf"  \draw ({xa - 0.05:.3f},{Y(t):.3f}) -- ({xa + 0.05:.3f},{Y(t):.3f}) node[left=2pt, font=\scriptsize] {{${_fmt(t)}$}};")
    out.append(r"  \node[below left, font=\scriptsize] at " + f"({X(0) if x0 <= 0 <= x1 else 0:.3f},{ya:.3f})" + r" {$\mathrm{O}$};")
    for h, lab in spec.get("hlines", []):
        out.append(rf"  \draw[dashed, gray] (0,{Y(h):.3f}) -- ({W:.3f},{Y(h):.3f}) node[right, text=black, font=\scriptsize] {{${lab}$}};")
    clip = [(X(x), Y(y)) for x, y in pts if y0 - 1e-9 <= y <= y1 + 1e-9]
    out.append(r"  \draw[very thick, blue!70!black] " + " -- ".join(f"({a:.3f},{b:.3f})" for a, b in clip) + ";")
    if spec.get("note"):
        out.append(rf"  \node[below, font=\scriptsize] at ({W / 2:.3f},-0.35) {{(${spec['note']}$ として描いた)}};")
    out.append(r"\end{tikzpicture}")
    return "\n".join(out)


def curve_plotly(spec, height=320):
    import plotly.graph_objects as go
    pts = spec["pts"]
    fig = go.Figure(go.Scatter(x=[p[0] for p in pts], y=[p[1] for p in pts], mode="lines", line=dict(width=3)))
    for h, lab in spec.get("hlines", []):
        fig.add_hline(y=h, line_dash="dash", line_color="gray")
    fig.update_layout(height=height, margin=dict(l=40, r=10, t=10, b=40), xaxis_title=spec.get("x", "x"), yaxis_title=spec.get("y", "y"), showlegend=False)
    return fig


# ------------------------------------------------------------
# 等速円運動(点 P,角 ωt,解答では速度・加速度の矢印)
# ------------------------------------------------------------
def circ_motion_tikz(spec):
    th = math.radians(40)
    px, py = math.cos(th), math.sin(th)
    out = [r"\begin{tikzpicture}[scale=1.35, >=stealth]",
           r"  \draw[->] (-1.35,0) -- (1.45,0) node[right] {$x$};",
           r"  \draw[->] (0,-1.3) -- (0,1.4) node[above] {$y$};",
           r"  \draw[thick] (0,0) circle (1);",
           rf"  \draw (0,0) -- ({px:.3f},{py:.3f});",
           r"  \draw (0.3,0) arc (0:40:0.3);",
           r"  \node[font=\scriptsize] at (0.47,0.17) {$\omega t$};",
           rf"  \fill ({px:.3f},{py:.3f}) circle (0.035);",
           rf"  \node[above right, inner sep=1pt] at ({px:.3f},{py:.3f}) {{$\mathrm{{P}}$}};",
           r"  \node[below left, inner sep=1pt] at (0,0) {$\mathrm{O}$};",
           ]
    if not spec.get("arrows"):
        out.append(rf"  \node[above left, inner sep=1pt, font=\scriptsize] at ({px / 2:.3f},{py / 2:.3f}) {{${spec.get('r', 'r')}$}};")
    if spec.get("arrows"):
        tx_, ty_ = -py, px
        out += [rf"  \draw[->, very thick, red!75!black] ({px:.3f},{py:.3f}) -- ({px + 0.75 * tx_:.3f},{py + 0.75 * ty_:.3f}) node[right, font=\scriptsize] {{$\vec v$}};",
                rf"  \draw[->, very thick, green!50!black] ({px:.3f},{py:.3f}) -- ({px * 0.35:.3f},{py * 0.35:.3f});",
                rf"  \node[font=\scriptsize, green!40!black] at ({px * 0.6 - 0.02:.3f},{py * 0.6 + 0.17:.3f}) {{$\vec a$}};",
                r"  \node[font=\scriptsize, align=left, anchor=north] at (0.05,-1.35) {{\color{red!75!black}$\vec v$}:接線の向き\quad {\color{green!40!black}$\vec a$}:中心の向き};"]
    out.append(r"\end{tikzpicture}")
    return "\n".join(out)


def circ_motion_plotly(spec, height=320):
    import plotly.graph_objects as go
    th = math.radians(40)
    px, py = math.cos(th), math.sin(th)
    t = [2 * math.pi * k / 200 for k in range(201)]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[math.cos(a) for a in t], y=[math.sin(a) for a in t], mode="lines", line=dict(color="black")))
    fig.add_trace(go.Scatter(x=[0, px], y=[0, py], mode="lines+markers+text", text=["O", "P"], textposition="top left", line=dict(color="gray")))
    if spec.get("arrows"):
        fig.add_annotation(x=px - 0.7 * py, y=py + 0.7 * px, ax=px, ay=py, xref="x", yref="y", axref="x", ayref="y", showarrow=True, arrowhead=2, arrowcolor="crimson", text="v")
        fig.add_annotation(x=px * 0.35, y=py * 0.35, ax=px, ay=py, xref="x", yref="y", axref="x", ayref="y", showarrow=True, arrowhead=2, arrowcolor="green", text="a")
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), showlegend=False,
                      xaxis=dict(zeroline=True, range=[-1.4, 1.4]), yaxis=dict(zeroline=True, scaleanchor="x", range=[-1.4, 1.5]))
    return fig


# ------------------------------------------------------------
# 水中に鉛直に立てた板(水圧の問題)
# ------------------------------------------------------------
def _plate_pts(spec):
    w, H, d, sh = spec["w"], spec["H"], spec.get("d", 0), spec["shape"]
    if sh in ("rect", "rect_d"):
        return [(-w / 2, -d), (w / 2, -d), (w / 2, -d - H), (-w / 2, -d - H)]
    if sh == "tri_down":
        return [(-w / 2, 0), (w / 2, 0), (0, -H)]
    return [(0, 0), (w / 2, -H), (-w / 2, -H)]


def water_plate_tikz(spec):
    w, H, d, sh = spec["w"], spec["H"], spec.get("d", 0), spec["shape"]
    bot = d + H
    sc = min(4.6 / (w + 1.8), 3.4 / (bot + 0.6))
    P = _plate_pts(spec)
    hs = d + 0.55 * H
    # 深さ hs での板の幅
    if sh in ("rect", "rect_d"):
        half = w / 2
    elif sh == "tri_down":
        half = w / 2 * (1 - hs / H)
    else:
        half = w / 2 * hs / H
    dh = 0.12 * H
    out = [rf"\begin{{tikzpicture}}[scale={sc:.3f}, >=stealth]",
           rf"  \fill[blue!8] ({-w / 2 - 0.9:.2f},0) rectangle ({w / 2 + 0.9:.2f},{-bot - 0.35:.2f});",
           rf"  \draw[very thick, blue!60!black] ({-w / 2 - 0.9:.2f},0) -- ({w / 2 + 0.9:.2f},0) node[right, font=\scriptsize] {{水面}};",
           r"  \fill[gray!35] " + " -- ".join(f"({x:.3f},{y:.3f})" for x, y in P) + " -- cycle;",
           r"  \draw[thick] " + " -- ".join(f"({x:.3f},{y:.3f})" for x, y in P) + " -- cycle;",
           rf"  \fill[orange!70] ({-half:.3f},{-hs:.3f}) rectangle ({half:.3f},{-hs - dh:.3f});",
           rf"  \draw[<->] ({-w / 2 - 0.5:.2f},0) -- ({-w / 2 - 0.5:.2f},{-hs:.3f}) node[midway, left, font=\scriptsize] {{$h$}};",
           rf"  \draw[gray] ({-w / 2 - 0.6:.2f},{-hs:.3f}) -- ({-half:.3f},{-hs:.3f});",
           rf"  \node[font=\scriptsize, right] at ({half + 0.05:.3f},{-hs - dh / 2:.3f}) {{$dh$}};"]
    # 寸法
    if sh in ("rect", "rect_d", "tri_up"):
        out.append(rf"  \node[below, font=\scriptsize] at (0,{-bot:.3f}) {{${w}$}};")
    else:
        out.append(rf"  \node[above, font=\scriptsize] at (0,0) {{${w}$}};")
    out.append(rf"  \draw[<->] ({w / 2 + 0.45:.2f},{-d:.3f}) -- ({w / 2 + 0.45:.2f},{-bot:.3f}) node[midway, right, font=\scriptsize] {{${H}$}};")
    if d:
        out.append(rf"  \draw[<->] ({w / 2 + 0.45:.2f},0) -- ({w / 2 + 0.45:.2f},{-d:.3f}) node[midway, right, font=\scriptsize] {{${d}$}};")
    out.append(r"\end{tikzpicture}")
    return "\n".join(out)


def water_plate_plotly(spec, height=300):
    import plotly.graph_objects as go
    P = _plate_pts(spec)
    bot = spec.get("d", 0) + spec["H"]
    w = spec["w"]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[-w / 2 - 0.9, w / 2 + 0.9, w / 2 + 0.9, -w / 2 - 0.9, -w / 2 - 0.9], y=[0, 0, -bot - 0.35, -bot - 0.35, 0],
                             fill="toself", fillcolor="rgba(120,160,255,0.15)", line=dict(color="royalblue")))
    fig.add_trace(go.Scatter(x=[p[0] for p in P + P[:1]], y=[p[1] for p in P + P[:1]], fill="toself", fillcolor="rgba(120,120,120,0.5)", line=dict(color="black")))
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), showlegend=False, yaxis=dict(scaleanchor="x", title="深さ"), xaxis=dict(visible=False))
    return fig


# ------------------------------------------------------------
# 複数の曲線・点・矢印(サイクロイド・リサジュー・懸垂線・追跡曲線・包絡線・連立の解など)
# ------------------------------------------------------------
_PCOL = {"blue": "blue!70!black", "red": "red!75!black", "gray": "gray"}


def _paths_box(spec):
    xs = [q[0] for c in spec["curves"] for q in c["pts"]] + [q[0] for q in spec.get("points", [])]
    ys = [q[1] for c in spec["curves"] for q in c["pts"]] + [q[1] for q in spec.get("points", [])] + [h for h, _ in spec.get("hlines", [])]
    for x, y, dx, dy, _ in spec.get("arrows", []):
        xs.append(x + dx)
        ys.append(y + dy)
    x0, x1 = min(0, min(xs)), max(0, max(xs))
    y0, y1 = spec.get("ymin", min(0, min(ys))), spec.get("ymax", max(0, max(ys)))
    return x0, x1, min(0, y0), max(0, y1)


def _paths_runs(pts, y0, y1):
    """枠(y0〜y1)に入る部分ごとに点列を分ける"""
    e = 1e-9 + 1e-6 * (y1 - y0)
    out, cur = [], []
    for q in pts:
        if y0 - e <= q[1] <= y1 + e:
            cur.append(q)
        elif cur:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return [r for r in out if len(r) > 1]


def paths_tikz(spec):
    x0, x1, y0, y1 = _paths_box(spec)
    W, H = 4.6, 3.0
    if spec.get("equal"):
        sx = sy = min(W / (x1 - x0), 3.6 / (y1 - y0))
    else:
        sx, sy = W / (x1 - x0), H / (y1 - y0)
    X = lambda v: v * sx  # noqa: E731
    Y = lambda v: v * sy  # noqa: E731
    P = lambda q: f"({X(q[0]):.3f},{Y(q[1]):.3f})"  # noqa: E731
    sty = lambda c: (("thin" if c.get("color") == "gray" else "very thick") + ", " + _PCOL[c.get("color", "blue")]  # noqa: E731
                     + (", densely dashed" if c.get("color") == "red" and spec.get("legend") else ""))
    out = [r"\begin{tikzpicture}[font=\footnotesize, >=stealth]",
           rf"  \draw[->] ({X(x0) - (0.2 if x0 < 0 else 0):.3f},0) -- ({X(x1) + 0.35:.3f},0) node[right] {{${spec.get('x', 'x')}$}};",
           rf"  \draw[->] (0,{Y(y0) - (0.2 if y0 < 0 else 0):.3f}) -- (0,{Y(y1) + 0.35:.3f}) " + (rf"node[above] {{${spec.get('y', 'y')}$}};" if spec.get("y", "y") else ";"),
           r"  \node[below left, inner sep=1.5pt, font=\scriptsize] at (0,0) {$\mathrm{O}$};"]
    if spec.get("ticks", True):
        for t in _nice_ticks(x0, x1):
            if abs(t) > 1e-12:
                out.append(rf"  \draw ({X(t):.3f},-0.05) -- ({X(t):.3f},0.05); \node[below=2pt, font=\scriptsize] at ({X(t):.3f},0) {{${_fmt(t)}$}};")
        for t in _nice_ticks(y0, y1):
            if abs(t) > 1e-12:
                out.append(rf"  \draw (-0.05,{Y(t):.3f}) -- (0.05,{Y(t):.3f}); \node[left=2pt, font=\scriptsize] at (0,{Y(t):.3f}) {{${_fmt(t)}$}};")
    for h, lab in spec.get("hlines", []):
        out.append(rf"  \draw[dashed, gray] (0,{Y(h):.3f}) -- ({X(x1):.3f},{Y(h):.3f}) node[right, text=black, font=\scriptsize] {{${lab}$}};")
    for c in spec["curves"]:
        for r in _paths_runs(c["pts"], y0, y1):
            out.append(rf"  \draw[{sty(c)}] " + " -- ".join(P(q) for q in r) + ";")
    for x, y, dx, dy, lab in spec.get("arrows", []):
        out.append(rf"  \draw[->, very thick, red!75!black] {P((x, y))} -- {P((x + dx, y + dy))}" + (rf" node[right, font=\scriptsize] {{${lab}$}};" if lab else ";"))
    for x, y, lab, pos in spec.get("points", []):
        out.append(rf"  \fill {P((x, y))} circle (0.045);" + (rf" \node[{pos}, inner sep=2.5pt, font=\scriptsize] at {P((x, y))} {{$\mathrm{{{lab}}}$}};" if lab else ""))
    cap = spec.get("caption", "")
    if spec.get("legend"):   # 凡例(白黒で印刷しても分かるように,赤は破線)
        yl = min(Y(y0), 0) - 0.75
        for i, c in enumerate([c for c in spec["curves"] if c.get("lab")]):
            xl = X(x1) * 0.2 + 1.7 * i
            out.append(rf"  \draw[{sty(c)}] ({xl:.3f},{yl:.3f}) -- ({xl + 0.7:.3f},{yl:.3f}) node[right, text=black, font=\scriptsize] {{${c['lab']}$}};")
    if cap:
        out.append(rf"  \node[below, font=\scriptsize] at ({(X(x0) + X(x1)) / 2:.3f},{min(Y(y0), 0) - 0.4:.3f}) {{{cap}}};")
    out.append(r"\end{tikzpicture}")
    return "\n".join(out)


def paths_plotly(spec, height=340):
    import plotly.graph_objects as go
    x0, x1, y0, y1 = _paths_box(spec)
    col = {"blue": "#1f3b73", "red": "crimson", "gray": "gray"}
    fig = go.Figure()
    for c in spec["curves"]:
        g = c.get("color") == "gray"
        fig.add_trace(go.Scatter(x=[q[0] for q in c["pts"]], y=[q[1] for q in c["pts"]], mode="lines", name=c.get("lab", ""),
                                 line=dict(color=col[c.get("color", "blue")], width=1 if g else 3, dash="dash" if c.get("color") == "red" and spec.get("legend") else "solid")))
    for h, _ in spec.get("hlines", []):
        fig.add_hline(y=h, line_dash="dash", line_color="gray")
    pts = spec.get("points", [])
    if pts:
        fig.add_trace(go.Scatter(x=[q[0] for q in pts], y=[q[1] for q in pts], mode="markers+text", text=[q[2] for q in pts], textposition="top right", marker=dict(color="black", size=8)))
    for x, y, dx, dy, lab in spec.get("arrows", []):
        fig.add_annotation(x=x + dx, y=y + dy, ax=x, ay=y, xref="x", yref="y", axref="x", ayref="y", showarrow=True, arrowhead=2, arrowcolor="crimson", text="v" if lab else "")
    pad = 0.08 * (y1 - y0)
    yax = dict(title=spec.get("y", "y"), range=[y0 - pad, y1 + pad])
    if spec.get("equal"):
        yax["scaleanchor"] = "x"
    fig.update_layout(height=height, margin=dict(l=40, r=10, t=10, b=40), xaxis=dict(title=spec.get("x", "x")), yaxis=yax, showlegend=bool(spec.get("legend")))
    return fig


# ------------------------------------------------------------
# 振り分け
# ------------------------------------------------------------
_TIKZ = {"graph": graph_tikz, "unit_circle": unit_circle_tikz, "sector": sector_tikz, "tent": tent_tikz,
         "periodic": periodic_tikz, "eqgraph": eqgraph_tikz,
         "parabola": parabola_tikz, "cobweb": cobweb_tikz, "projectile": projectile_tikz,
         "lattice": lattice_tikz, "roads": roads_tikz, "sphere_cut": sphere_cut_tikz, "polygon_circle": polygon_circle_tikz, "curve": curve_tikz, "circ_motion": circ_motion_tikz, "water_plate": water_plate_tikz, "paths": paths_tikz}
_PLOTLY = {"graph": graph_plotly, "unit_circle": unit_circle_plotly, "sector": sector_plotly, "tent": tent_plotly,
           "periodic": periodic_plotly, "eqgraph": eqgraph_plotly,
           "parabola": parabola_plotly, "cobweb": cobweb_plotly, "projectile": projectile_plotly,
           "lattice": lattice_plotly, "roads": roads_plotly, "sphere_cut": sphere_cut_plotly, "polygon_circle": polygon_circle_plotly, "curve": curve_plotly, "circ_motion": circ_motion_plotly, "water_plate": water_plate_plotly, "paths": paths_plotly}


def tikz(spec):
    if not spec:
        return ""
    return _TIKZ[spec["kind"]](spec)


def plotly_fig(spec, height=360):
    return _PLOTLY[spec["kind"]](spec, height=height)


# 応用数学ラボ(topics/am/)の図:仕様をそのまま am.ex_fig に渡す
def _am_tikz(spec):
    from .am.ex_fig import tikz as am_tikz
    return am_tikz(spec["spec"])


def _am_plotly(spec, height=360):
    from .am.ex_fig import plotly_fig as am_plotly
    return am_plotly(spec["spec"], height=height)


_TIKZ["am"] = _am_tikz
_PLOTLY["am"] = _am_plotly
