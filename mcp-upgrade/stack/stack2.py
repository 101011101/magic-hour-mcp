"""Stacked PR trees from one final tree, by line.

Spec (a Python file):
  PRS    = [(slug, title), ...]                      PR k = index + 1
  FILES  = {path: k}                                 every changed path; the PR its lines go in by default
  UNITS  = {"path::Name": k, "path::Class.method": k} top-level units / class members of a NEW .py file
  RANGES = [(path, start_text, end_text, k)]          lines from the first line holding start_text to the next holding end_text
  LINES  = [(path, text, k)]                          in a CHANGED upstream file: the inserted line(s) holding text
  EDITS  = [(path, first_k, last_k, old, new)]        text replaced in the stage text of stages first_k..last_k
Stage k keeps each line whose PR <= k. In a changed upstream file, an insert keeps the old side
until its PR; a replace takes the PR of its first new line. The last stage must equal the final tree.
"""
import ast, difflib, importlib.util, sys
from pathlib import Path
BINARY = (".ttf", ".png", ".ico")


def unit_spans(src):
    """{name: (first_line, last_line)} 0-based inclusive, for top-level units and class members."""
    lines = src.splitlines(keepends=True)
    tree = ast.parse(src)
    spans, start, seen = {}, 0, set()
    def nm(node):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): return node.name
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name): return node.targets[0].id
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name): return node.target.id
        return f"{type(node).__name__}@{node.lineno}"
    for i, node in enumerate(tree.body):
        end = node.end_lineno if i < len(tree.body) - 1 else len(lines)
        name = nm(node)
        if name in seen: name = f"{name}@{node.lineno}"
        seen.add(name)
        spans[name] = (start, end - 1)
        if isinstance(node, ast.ClassDef):
            cut = None
            for j, b in enumerate(node.body):
                b0 = min([b.lineno] + [d.lineno for d in getattr(b, "decorator_list", [])]) - 1
                # leading blank and comment lines belong to the member
                while b0 - 1 >= node.lineno and (not lines[b0 - 1].strip() or lines[b0 - 1].strip().startswith("#")): b0 -= 1
                if cut is None: cut = b0
                b_end = node.body[j + 1].lineno - 1 if j < len(node.body) - 1 else end
                # the next member's leading lines are not ours
                nb = node.body[j + 1] if j < len(node.body) - 1 else None
                if nb is not None:
                    n0 = min([nb.lineno] + [d.lineno for d in getattr(nb, "decorator_list", [])]) - 1
                    while n0 - 1 >= node.lineno and (not lines[n0 - 1].strip() or lines[n0 - 1].strip().startswith("#")): n0 -= 1
                    b_end = n0
                spans[f"{name}.{nm(b)}"] = (b0, b_end - 1)
        start = end
    return spans


def line_prs_new(path, text, spec):
    n = len(text.splitlines(keepends=True))
    pr = [spec["FILES"][path]] * n
    lines = text.splitlines()
    if path.endswith(".py"):
        units = {k.split("::", 1)[1]: v for k, v in spec["UNITS"].items() if k.split("::", 1)[0] == path}
        if units:
            spans = unit_spans(text)
            for name in sorted(units, key=lambda u: u.count(".")):   # units first, then members
                if name not in spans: raise SystemExit(f"no unit {path}::{name}")
                a, b = spans[name]
                for i in range(a, b + 1): pr[i] = units[name]
    for p, s, e, k, *shift in spec["RANGES"]:   # shift: (lines added to the start, lines added to the end)
        if p != path: continue
        da, db = shift[0] if shift else (0, 0)
        a = next((i for i, l in enumerate(lines) if s in l), None)
        if a is None: raise SystemExit(f"range start not found: {path}: {s!r}")
        b = next((i for i in range(a, n) if e in lines[i]), None)
        if b is None: raise SystemExit(f"range end not found: {path}: {e!r}")
        for i in range(a + da, b + db + 1): pr[i] = k
    return pr


def stage_text(path, final, upstream, k, spec):
    if upstream is None:
        if spec["FILES"][path] > k and not any(p == path for p, *_ in spec["RANGES"]) and not any(u.startswith(path + "::") for u in spec["UNITS"]):
            return None
        lines = final.splitlines(keepends=True)
        prs = line_prs_new(path, final, spec)
        if min(prs) > k: return None
        out = "".join(l for l, p in zip(lines, prs) if p <= k)
    else:
        old, new = upstream.splitlines(keepends=True), final.splitlines(keepends=True)
        base = spec["FILES"][path]
        out = []
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
            if tag == "equal":
                out += old[i1:i2]; continue
            def pr_of(line):
                for p, t, kk in spec["LINES"]:
                    if p == path and t in line: return kk
                return None
            got = [pr_of(l) for l in new[j1:j2]]
            # a line with no match takes the PR of the matched line before it (or after it), else the file's PR
            known = [g for g in got if g is not None]
            fill, last = [], (known[0] if known else base)
            for g in got:
                last = g if g is not None else last
                fill.append(last)
            if tag == "insert":
                out += [l for l, kk in zip(new[j1:j2], fill) if kk <= k]
            else:
                kk = min(fill) if fill else base
                out += new[j1:j2] if kk <= k else old[i1:i2]
        out = "".join(out)
    for p, a, b, o, n in spec["EDITS"]:
        if p == path and a <= k <= b:
            if out.count(o) != 1: raise SystemExit(f"edit {path} stage {k}: {o!r} found {out.count(o)} times")
            out = out.replace(o, n)
    return out


def load(p):
    s = importlib.util.spec_from_file_location("spec", p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return {"PRS": m.PRS, "FILES": m.FILES, "UNITS": getattr(m, "UNITS", {}), "RANGES": getattr(m, "RANGES", []),
            "LINES": getattr(m, "LINES", []), "EDITS": getattr(m, "EDITS", [])}


def write_stage(spec, final, up, k, dest):
    """Write stage k's version of every spec path into dest (a checkout of upstream); remove absent files."""
    for path in spec["FILES"]:
        d = dest / path
        if path.endswith(BINARY):
            if spec["FILES"][path] <= k:
                d.parent.mkdir(parents=True, exist_ok=True); d.write_bytes((final / path).read_bytes())
            elif d.exists(): d.unlink()
            continue
        rd = lambda f: open(f, newline="").read()
        u = rd(up / path) if (up / path).exists() else None
        t = stage_text(path, rd(final / path), u, k, spec)
        if t is None:
            if d.exists(): d.unlink()
        else:
            d.parent.mkdir(parents=True, exist_ok=True)
            with open(d, "w", newline="") as fh: fh.write(t)


if __name__ == "__main__":
    spec = load(sys.argv[1]); final, up, dest, k = Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]), int(sys.argv[5])
    write_stage(spec, final, up, k, dest)
