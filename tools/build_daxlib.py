"""Builds the DAX Lib package folder from the English source.

Usage (from the repository root):
  python tools/build_daxlib.py --publisher Colquida --version 1.1.0 \
      --author "Jonathan Torres Benítez" --project-url https://github.com/Colquida/colombia-workdays-dax-udf

  All arguments are optional: the defaults below are this project's values.

Output:
  daxlib/packages/<first letter>/<publisher>.holidays.colombia/<version>/
      lib/functions.tmdl   manifest.daxlib   README.md   icon.png
  daxlib/test-before-submitting/   (same names, to test the package in your own model first)
"""
import argparse
import json
import pathlib
import shutil
import subprocess
import sys

p = argparse.ArgumentParser()
p.add_argument("--publisher", default="Colquida", help="PascalCase publisher prefix")
p.add_argument("--version", default="1.1.0")
p.add_argument("--author", default="Jonathan Torres Benítez")
p.add_argument("--project-url", default="https://github.com/Colquida/colombia-workdays-dax-udf")
a = p.parse_args()

root = pathlib.Path(__file__).resolve().parent.parent
pkg_id = f"{a.publisher}.Holidays.Colombia"
folder = root / "daxlib" / "packages" / a.publisher[0].lower() / pkg_id.lower() / a.version
if (root / "daxlib").exists():
    shutil.rmtree(root / "daxlib")
(folder / "lib").mkdir(parents=True)

subprocess.run([sys.executable, "-I", str(root / "tools" / "build_tmdl.py"),
                str(root / "en" / "1_CO_Workdays_functions.dax"), str(folder / "lib" / "functions.tmdl"),
                "--daxlib", pkg_id, a.version], check=True)

manifest = {
    "$schema": "https://raw.githubusercontent.com/sql-bi/daxlib/refs/heads/main/schemas/manifest/1.0.0/manifest.1.0.0.schema.json",
    "id": pkg_id,
    "version": a.version,
    "authors": a.author,
    "description": "Colombian national holidays (Emiliani Law, Easter-based holidays, Law 2578 of 2026) "
                   "and business-day functions: is-workday, workdays between dates, add workdays.",
    "tags": "DAX,UDF,Holidays,Workdays,BusinessDays,Calendar,Colombia,SLA",
    "releaseNotes": "Initial DAX Lib release: holidays from 1984 onward with validity ranges, custom "
                    "non-working days, optional Saturday workdays, English and official Spanish names.",
    "projectUrl": a.project_url,
    "repositoryUrl": f"https://github.com/sql-bi/daxlib/tree/main/packages/{a.publisher[0].lower()}/{pkg_id.lower()}",
    "icon": "/icon.png",
    "readme": "/README.md",
}
(folder / "manifest.daxlib").write_text(json.dumps(manifest, indent=4, ensure_ascii=False) + "\n", encoding="utf-8")

readme = (root / "tools" / "daxlib_README_template.md").read_text(encoding="utf-8").replace("{ID}", pkg_id)
(folder / "README.md").write_text(readme, encoding="utf-8")
shutil.copy(root / "tools" / "icon.png", folder / "icon.png")
# Pre-submission test kit: same names as the package, installable from TMDL view
import re
test = root / "daxlib" / "test-before-submitting"
test.mkdir(parents=True)
subprocess.run([sys.executable, "-I", str(root / "tools" / "build_tmdl.py"),
                str(root / "en" / "1_CO_Workdays_functions.dax"), str(test / "1_install_in_TMDL_view.tmdl"),
                "--prefix", pkg_id], check=True)
tests = (root / "en" / "2_CO_Workdays_tests.dax").read_text(encoding="utf-8")
tests = tests.replace("CO.Workdays v", pkg_id + " v")  # title comment, not a function
(test / "2_run_in_DAX_query_view.dax").write_text(re.sub(r"\bCO\.(?=[A-Z])", pkg_id + ".", tests), encoding="utf-8")
print("Package ready:", folder.relative_to(root))
