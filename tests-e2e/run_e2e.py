#!/usr/bin/env python3
"""Harness de validação da skill refactor-arch.

Dois modos:

    python tests-e2e/run_e2e.py --reset [--tool claude|gemini]
        Prepara o "DEPOIS": apaga tests-e2e/outputs/, recria a partir de
        tests-e2e/inputs/ (pristino) e instala a skill em cada projeto.
        Depois disto, rode /refactor-arch em cada outputs/<projeto>.

    python tests-e2e/run_e2e.py
        Valida os projetos refatorados em tests-e2e/outputs/: para cada um,
        instala deps, SOBE a app numa PORTA EXCLUSIVA e faz o probe HTTP.
        Rota pública -> 200; rota protegida -> 401. Sai != 0 se algo falhar.

Cada projeto sobe numa porta física distinta (5001/5002/5003) para evitar o
"orfanato de porta": um processo antigo preso na porta faria o probe do projeto
seguinte bater no app errado (falso positivo). Cada app é iniciado no seu próprio
process group; ao final matamos o grupo inteiro (os.killpg), o que encerra também
os filhos do reloader do Flask.
"""

import argparse
import os
import shutil
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HARNESS_DIR = Path(__file__).resolve().parent
ROOT = HARNESS_DIR.parent
INPUTS = HARNESS_DIR / "inputs"
OUTPUTS = HARNESS_DIR / "outputs"

# Config por projeto. "protected" é (metodo, rota, status_esperado) ou None.
PROJECTS = [
    {
        "name": "code-smells-project",
        "kind": "python",
        "port": 5001,
        "public": "/produtos",
        "protected": None,
    },
    {
        "name": "ecommerce-api-legacy",
        "kind": "node",
        "port": 5002,
        "public": "/api/courses",
        "protected": ("GET", "/api/admin/financial-report", 401),
    },
    {
        "name": "task-manager-api",
        "kind": "python",
        "port": 5003,
        "public": "/tasks",
        "protected": ("POST", "/tasks", 401),
    },
]


def http_status(url, method="GET"):
    """Retorna o código HTTP (ou 0 se a conexão falhar)."""
    data = b"{}" if method != "GET" else None
    req = urllib.request.Request(
        url, method=method, data=data, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=3) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        return exc.code
    except Exception:
        return 0


def install_deps(kind, project_dir):
    if kind == "python":
        subprocess.run(
            [sys.executable, "-m", "venv", ".venv"],
            cwd=project_dir,
            capture_output=True,
        )
        pip = project_dir / ".venv" / "bin" / "pip"
        python = project_dir / ".venv" / "bin" / "python"
        subprocess.run(
            [str(pip), "install", "-q", "-r", "requirements.txt"],
            cwd=project_dir,
            capture_output=True,
        )
        if (project_dir / "seed.py").exists():
            subprocess.run(
                [str(python), "seed.py"], cwd=project_dir, capture_output=True
            )
    else:
        subprocess.run(
            ["npm", "install", "--silent"], cwd=project_dir, capture_output=True
        )


def boot_command(kind, project_dir, port):
    env = {**os.environ, "PORT": str(port), "FLASK_DEBUG": "0"}
    if kind == "python":
        return [str(project_dir / ".venv" / "bin" / "python"), "app.py"], env
    return ["node", "src/app.js"], env


def validate_project(project):
    name, kind, port = project["name"], project["kind"], project["port"]
    project_dir = OUTPUTS / name
    if not project_dir.is_dir():
        print(
            f"[{name}] FALHOU: outputs/{name} não existe (rode --reset e a skill antes)"
        )
        return False

    print(f"==> [{name}] deps + boot (porta {port}) + probe")
    install_deps(kind, project_dir)

    command, env = boot_command(kind, project_dir, port)
    base = f"http://127.0.0.1:{port}"
    log = open(f"/tmp/refarch-{name}.log", "w")
    # start_new_session=True -> novo process group; permite matar a árvore inteira depois.
    proc = subprocess.Popen(
        command,
        cwd=project_dir,
        env=env,
        stdout=log,
        stderr=log,
        start_new_session=True,
    )

    ok = True
    try:
        for _ in range(40):  # espera a app subir (até ~20s)
            if http_status(base + project["public"]) != 0:
                break
            time.sleep(0.5)

        code = http_status(base + project["public"])
        if code == 200:
            print(f"    [{name}] rota pública {project['public']} -> 200 (OK)")
        else:
            print(
                f"    [{name}] rota pública {project['public']} -> {code} (esperado 200) FALHOU"
            )
            ok = False

        if project["protected"]:
            method, route, expected = project["protected"]
            code = http_status(base + route, method=method)
            if code == expected:
                print(
                    f"    [{name}] rota protegida {method} {route} -> {code} (OK, exige auth)"
                )
            else:
                print(
                    f"    [{name}] rota protegida {method} {route} -> {code} (esperado {expected}) FALHOU"
                )
                ok = False
    finally:
        try:
            os.killpg(
                os.getpgid(proc.pid), signal.SIGKILL
            )  # mata o process group inteiro
        except Exception:
            pass
        proc.wait()
        log.close()
    return ok


def reset(tool):
    print(
        f"==> Recriando tests-e2e/outputs/ a partir de inputs/ + instalando a skill ({tool})…"
    )
    if OUTPUTS.exists():
        shutil.rmtree(OUTPUTS)
    OUTPUTS.mkdir(parents=True)
    for project in PROJECTS:
        name = project["name"]
        shutil.copytree(INPUTS / name, OUTPUTS / name)
        subprocess.run(
            [
                "bash",
                str(ROOT / "install-skill.sh"),
                str(OUTPUTS / name),
                "--tool",
                tool,
                "--force",
            ],
            capture_output=True,
        )
        print(f"    - {name}: copiado + skill instalada")
    print(
        "OK. Rode /refactor-arch em cada outputs/<projeto>; depois: python tests-e2e/run_e2e.py"
    )


def main():
    parser = argparse.ArgumentParser(description="Harness E2E da skill refactor-arch")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="recria outputs/ a partir de inputs/ + instala a skill",
    )
    parser.add_argument("--tool", default="claude", choices=["claude", "gemini"])
    args = parser.parse_args()

    if args.reset:
        reset(args.tool)
        return 0

    fails = sum(0 if validate_project(p) else 1 for p in PROJECTS)
    print()
    if fails == 0:
        print(
            "E2E OK: 3/3 projetos sobem e respondem corretamente (rota pública 200, rota protegida 401)."
        )
        return 0
    print(
        f"E2E FALHOU: {fails} projeto(s) com problema. Veja /tmp/refarch-<projeto>.log"
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
