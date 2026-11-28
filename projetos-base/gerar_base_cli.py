"""Gera um projeto-base PROVISÓRIO pela linha de comando do Creality Print (macOS), para quando
ainda não há um projeto-base salvo pelo programa (veja o README desta pasta).

Monta os três presets com a herança resolvida (máquina e processo de fábrica do bico 0,6 e o
PETG MASTERPRINT do repositório), grava em <pasta>/{machine,process,filament}.json e imprime o
comando do Creality Print que gera o projeto com um cubo. Usado em 27/11/2026 para
`base_0.6_PETG-MASTERPRINT.3mf`.

Uso (da raiz do repositório):
  uv run projetos-base/gerar_base_cli.py <pasta>
"""
import json
import sys
from pathlib import Path

R = Path("/Applications/Creality Print.app/Contents/Resources/profiles/Creality")
MAQUINA = "Creality K1 Max 0.6 nozzle"
PROCESSO = "0.30mm Standard @Creality K1 Max 0.6 nozzle"
FILAMENTO = Path(".claude/perfis/creality-print/filament/PETG MASTERPRINT.json")


def carrega(tipo, nome):
    return json.loads((R / tipo / f"{nome}.json").read_text())


def resolve(tipo, d):
    cadeia = [d]
    while cadeia[-1].get("inherits"):
        cadeia.append(carrega(tipo, cadeia[-1]["inherits"]))
    out = {}
    for c in reversed(cadeia):
        out.update(c)
    out.pop("inherits", None)
    return out, [c.get("name") for c in cadeia]


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    m, c1 = resolve("machine", carrega("machine", MAQUINA))
    p, c2 = resolve("process", carrega("process", PROCESSO))
    f, c3 = resolve("filament", json.loads(FILAMENTO.read_text()))
    print("máquina:", c1); print("processo:", c2); print("filamento:", c3)
    f["compatible_printers"] = [MAQUINA]          # o preset do repositório é do bico 0,4
    m["from"] = p["from"] = "system"; f["from"] = "User"
    for nome, d in (("machine", m), ("process", p), ("filament", f)):
        (out / f"{nome}.json").write_text(json.dumps(d, indent=1, ensure_ascii=False))
    print(f"""
Depois, com um cubo.stl na pasta:
  cd {out}
  "/Applications/Creality Print.app/Contents/MacOS/CrealityPrint" --load-settings "machine.json;process.json" \\
      --load-filaments "filament.json" --arrange 1 --ensure-on-bed --outputdir . --export-3mf base.3mf cubo.stl""")
