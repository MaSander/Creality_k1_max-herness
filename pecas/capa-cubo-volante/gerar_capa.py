"""Capa do cubo do volante: peça de revolução, oca, aberta na base e fechada no topo
com 6 furos de parafuso e um furo central.

Medidas em uso (h = altura a partir da base aberta):
  base Ø85 reta por 15 mm -> transição suave (curva cosseno, <= 45°) até Ø70
  -> afunila até Ø68 no topo (h = 85). Teto fechado com furo central e 6 furos.
Impressão: de cabeça para baixo (teto na mesa). O STL sai nessa orientação.

Uso: uv run gerar_capa.py [--versao 1] [--saida pasta]
"""
import argparse
import math
from pathlib import Path

import numpy as np
import manifold3d as m3d
import trimesh

P = dict(
    altura=85.0,
    d_base=85.0,          # diâmetro da base (aberta)
    h_base_reta=15.0,     # trecho reto da base
    d_corpo=70.0,         # diâmetro depois da transição
    d_topo=68.0,          # diâmetro no topo
    h_transicao=16.0,     # altura da transição 85 -> 70 (cosseno; inclinação máx ~36°)
    parede=3.0,
    teto=5.0,
    furo_central=40.0,    # medida nominal
    furo_parafuso=7.0,    # medida nominal
    n_parafusos=6,
    pcd=53.0,             # 46 mm entre bordas internas de furos opostos + 7 mm
    comp_furo=0.2,        # furo vertical sai menor: soma no diâmetro
    r_borda_mesa=3.0,     # arredondamento da aresta externa do teto (lado da mesa), limitado a 45°
    r_fillet_interno=3.0, # concordância teto/parede por dentro
    r_bordas=1.2,         # arredondamento das demais arestas (borda da base, furo central)
    seg=256,
)


def raio_externo(h, p):
    """Raio externo em função de h (em uso), sem o arredondamento do topo."""
    rb, rc, rt = p["d_base"] / 2, p["d_corpo"] / 2, p["d_topo"] / 2
    h1 = p["h_base_reta"]
    h2 = h1 + p["h_transicao"]
    if h <= h1:
        return rb
    if h <= h2:
        t = (h - h1) / p["h_transicao"]
        return rc + (rb - rc) * (1 + math.cos(math.pi * t)) / 2
    return rc + (rt - rc) * (h - h2) / (p["altura"] - h2)


def contorno_externo(p, h_ini):
    H = p["altura"]
    r = p["r_borda_mesa"]
    hc = H - r                       # centro do arco
    pts = [(0.0, h_ini), (p["d_base"] / 2, h_ini)]
    for h in np.linspace(h_ini, hc, 300)[1:]:
        pts.append((raio_externo(h, p), h))
    rc = raio_externo(hc, p) - r
    for th in np.linspace(0, math.pi / 4, 24)[1:]:
        pts.append((rc + r * math.cos(th), hc + r * math.sin(th)))
    x1, h1 = pts[-1]
    pts.append((x1 - (H - h1), H))   # reta a 45° até a face do teto
    pts.append((0.0, H))
    return pts


def secao(pts):
    a = np.array(pts)
    area = 0.5 * np.sum(a[:, 0] * np.roll(a[:, 1], -1) - np.roll(a[:, 0], -1) * a[:, 1])
    if area < 0:
        a = a[::-1]
    return m3d.CrossSection([a.tolist()])


def retangulo(x0, y0, x1, y1):
    return m3d.CrossSection([[[x0, y0], [x1, y0], [x1, y1], [x0, y1]]])


def gerar(p):
    R = m3d.JoinType.Round
    H = p["altura"]
    externo = secao(contorno_externo(p, 0.0))
    externo_ext = secao(contorno_externo(p, -10.0))
    cav = externo_ext.offset(-p["parede"], R, 2.0, 64) ^ retangulo(-1, -20, 100, H - p["teto"])
    f = p["r_fillet_interno"]
    cav = cav.offset(-f, R, 2.0, 64).offset(f, R, 2.0, 64)
    r_furo = (p["furo_central"] + p["comp_furo"]) / 2
    perfil = externo - cav - retangulo(-1, -20, r_furo, H + 10)
    b = p["r_bordas"]
    perfil = perfil.offset(-b, R, 2.0, 64).offset(b, R, 2.0, 64).simplify(0.005)

    corpo = m3d.Manifold.revolve(perfil, p["seg"])
    # furos dos parafusos
    rf = (p["furo_parafuso"] + p["comp_furo"]) / 2
    for i in range(p["n_parafusos"]):
        a = 2 * math.pi * i / p["n_parafusos"]
        cil = m3d.Manifold.cylinder(p["teto"] + 20, rf, rf, 64).translate(
            [p["pcd"] / 2 * math.cos(a), p["pcd"] / 2 * math.sin(a), H - p["teto"] - 10])
        corpo = corpo - cil
    # orientação de impressão: teto na mesa
    corpo = corpo.rotate([180, 0, 0]).translate([0, 0, H])
    return corpo


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--versao", type=int, default=1)
    ap.add_argument("--saida", default=str(Path(__file__).parent))
    a = ap.parse_args()
    m = gerar(P)
    if m.status() != m3d.Error.NoError:
        raise SystemExit(f"erro manifold: {m.status()}")
    malha = m.to_mesh()
    tm = trimesh.Trimesh(np.asarray(malha.vert_properties)[:, :3], np.asarray(malha.tri_verts))
    if not tm.is_watertight or not tm.is_volume or len(tm.split()) != 1:
        raise SystemExit("malha aberta, invertida ou com mais de um corpo")
    out = Path(a.saida) / f"capa_cubo_volante_v{a.versao}.stl"
    tm.export(out)
    print(out, "volume", round(tm.volume / 1000, 2), "cm3", "caixa", np.round(tm.extents, 2))


if __name__ == "__main__":
    main()
