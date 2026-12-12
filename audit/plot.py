"""Rebuild the audit figures from aggregate evidence only. Run without -O."""
import csv
from statistics import NormalDist
z = NormalDist().inv_cdf(.975)
from functools import lru_cache
from html import escape
from math import exp, isclose, log
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, JpegImagePlugin

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "figures"
OUT.mkdir(exist_ok=True)
if not __debug__:
    raise RuntimeError("Enable checks by running without -O")


def read(name):
    with (HERE / "evidence" / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


report = (HERE.parent / "verification/TECHNICAL_REPORT.md").read_text(encoding="utf8").replace("–", "-")
audit = (HERE.parent / "AUDIT.md").read_text(encoding="utf8").replace("–", "-")
layers = dict(cash="Financial", material="Material", help="Labor")
summary = {r["metric"]: int(r["count"]) for r in read("dyad-summary")}
counts = {}
for key in ("distance", "kinship"):
    rows = {r["layer"]: r for r in read("alignment-statistics") if r["covariate"] == key}
    assert rows.keys() == layers.keys()
    n, m = [sum(int(r[k]) for r in rows.values()) for k in ("ties", "wrong_tie_values")]
    assert m == summary[key + "_value_mismatch_observed_tie_incidences"]
    assert n == 546
    assert str(m) in report
    counts[key] = m, n

fits = ("released", "aligned")
coef = read("coefficient-comparison")
terms = [r["term"] for r in coef]
assert len(set(terms)) == len(terms) == 23
assert terms[0].endswith("~edgecov.distance") and terms[1].endswith("~edgecov.kin_network")
values = {}
for j, fit in enumerate(fits):
    source = {r["term"].replace("distance_by_id","distance").replace("kinship_by_id","kin_network"): r for r in read(fit + "/coefficients")}
    assert source.keys() == set(terms)
    for i, r in enumerate(coef):
        keys = ("estimate", "lower", "upper", "se")
        nums = [float(r[fit + "_" + k]) for k in keys]
        assert nums == [float(source[r["term"]][k]) for k in keys]
        b, lo, hi, se = nums
        assert isclose(lo, b - z*se, abs_tol=1e-12) and isclose(hi, b + z*se, abs_tol=1e-12)
        values[i, j] = tuple(v * (100 if i == 0 else 1) for v in nums[:3])
        if i < 2:
            est, lower, upper = map(exp, values[i, j])
            cell = f"{est:.3f}" + (f" ({lower:.3f}-{upper:.3f})" if i else "")
            assert cell.split()[0] in report, cell

chains = {(r["variant"], r["seed"], r["panel"]): r for r in read("chain-statistics")}
runs = {}
for r in read("paired-simulation-comparison"):
    if not r["panel"].endswith(".sal.recip"):
        continue
    s, seed, panel = r["spacing"], r["seed"], r["panel"]
    for j, fit in enumerate(fits):
        c = chains[fit + "-" + s, seed, panel]
        a, t, b = [int(c[k]) for k in ("less", "ties", "greater")]
        assert c["observed"] == r["observed_released"]
        p = min(1, 2*(min(a,b)+t)/(a+b+t))
        assert p == float(c["p_inclusive"]) == float(c["p_as_released"]) == float(r["p_as_released_"+fit])
        runs[s, seed, panel.split(".")[0], j] = p
seeds = {s: sorted({k[1] for k in runs if k[0] == s}) for s in ("sims", "spaced")}
assert len(runs) == 48
for s, ids in seeds.items():
    assert len(ids) == 4
    for j in range(2):
        ps = [runs[s, seed, "cash", j] for seed in ids]
        assert f"{min(ps):.3f}-{max(ps):.3f}" in audit
for variant in ("primary", "spaced"):
    ps = [float(c["p_inclusive"]) for (v, _, panel), c in chains.items()
          if v == variant and panel == "cash.sal.recip"]
    assert f"{min(ps):.3f}-{max(ps):.3f}" in audit

# One drawing surface produces the SVG and the high-resolution print raster.
ink, muted, grid = "#000000", "#242424", "#DADADA"
sky, navy = "#83CEE7", "#17177D"
colors = "#237FA1", navy
S = 4


@lru_cache(None)
def font(size, bold):
    try:
        return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", size*S)
    except OSError:
        return ImageFont.truetype("LiberationSans" + ("-Bold" if bold else "-Regular") + ".ttf", size*S)


class Canvas:
    def __init__(self, w, h, title, size=32):
        self.w, self.h = w, h
        self.im = Image.new("RGB", (w*S,h*S), "white")
        self.d = ImageDraw.Draw(self.im)
        self.svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
                    f'<title>{escape(title)}</title><rect width="100%" height="100%" fill="white"/>']
        self.text(36, 51, title, size, ink, True)

    def text(self, x, y, label, size=18, color=ink, bold=False, align="l"):
        f = font(size, bold)
        anchor = align + "s"
        box = self.d.textbbox((x*S,y*S), label, font=f, anchor=anchor)
        assert min(box) >= 0 and box[2] <= self.w*S and box[3] <= self.h*S, label
        self.d.text((x*S,y*S), label, font=f, fill=color, anchor=anchor)
        a = dict(l="start",m="middle",r="end")[align]
        self.svg.append(f'<text x="{x}" y="{y}" text-anchor="{a}" font-family="Arial,Liberation Sans,sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{escape(label)}</text>')

    def line(self, x, y, u, v, col=grid, width=1):
        self.d.line((x*S,y*S,u*S,v*S), fill=col, width=round(width*S))
        self.svg.append(f'<path d="M{x} {y} L{u} {v}" stroke="{col}" stroke-width="{width}"/>')

    def mark(self, x, y, j, r=6):
        c = colors[j]
        box = ((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S)
        if j:
            self.d.rectangle(box,fill=c)
            self.svg.append(f'<rect x="{x-r}" y="{y-r}" width="{2*r}" height="{2*r}" fill="{c}"/>')
        else:
            self.d.ellipse(box,fill=sky,outline=c,width=S)
            self.svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{sky}" stroke="{c}"/>')

    def legend(self, y):
        for j, name in enumerate(("Released code", "ID-aligned")):
            x = 44 + j*200
            self.mark(x,y-6,j)
            self.text(x+16,y,name,20,ink,False)

    def save(self, name):
        self.im.save(OUT/(name+".png"), dpi=(400,400))
        self.im.save(OUT/(name+".pdf"), resolution=400, quality=97, subsampling=0, creationDate=None, modDate=None)
        (OUT/(name+".svg")).write_text("\n".join(self.svg+["</svg>"]),encoding="utf8")


def alignment(social):
    w, h = (640,800) if social else (920,510)
    c = Canvas(w,h,"Covariate changes on observed ties",31)
    t = c.text
    t(36,96,"Directed support ties after household ID alignment",22,muted)
    for i,(key,(m,n)) in enumerate(counts.items()):
        y = (210+187*i) if social else (160+133*i)
        t(36,y,key.title(),27,ink,True)
        t(w-36,y,f"{m/n:.1%}",31,ink,True,"r")
        c.line(36,y+36,w-36,y+36,"#C8C8C8",38)
        c.line(36,y+36,36+(w-72)*m/n,y+36,sky,38)
        edge = 36+(w-72)*m/n
        c.line(edge,y+13,edge,y+59,navy,3)
        t(36,y+86,f"{m} of {n} directed ties",22,muted)
    c.line(36,548 if social else 405,w-36,548 if social else 405)
    if social:
        for i,line in enumerate(["Each tie counts once per support layer","(financial, material or labor). A tie can","change on both measures.","Published execution remains unverified."]):
            t(36,600+40*i,line,23,muted)
    else:
        t(36,450,"Each directed tie counts once per layer. The two sets of changed ties can overlap.",19,muted)
        t(36,481,"This check concerns the released code. The published execution remains unverified.",19,muted)
    c.save("alignment"+("-social" if social else ""))


def axis(c, x, ticks, top, bottom, null):
    c.line(x(ticks[0]),bottom,x(ticks[-1]),bottom,ink,1.25)
    for v in ticks:
        if v == null:
            c.line(x(v),top,x(v),bottom,"#888888",1.25)
        c.line(x(v),bottom,x(v),bottom+5,ink,1.25)
        c.text(x(v),bottom+25,str(v),17,muted,align="m")


def interval(c, x, y, i, j, radius):
    b, lo, hi = values[i,j]
    assert 0 < x(lo) <= x(b) <= x(hi) < c.w
    c.line(x(lo),y,x(hi),y,colors[j],3)
    for v in (lo,hi):
        c.line(x(v),y-5,x(v),y+5,colors[j],2)
    c.mark(x(b),y,j,radius)


def compact(social):
    w,h = (640,800) if social else (940,590)
    c = Canvas(w,h,"Distance and kinship in the ERGM",32)
    t = c.text
    t(36,94,"Odds ratios with 95% Wald intervals · log scale",22,muted)
    c.legend(145)
    def x(v):
        return 56+(w-112 if social else 520)*(v-log(.4))/log(200)
    for i,name in enumerate(("Distance per 100 recorded units","Kinship (kin vs. non-kin)")):
        y = 215+i*(215 if social else 158)
        t(36,y,name,23,ink,True)
        base = y+(100 if social else 28)
        axis(c,lambda v:x(log(v)),[0.5,1,2,5,10,20,50],base-11,base+54,1)
        for j in range(2):
            b,l,u = map(exp,values[i,j])
            label = f"{b:.3f}  ({l:.3f}–{u:.3f})"
            if social:
                c.mark(44,y+28+j*30,j)
                t(62,y+35+j*30,label,22,ink,False)
            else:
                t(640,base+12+j*29,label,19,ink,False)
            interval(c,x,base+5+j*30,i,j,5)
    if social:
        for i,line in enumerate(["Both fits met Hummel’s stopping rule.","One estimation chain per fit leaves global","mixing uncertain. The published execution","remains unverified."]):
            t(36,660+i*32,line,22,muted)
    else:
        t(36,535,"Both fits met Hummel’s stopping rule. Each retained one estimation chain.",19,muted)
        t(36,565,"Global mixing remains uncertain. The published execution is unverified.",19,muted)
    c.save("covariates"+("-social" if social else ""))


def complete():
    c = Canvas(1000,1220,"Multilayer ERGM coefficients")
    c.legend(124)
    c.text(960,124,"Log odds with 95% Wald intervals",19,muted,align="r")
    def x(v):
        return 660+45*v
    axis(c,x,range(-6,7,2),150,1098,0)
    names = {"edges":"Edges","isolates":"Isolates","esp.OTP1":"ESP (OTP1)",
             "mutual":"Reciprocity","diff.t-h.wealth1000":"Wealth difference"}
    for i,term in enumerate(terms):
        y = 173+41*i
        if i < 2:
            label = ["Distance (100 recorded units)","Kinship"][i]
        else:
            layer,key = term.split("~")
            group = layer[2:-1].replace("&",",").split(",")
            label = " / ".join(layers[g] for g in group)+"   ·   "+("Overlap" if "&" in layer else names[key])
        if i in (2,7,12,17,20):
            c.line(36,y-20,965,y-20)
        c.text(36,y+6,label,17,ink,i<2)
        for j in range(2):
            interval(c,x,y-8+16*j,i,j,4.5)
    c.text(36,1162,"Both fits met Hummel’s stopping rule. One estimation chain per fit limits convergence checks.",18,muted)
    c.text(36,1192,"Global mixing remains uncertain. The published execution is unverified.",18,muted)
    c.save("full-model")


def simulation():
    c = Canvas(1120,740,"Reciprocity among salaried households")
    t = c.text
    c.legend(125)
    t(1080,125,"Inclusive two-sided tail probability",20,muted,align="r")
    for col,(layer,name) in enumerate(layers.items()):
        left = 160+col*319
        def x(v):
            return left+267*v
        t(x(.5),180,name+" support layer",22,ink,False,"m")
        for block,(spacing,ids) in enumerate(seeds.items()):
            y = 250+211*block
            if not col:
                t(36,y-33,["Matched spacing","Wider spacing"][block],19,ink,True)
            axis(c,x,[0,0.25,0.5,0.75,1],y-15,y+117,None)
            for row,seed in enumerate(ids):
                cy = y+34*row
                if not col:
                    t(36,cy+6,seed,18,muted)
                c.line(x(0),cy,x(1),cy,"#E6E6E6")
                for j in range(2):
                    c.mark(x(runs[spacing,seed,layer,j]),cy-6+12*j,j,5)
    t(36,645,"Each row shows one seed. Ties count in both tails. The smaller tail is doubled and capped at one.",19,muted)
    t(36,678,"Hummel stopping and shared starting states within each fit limit convergence checks.",19,muted)
    t(36,711,"Draws are serially dependent. Global mixing and the published execution remain uncertain.",19,muted)
    c.save("reciprocity")


if __name__ == "__main__":
    for social in (False,):
        alignment(social)
        compact(social)
    complete()
    simulation()
    print("Checked tie counts, all coefficient intervals and paired probabilities.")
