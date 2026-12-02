"""Builds TMDL scripts from the DEFINE block of a DAX query-view script.

Usage
  # TMDL view installer (createOrReplace), same function names:
  python build_tmdl.py input.dax output.tmdl

  # DAX Lib package: renames the CO. prefix to the package id, no createOrReplace,
  # adds the DAXLIB_PackageId / DAXLIB_PackageVersion annotations to every function:
  python build_tmdl.py input.dax output.tmdl --daxlib Colquida.Holidays.Colombia 1.1.0

  # Same renaming, but as a createOrReplace script to test the package names in TMDL view:
  python build_tmdl.py input.dax output.tmdl --prefix Colquida.Holidays.Colombia
"""
import re
import sys

args = sys.argv[1:]
daxlib = None
prefix_only = False
if "--prefix" in args:  # rename CO. to a prefix but keep createOrReplace (for testing in TMDL view)
    i = args.index("--prefix")
    daxlib, prefix_only = (args[i + 1], None), True
    args = args[:i] + args[i + 2:]
if "--daxlib" in args:
    i = args.index("--daxlib")
    daxlib = (args[i + 1], args[i + 2])
    args = args[:i] + args[i + 3:]
src, dst = args

lines = open(src, encoding="utf-8").read().splitlines()
start = next(i for i, l in enumerate(lines) if l.strip() == "DEFINE") + 1
end = next(i for i, l in enumerate(lines) if l.strip().startswith("EVALUATE"))
block = lines[start:end]


def rename(text):
    # CO.Something -> PackageId.Something (only identifiers that start with an uppercase letter)
    return re.sub(r"\bCO\.(?=[A-Z])", daxlib[0] + ".", text) if daxlib else text


funcs, doc, cur = [], [], None
for l in block:
    s = l.strip()
    m = re.match(r"FUNCTION\s+([\w.]+)\s*=\s*(.*)$", s)
    if s.startswith("///"):
        if cur:
            funcs.append(cur)
            cur = None
        doc.append(s)
    elif m:
        if cur:
            funcs.append(cur)
        cur = {"name": m.group(1), "doc": doc, "inline": m.group(2), "body": []}
        doc = []
    elif cur is not None:
        cur["body"].append(l)
if cur:
    funcs.append(cur)

if daxlib and not prefix_only:
    obj, body_ind, prop_ind, out = "", "\t\t", "\t", []
else:
    obj, body_ind, prop_ind, out = "\t", "\t\t\t", "\t\t", ["createOrReplace", ""]

for f in funcs:
    body = f["body"]
    while body and (not body[-1].strip() or body[-1].strip().startswith("//")):
        body.pop()  # trailing blank lines and section-header comments
    for d in f["doc"]:
        out.append(obj + rename(d))
    name = rename(f["name"])
    if f["inline"]:
        out.append(f"{obj}function '{name}' = {rename(f['inline'])}")
    else:
        out.append(f"{obj}function '{name}' =")
        for b in body:
            b2 = b[8:] if b.startswith(" " * 8) else b.lstrip()
            out.append((body_ind + rename(b2)) if b.strip() else "")
    if daxlib and not prefix_only:
        out.append("")
        out.append(f"{prop_ind}annotation DAXLIB_PackageId = {daxlib[0]}")
        out.append(f"{prop_ind}annotation DAXLIB_PackageVersion = {daxlib[1]}")
    out.append("")

open(dst, "w", encoding="utf-8", newline="\n").write("\n".join(out))
print(f"{len(funcs)} functions -> {dst}")
