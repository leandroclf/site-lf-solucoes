#!/usr/bin/env python3
"""Run every gate that needs neither Docker nor a browser."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PYTHON = (sys.executable, "-B")
GATES = {
    "estrutura": (*PYTHON, "scripts/validate_site_structure.py"),
    "catálogo": (*PYTHON, "scripts/build_product_catalog.py", "--check"),
    "navegação do catálogo": (*PYTHON, "scripts/verify_public_catalog.py", "--local"),
    "accountability": (*PYTHON, "scripts/validate_product_accountability_gate.py"),
    "qualidade": (*PYTHON, "scripts/quality_smoke.py"),
    "segurança": (*PYTHON, "scripts/security_smoke.py"),
    "budgets": (*PYTHON, "scripts/budget_check.py"),
    "testes Python": (*PYTHON, "-m", "unittest", "discover", "-s", "scripts", "-p", "test_*.py"),
    "testes JavaScript": ("node", "--test", *sorted(str(p.relative_to(ROOT)) for p in ROOT.glob("scripts/test_*.mjs"))),
    "build": (*PYTHON, "scripts/build_cloudflare_pages.py"),
    **{f"sintaxe {path}": ("node", "--check", path)
       for path in ("script.js", "dashboards/script.js", "scripts/analytics.js", "scripts/api-sandbox.js",
                    "scripts/console-openalex.js", "scripts/console-wikidata.js", "scripts/browser_check.mjs",
                    "serverless/cloudflare-worker-template.js", "serverless/proposal-value-worker.js")},
}


def main():
    failed = []
    for name, command in GATES.items():
        result = subprocess.run(command, cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        print(("OK    " if result.returncode == 0 else "FALHA ") + name)
        if result.returncode:
            failed.append(name)
            print(result.stdout)
    print(f"gates={len(GATES)} falhas={len(failed)}" + (": " + ", ".join(failed) if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
