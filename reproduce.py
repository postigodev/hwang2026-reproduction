"""Run independent checks, replay aggregate analyses, or explicitly request refits."""
import argparse
import csv
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
AUDIT = ROOT / "audit"
EVIDENCE = AUDIT / "evidence"
R = os.environ.get("RSCRIPT", "Rscript")
SEEDS = (890716, 920317, 735191)


def run(*args, cwd=ROOT):
    print(*args, flush=True)
    subprocess.run(args, cwd=cwd, check=True)


def quick():
    run(sys.executable, "workflow/verify_upstream.py", "--download")
    run(sys.executable, "reproduce_motifs.py", "--data-dir", "upstream",
        "--output", "runs/check.json")
    if json.loads(Path("runs/check.json").read_bytes()) != json.loads(Path("observed.json").read_bytes()):
        raise ValueError("Observed counts differ")
    run(R, "--vanilla", "tests/alignment.R")
    run(R, "--vanilla", "verification/test_alignment.R", "runs/alignment")
    run(sys.executable, "audit/verify_alignment.py", "runs/alignment")


def prepare(work):
    for file in ("panels.csv", "coefficient-comparison.csv"):
        shutil.copyfile(EVIDENCE / file, work / file)
    for file in ("count.R", "refit_design.R"):
        shutil.copyfile(AUDIT / file, work / file)
    shutil.copyfile(ROOT / "evidence/patched-r43/packages.csv", work / "packages.csv")


def analyze(work):
    for script in ("effects", "mc", "reasons", "replay", "review", "late", "summarize", "cost"):
        run(sys.executable, AUDIT / (script + ".py"), cwd=work)


def compare(file, reference):
    with file.open(newline="", encoding="utf-8-sig") as a, reference.open(newline="", encoding="utf-8-sig") as b:
        for i, (left, right) in enumerate(zip(csv.reader(a), csv.reader(b), strict=True), 1):
            for x, y in zip(left, right, strict=True):
                if x != y and not math.isclose(float(x), float(y), rel_tol=1e-9, abs_tol=1e-10):
                    raise ValueError(f"{reference.name} row {i}: {x} versus {y}")


def evidence():
    with tempfile.TemporaryDirectory(dir="runs") as temp:
        work = Path(temp).resolve()
        prepare(work)
        with zipfile.ZipFile(EVIDENCE / "series.zip") as z:
            z.extractall(work)
        analyze(work)
        outputs = list(work.glob("*.csv"))
        for file in outputs:
            if file.name != "packages.csv":
                compare(file, EVIDENCE / file.name)
        print("Aggregate tables agree")
    run(sys.executable, "audit/plot.py")
    run(sys.executable, "verification/render_report.py")


def refit(check_only):
    quick()
    run(sys.executable, "workflow/make_patches.py")
    work = Path(tempfile.mkdtemp(prefix="validation-", dir="runs")).resolve()
    print("Local outputs", work, flush=True)
    prepare(work)
    for d in ("upstream", "patched"):
        shutil.copytree(d, work / d)

    def task(script, *args, log):
        if script in ("fit.R","targeted.R","sim.R"):
            (work / log).mkdir()
        with (work / (log + ".log")).open("x") as f:
            subprocess.run([R, "--vanilla", AUDIT / script, *map(str, args)], cwd=work,
                           stdout=f, stderr=subprocess.STDOUT, check=True)

    for i, seed in enumerate(SEEDS):
        for model in range(4):
            label = f"M{model}_{seed}"
            task("fit.R", model, seed, label, *(["check"] if check_only else []), log=label)
            if check_only:
                continue
            for rep in (1, 2):
                out = f"S{model}_{seed}_{rep}"
                task("sim.R", label, 1000100 + 10*i + rep, out, log=out)
            if i == 0:
                for start in range(4):
                    out = f"V{model}_{start}"
                    task("targeted.R", model, start, out, log=out)
                    (work / out / "status.txt").write_text(out + " exit=0")
        if check_only:
            return
    task("diag.R", log="diagnostics")
    task("separation.R", "separation", log="separation")
    analyze(work)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without Python optimization")
    os.chdir(ROOT)
    if os.name == "nt":
        for name in ("LC_ALL", "LC_CTYPE"):
            os.environ.pop(name, None)
        os.environ["LANG"] = "en_US"
    Path("runs").mkdir(exist_ok=True)
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["quick", "evidence", "design", "full"])
    mode = parser.parse_args().mode
    if mode == "quick":
        quick()
    elif mode == "evidence":
        evidence()
    else:
        refit(mode == "design")
