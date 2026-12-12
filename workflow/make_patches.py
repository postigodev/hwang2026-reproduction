"""Generate the documented script copies from the untouched upstream files."""
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CSV_URL = re.compile(
    r"https://raw.githubusercontent.com/JoonHwang-psu/MatlabMultinetwork/"
    r"refs/heads/main/([A-Za-z0-9_]+\.csv)"
)
LABOR_ATTRIBUTES = {"new_salaried": "salaried", "new_status": "status", "new_land2": "land"}


def main():
    target = ROOT / "patched"
    target.mkdir(exist_ok=True)
    for name in ("MatlabMultinet.R", "MatlabMultinet_SI.R"):
        source = (ROOT / "upstream" / name).read_bytes().decode("utf-8")
        for filename in CSV_URL.findall(source):
            if not (ROOT / "upstream" / filename).is_file():
                raise FileNotFoundError(filename)
        patched = CSV_URL.sub(r"upstream/\1", source)
        if name == "MatlabMultinet.R":
            for old, new in LABOR_ATTRIBUTES.items():
                assert patched.count(f'"{old}"') == 2, old
                patched = patched.replace(f'"{old}"', f'"{new}"')
        (target / name).write_bytes(patched.encode("utf-8"))


if __name__ == "__main__":
    main()
