"""Per stage: undefined names (pyflakes) and module.attr uses of mcp_magichour modules that the stage lacks."""
import ast, subprocess, sys
from pathlib import Path
root = Path(sys.argv[1]); pkg = root / "mcp_magichour"
mods = {p.stem: p for p in pkg.glob("*.py")}
defined = {}
for name, p in mods.items():
    t = ast.parse(p.read_text()); names = set()
    for n in ast.walk(t):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n in t.body: names.add(n.name)
    for n in t.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): names.add(n.name)
        elif isinstance(n, (ast.Assign, ast.AnnAssign)):
            for tg in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                for x in ast.walk(tg):
                    if isinstance(x, ast.Name): names.add(x.id)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            for a in n.names: names.add((a.asname or a.name).split(".")[0])
        elif isinstance(n, (ast.If, ast.Try)):
            for x in ast.walk(n):
                if isinstance(x, (ast.FunctionDef, ast.ClassDef)): names.add(x.name)
                if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store): names.add(x.id)
                if isinstance(x, (ast.Import, ast.ImportFrom)):
                    for a in x.names: names.add((a.asname or a.name).split(".")[0])
    defined[name] = names
bad = []
files = list(pkg.glob("*.py")) + list((root / "tests").glob("*.py"))
for p in files:
    t = ast.parse(p.read_text()); alias = {}
    for n in ast.walk(t):
        if isinstance(n, ast.ImportFrom) and (n.module or "").split(".")[-1] in ("", "mcp_magichour") or (isinstance(n, ast.ImportFrom) and n.level == 1 and not n.module):
            for a in n.names:
                if a.name in mods: alias[a.asname or a.name] = a.name
        if isinstance(n, ast.ImportFrom) and n.module and (n.module.startswith("mcp_magichour.") or n.level == 1):
            m = n.module.split(".")[-1]
            if m in mods:
                for a in n.names:
                    if a.name != "*" and a.name not in defined[m] and a.name not in mods:
                        bad.append(f"{p.relative_to(root)}:{n.lineno} imports {m}.{a.name}: missing")
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.name.startswith("mcp_magichour.") and a.asname: alias[a.asname] = a.name.split(".")[-1]
    for n in ast.walk(t):
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in alias:
            m = alias[n.value.id]
            if n.attr not in defined[m] and not n.attr.startswith("__"):
                bad.append(f"{p.relative_to(root)}:{n.lineno} uses {m}.{n.attr}: missing")
out = subprocess.run([sys.executable, "-m", "pyflakes", *map(str, files)], capture_output=True, text=True).stdout
und = [l for l in out.splitlines() if "undefined name" in l]
print("\n".join(sorted(set(bad)) + und) or "clean")
