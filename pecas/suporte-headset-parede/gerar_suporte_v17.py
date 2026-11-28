"""Suporte de parede para headset (Logitech PRO X 2), v17: berço solto da parede, base única em amêndoa, articulações sorteadas, mic num galho solto e centrado.

Diferenças para o `gerar_suporte.py` (v12): não há placa; o berço é um oval simétrico (as duas
pontas iguais, com trava), começa a `z_tras` mm da parede e tem a curva do arco do fone medido
(110 x 40 mm por dentro, raio ~58: berço com raio 57). Ele só se liga à parede por tendões que
nascem de três pés separados (dois do meio e o do tronco do mic); cada pé começa numa borda fina
e engrossa até virar o tendão. O trecho de trás do berço fica em balanço: precisa de suporte.

v14 (depois da impressão da v13 em PETG, bico 0,6): as articulações voltam ao desenho de osso
(grossas nas juntas, finas no meio do vão); os dois braços do tronco do mic nascem do pé, um de
cada lado do encaixe, mais grossos, e cada um recebe um reforço que sobe do tendão do meio e se
funde a ele num nó; o bolso do conector do mic tem mais folga e foi girado 180° (ponta redonda
para baixo, em uso).

v15: só as articulações mudam. Em vez de pontos escolhidos à mão (que saíam espelhados), cada pé
vira um tronco que se bifurca em alturas sorteadas (`semente_ramos`), com número diferente de
ramos de cada lado, sempre dentro do limite de balanço e fora do corredor do mic.
Cada trecho da árvore é um membro só (tronco até a forquilha, depois os ramos), para a espessura
não somar onde os caminhos coincidem, e os ramos saem da forquilha em direções bem abertas.
O pé de baixo vira um tronco único: o encaixe do mic fica na parte de baixo dele, e a bifurcação
acontece mais à frente, depois da boca do encaixe.

v16: sai o pé de baixo (com o tronco, os braços e os reforços). Ficam os dois pés do meio; cada
árvore ganha um ramo longo até a metade da frente do berço. O mic passa para um galho que nasce
do pé direito e termina numa ponta solta, só com o furo do P2 (sem bolso do conector).
Revisão: o galho do mic nasce do tronco do pé direito (não da parede) e engrossa de forma
contínua até a ponta; cada ramo se abre em dedos ao chegar no berço; os pés ficam 10 mm mais
baixos em relação ao berço, para os ramos terem mais caminho.

v17: mudam a base, o mic e, de leve, os furos do berço (as árvores são as da v16).
- Base: os dois pés nascem de uma base única em amêndoa de pé (pontas em cima e embaixo), mais
  estreita que os pés: junto à parede ela apara a parte de fora deles, e do anel para cima eles
  voltam à forma da v16. A membrana da base é baixa e inteira (sem furos).
- Mic: uma terceira raiz nasce no centro, acima dos pés. Dela sai a articulação do mic, que desce
  enquanto avança (grossa na raiz, afinando, e engrossando de novo sem emenda até a ponta), com o
  furo do P2 no centro da peça. Do meio dela saem dois ramos que se emendam nas árvores.
- Apoio do mic: um pé pequeno no centro, na parte de baixo da base, com uma articulação que sobe
  em arco e se funde por baixo ao tubo (o tubo fica preso por cima e por baixo).
- Berço: furos orgânicos um pouco maiores (fibras e pontes mais finas), no mesmo desenho.

Sistema de coordenadas = orientação de impressão:
  X = horizontal ao longo da parede, Y = para cima (em uso), Z = saindo da parede
  (na impressão, Z é a altura: a placa fica deitada na mesa).

Uso:  uv run pecas/suporte-headset-parede/gerar_suporte_v17.py [--versao 17] [--semente 3] [--passo 0.6]
"""
import argparse
import math
import time
from pathlib import Path

import numpy as np
import manifold3d as m3d
import trimesh

# ---------------------------------------------------------------- parâmetros
P = dict(
    raio_arco=57.0,        # berço convexo; arco do fone medido: 110 x 40 mm por dentro (raio ~58)
    z_tras=10.0,           # ponta de trás do berço (vão até a parede)
    r_pe=9.0,              # raio da concordância côncava dos pés
    labio_pe=1.5,          # espessura da borda dos pés
    x_trilho=29.0,         # trilhos laterais do berço em x = ±x_trilho (largura útil ~ 2*(x+r))
    y_topo_berco=31.0,     # topo do berço (x=0) em Y, relativo à placa
    z_berco_ini=38.0,      # início da área de apoio (distância da parede)
    z_berco_fim=84.0,      # fim da área plana (depois a rampa da trava)
    z_ponta=92.0,          # ponta arredondada (fim do berço)
    z_curva=50.0,          # onde o berço começa a fechar em curva elíptica até a ponta
    alt_labio=8.5,         # quanto a trava sobe acima do berço
    r_trilho=1.6,          # raio dos trilhos do berço (finos; na parede alargam)
    esp_placa=4.0,         # espessura da placa
    chanfro_base=0.5,      # chanfro da aresta na mesa
    k_mistura=2.0,         # suavidade das junções 3D (mm); 2,6 até a v14 (deixava os ramos colados)
    inclinacao_max=0.84,   # tangente máxima em relação a Z (0,84 ≈ 40°)
    # berço arredondado (lâmina curva contínua com forames)
    esp_berco=3.0,         # espessura da lâmina do berço
    baixa_trilho_C=2.0,    # trilhos internos um pouco abaixo da lâmina (topo liso)
    # berço em feixe de tendões: cordões que correm da parede à ponta (assimétricos, por baixo
    # da lâmina) e fibras separadas por vazios em fuso, alinhados ao fluxo do feixe
    cordoes=(-0.56, -0.13, 0.38),   # posição dos cordões na largura do berço (-1 = borda E, +1 = D)
    r_cordao=1.4,          # raio dos cordões
    onda_cordao=1.6,       # quanto os cordões serpenteiam (mm)
    fibras=(-0.78, -0.34, 0.12, 0.69),   # fibras finas da lâmina, entre os cordões (mesma escala)
    fibra_larg=1.5,        # largura das fibras finas (1,9 até a v16: furos do berço um pouco maiores)
    fuso_comp=(13.0, 22.0),  # comprimento dos vazios em fuso (sorteado nesta faixa)
    fuso_ponte=2.2,        # material entre dois vazios seguidos (2,6 até a v16)
    semente_ramos=3,       # semente da ramificação das articulações (v15)
    semente=11,            # semente do desenho (muda a distribuição dos vazios e das ondas)
    # encaixe do microfone (plugue P2 macho, Ø 3,5 mm)
    furo_p2=3.7,           # Ø do furo do plugue (sai ~0,1-0,2 menor impresso: ajuste justo)
    prof_p2=17.5,          # profundidade do furo do plugue (P2 tem ~14-15 mm; o fundo arredonda ~1,5)
    # bloco do conector do mic: 7 x 9,45 mm, uma ponta redonda concêntrica ao P2, 14,5 mm de altura
    bloco_larg=7.0,
    bloco_comp=9.45,
    bloco_alt=14.5,
    folga_bloco=0.40,      # folga por lado no bolso (0,25 ficou apertado em PETG no bico 0,6)
    bolso_prof=0.0,        # v16: sem bolso; o conector encosta na ponta do galho
    mic_boca=(0.0, -27.2, 69.2),   # centro da boca do furo do P2: no centro da peça (v17)
    apoio_mic=(0.0, -47.0, 51.5),  # pé pequeno que escora o tubo do mic: x, y na parede e z onde chega ao tubo
    curva_mic=16.0,        # comprimento (em z) da curva que leva a articulação do mic ao eixo do furo
    amendoa=(28.0, 37.0, -21.0),   # base em amêndoa de pé: meia-largura (x), meia-altura (y), centro em y
    alt_membrana=3.5,      # até onde a membrana da base sobe em concordância; acima disso fecha depressa
    raiz_mic=(0.0, 2.0, 8.5),      # terceira raiz, de onde sai a articulação do mic: centro x, y e raio
    desce_pes=10.0,        # quanto os pés ficam mais baixos (em y) que na v15
    r_ponta_mic=5.0,       # raio da ponta do galho em volta do furo
    # o encaixe fica embutido no tronco que nasce do apoio de baixo e se bifurca
    mic_elev=8.0,          # elevação do eixo do encaixe/tronco (graus acima da horizontal, em uso; era 22 até a v13)
    mic_fundo=(0.0, -36.0, 1.4),  # fundo do furo do P2 (1,4 mm de piso até a face da parede)
    r_tronco_mic=5.6,      # raio do tronco em volta do furo do P2
)
TG = P["inclinacao_max"]
DEPURAR = False


# ---------------------------------------------------------------- curvas
def catmull(pts, n=48):
    pts = np.asarray(pts, float)
    ext = np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]])
    out = []
    segs = len(pts) - 1
    for i in range(segs):
        p0, p1, p2, p3 = ext[i:i + 4]
        for t in np.linspace(0, 1, max(4, n // segs), endpoint=(i == segs - 1)):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    return np.array(out)


def y_arco(x):
    R = P["raio_arco"]
    return P["y_topo_berco"] - (R - math.sqrt(R * R - x * x))


def perfil_osso(n, ra, rm, rb, pe=0.0):
    """Afinamento contínuo de ra para rb (sem caroços); 'pe' alarga só o início, onde o membro
    nasce da placa. O engrossamento nas junções vem só da fusão suave entre membros."""
    t = np.linspace(0, 1, n)
    s = t * t * (3 - 2 * t)
    return ra + (rb - ra) * s + pe * np.exp(-(t / 0.12) ** 2)


class Estrutura:
    def __init__(self):
        self.membros = []   # (nome, pts, raios)

    def add(self, nome, pts, rad, conferir=True, grupo="livre"):
        pts = np.asarray(pts, float)
        if conferir:
            d = np.diff(pts, axis=0)
            lat = np.hypot(d[:, 0], d[:, 1])
            dz = d[:, 2]
            ok = (dz > 1e-6) & (lat <= (TG + 0.03) * dz)
            if not ok.all():
                i = int(np.argmin(ok))
                raise ValueError(f"membro '{nome}' passa do limite de balanço perto de z={pts[i, 2]:.1f} "
                                 f"(tangente {lat[i] / max(dz[i], 1e-9):.2f})")
        self.membros.append((nome, pts, np.asarray(rad, float), grupo))
        return pts

    def reto(self, nome, a, b, ra, rm, rb, bow=(0, 0), n=40, pe=0.0):
        a, b = np.asarray(a, float), np.asarray(b, float)
        t = np.linspace(0, 1, n)
        for fator in (1.0, 0.6, 0.3, 0.0):       # curvatura orgânica, reduzida se passar do limite
            pts = a + (b - a) * t[:, None]
            pts[:, 0] += fator * bow[0] * np.sin(math.pi * t)
            pts[:, 1] += fator * bow[1] * np.sin(math.pi * t)
            try:
                return self.add(nome, pts, perfil_osso(n, ra, rm, rb, pe))
            except ValueError:
                if fator == 0.0:
                    raise


def ponto_em_z(pts, z):
    i = np.searchsorted(pts[:, 2], z)
    i = min(max(i, 1), len(pts) - 1)
    a, b = pts[i - 1], pts[i]
    t = (z - a[2]) / max(b[2] - a[2], 1e-9)
    return a + (b - a) * min(max(t, 0), 1)


def alcance(p, trilho, z_max, desloc_y=0.0, folga=0.95):
    """Primeiro ponto do trilho (deslocado em y) que se alcança de p sem passar do limite."""
    for z in np.arange(p[2] + 3, z_max, 0.5):
        q = ponto_em_z(trilho, z) + np.array([0, desloc_y, 0])
        lat = math.hypot(q[0] - p[0], q[1] - p[1])
        if lat <= TG * folga * (q[2] - p[2]):
            return q
    return None


def estrutura():
    """Monta a estrutura como caminhos contínuos: cada tendão nasce na placa, sobe e se funde a um
    trilho do berço, acompanhando-o até sumir dentro dele. Não há emendas no meio do vão; os
    engrossamentos aparecem só onde dois caminhos se encontram."""
    E = Estrutura()
    r = P["r_trilho"]
    zb0, zp, lab = P["z_berco_ini"], P["z_ponta"], P["alt_labio"]
    xt = P["x_trilho"]
    rng = np.random.default_rng(P["semente"])
    trilhos, raios = {}, {}
    z_pt = zp - r
    z_t0 = P["z_tras"] + r
    y_ponta = y_arco(0) - r - P["baixa_trilho_C"] + lab

    def trilho(nome, u, rr, real=True, onda=0.0):
        """Linha de fluxo do berço na fração u da largura: sai da ponta de trás, abre em elipse,
        corre pelo arco e fecha em elipse até a ponta da frente (as duas pontas são iguais)."""
        x = u * xt
        yc = y_arco(x) - rr - (0.0 if abs(u) > 0.999 else P["baixa_trilho_C"])
        zm, Rz = (z_t0 + z_pt) / 2, (z_pt - z_t0) / 2
        ctrl = []
        for th in np.radians([-90, -82, -70, -54, -36, -18, 0, 18, 36, 54, 70, 82, 90]):
            ctrl.append((math.cos(th) * x, yc + (y_ponta - yc) * (1 - math.cos(th)), zm + Rz * math.sin(th)))
        pts = catmull(ctrl, 160)
        pts[:, 2] = np.maximum.accumulate(pts[:, 2]) + np.arange(len(pts)) * 1e-7   # z crescente
        z = pts[:, 2]
        if onda:
            fase, lam = rng.uniform(0, 2 * math.pi), rng.uniform(38, 55)
            pts[:, 0] += (onda * np.sin(2 * math.pi * z / lam + fase)
                          * np.clip((z - z_t0 - 8) / 14, 0, 1) * np.clip((z_pt - 10 - z) / 14, 0, 1))
        rad = rr + (r + 0.8 - rr) * (np.exp(-((z - z_pt) / 5.0) ** 2) + np.exp(-((z - z_t0) / 5.0) ** 2))
        trilhos[nome], raios[nome] = pts, rad
        if real:
            # No fecho os trilhos correm quase na horizontal (na impressão), mas por dentro da
            # lâmina, que os sustenta; quem confere o balanço real é a análise da malha final.
            E.add(f"trilho {nome}", pts, rad, grupo="trilho", conferir=False)

    trilho("L", -1.0, r); trilho("R", 1.0, r)             # bordas (ossos)
    trilho("C", 0.0, r, real=False)                       # só referência da superfície
    E.cordoes = []
    for i, u in enumerate(P["cordoes"]):                  # cordões (tendões) assimétricos
        trilho(f"T{i + 1}", u, P["r_cordao"], onda=P["onda_cordao"])
        E.cordoes.append(f"T{i + 1}")
    E.trilhos, E.raios = trilhos, raios

    def caminho(nome, ini, alvo, r0, r1, pe=0.0, rm=None, no=None):
        """Tendão contínuo: passa pelos pontos 'ini', alcança o trilho 'alvo' por baixo (dentro do
        limite de balanço) e segue junto dele, afinando até sumir dentro do trilho."""
        tr, rr = trilhos[alvo], raios[alvo]
        p = np.asarray(ini[-1], float)
        for folga in (0.97, 0.92, 0.86, 0.80, 0.74, 0.68):
            off = float(np.interp(p[2] + 25, tr[:, 2], rr)) + 1.0
            q = alcance(p, tr, zp - 4, -off, folga)
            if q is None:
                continue
            na_ponta = q[2] > z_pt - 14.0
            if na_ponta:
                # No fecho do berço o trilho vira para dentro: uma cauda passaria reto e criaria uma
                # "orelha". Aqui o tendão termina dentro do trilho, mirando o eixo dele.
                qc = alcance(p, tr, zp - 4, -0.4 * (off - 1.0), folga)
                q = qc if qc is not None else q           # se não alcança o eixo, termina logo abaixo
                pts = catmull([*ini, q], 110)
                iq = len(pts) - 1
            else:
                cauda_mm = 12.0
                q1 = ponto_em_z(tr, q[2] + cauda_mm / 2) - np.array([0, 0.45 * off, 0])
                q2 = ponto_em_z(tr, q[2] + cauda_mm)
                pts = catmull([*ini, q, q1, q2], 110)
                iq = int(np.argmin(np.linalg.norm(pts - q, axis=1)))
            d = np.diff(pts[:iq + 1], axis=0)
            incl = np.hypot(d[:, 0], d[:, 1]) / np.maximum(d[:, 2], 1e-9)
            if DEPURAR:
                print(f"  {nome}: folga {folga:.2f} -> junta em z={q[2]:.1f}, inclinação máx {incl.max():.2f} "
                      f"em z={pts[int(np.argmax(incl)), 2]:.1f}")
            if (d[:, 2] > 1e-6).all() and (incl <= TG + 0.03).all():
                break
        else:
            if DEPURAR: print('FALHA', nome)
            raise ValueError(f"tendão '{nome}' não alcança o trilho {alvo} dentro do limite de balanço")
        sc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        t = np.clip(sc / sc[iq], 0, 1); t = t * t * (3 - 2 * t)
        if na_ponta:
            r1 = min(r1, 1.4)                                 # cabe dentro do trilho
        if rm is None:
            rad = r0 + (r1 - r0) * t
        else:        # osso: grosso nas duas juntas (r0 e r1), fino no meio do vão (rm)
            tl = np.clip(sc / sc[iq], 0, 1)
            rad = rm + (r0 - rm) * np.exp(-(tl / 0.25) ** 2) + (r1 - rm) * np.exp(-((1 - tl) / 0.2) ** 2)
        rad = rad + pe * np.exp(-(sc / (0.12 * sc[iq])) ** 2)
        if no is not None:      # nó onde outro membro se funde a este (z, quanto engrossa)
            rad = rad + no[1] * np.exp(-((pts[:, 2] - no[0]) / 5.0) ** 2)
        cauda = np.clip((sc - sc[iq]) / max(sc[-1] - sc[iq], 1e-6), 0, 1)
        rad = rad * (1 - cauda) + 0.5 * cauda                 # some dentro do trilho (sem calombo)
        E.add(nome, pts, rad, conferir=False)
        if not na_ponta:
            # A chegada se espalha: dois dedos saem do ramo um pouco antes do berço e abrem para
            # os lados e para a frente, por baixo da lâmina (se não couber no limite, fica sem).
            ib = int(np.searchsorted(sc, sc[iq] - U(6.0, 9.0)))
            pb = pts[ib]
            for lado in (-1.0, 1.0):
                zt = q[2] + U(7.0, 13.0)
                linha = ponto_em_z(tr, zt)
                # o dedo termina embaixo da linha cheia vizinha (cordão, fibra ou borda), nunca de um vazio
                viz = [float(np.interp(zt, lz, lx)) for lz, lx, _ in linhas_berco(E)]
                viz = [x for x in viz if 3.0 <= lado * (x - linha[0]) <= 10.0]
                if not viz:
                    continue
                xd = min(viz, key=lambda x: abs(x - linha[0]))
                larg = abs(ponto_em_z(trilhos["L"], zt)[0]) - 0.8
                xd = float(np.clip(xd, -larg, larg))
                ys, tb, _ = lamina(np.array([[xd]]), np.array([[zt]]), E)   # encosta por baixo da lâmina
                alvo_d = np.array([xd, float(ys[0, 0] - tb[0, 0]) + 0.8, zt])
                meio_d = (pb + alvo_d) / 2 + np.array([lado * 0.8, -0.6, 0.0])
                dedo = catmull([tuple(pb), tuple(meio_d), tuple(alvo_d), tuple(alvo_d + np.array([0.0, 0.6, 3.0]))], 30)
                try:
                    E.add(f"{nome} (dedo)", dedo, np.linspace(float(rad[ib]) * 0.8, 1.4, len(dedo)))
                except ValueError:
                    pass
        return pts

    # O tronco único é o próprio corpo do encaixe do mic: segue o eixo do encaixe desde a placa.
    th = math.radians(P["mic_elev"])
    a = np.array([0.0, math.sin(th), math.cos(th)])
    T = np.array(P["mic_boca"], float) - BOCA * a       # v16: o encaixe é definido pela boca do furo
    E.mic = (T, a)

    def osso(nome, ctrl, r0, rm, r1):
        """Membro livre em forma de osso, passando pelos pontos de controle."""
        pts = catmull(ctrl, 60)
        sc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        tl = sc / sc[-1]
        rad = rm + (r0 - rm) * np.exp(-(tl / 0.25) ** 2) + (r1 - rm) * np.exp(-((1 - tl) / 0.25) ** 2)
        return E.add(nome, pts, rad)

    # ---- articulações sorteadas (v15)
    rr = np.random.default_rng(P["semente_ramos"])
    U = rr.uniform

    def rumo(p, dest, z, jit=1.5, lim=0.74):
        """Próximo nó: sobe até z caminhando em direção a dest, com desvio sorteado, sem passar
        do limite de balanço."""
        p = np.asarray(p, float); dest = np.asarray(dest, float)
        dz = z - p[2]
        q = p[:2] + (dest[:2] - p[:2]) * dz / max(dest[2] - p[2], dz) + U(-jit, jit, 2)
        d = q - p[:2]; L = float(np.hypot(*d)); m = lim * dz
        if L > m:
            d = d * m / L
        return (p[0] + d[0], p[1] + d[1], z)

    def abre(p, dest, dz):
        """Primeiro ponto de um ramo depois da forquilha: sai quase no limite de inclinação, na
        direção do destino, para os ramos se separarem logo."""
        p = np.asarray(p, float); d = np.asarray(dest, float)[:2] - p[:2]
        d = d / max(float(np.hypot(*d)), 1e-9) * 0.78 * dz
        return (p[0] + d[0], p[1] + d[1], p[2] + dz)

    def sob(alvo, z):          # ponto um pouco abaixo de uma linha do berço
        return ponto_em_z(trilhos[alvo], z) - np.array([0.0, 6.0, 0.0])

    def tronco(nome, a, b, r0, rm, r1, arco=1.2):
        """Trecho de tronco entre dois nós, com um arco leve sorteado."""
        a = np.asarray(a, float); b = np.asarray(b, float)
        meio = (a + b) / 2 + np.r_[U(-arco, arco, 2), 0.0]
        return osso(nome, [tuple(a), tuple(meio), tuple(b)], r0, rm, r1)

    def planta(montar):
        """Tenta montar uma árvore; se algum ramo não fecha dentro do limite, sorteia de novo."""
        for _ in range(80):
            n0 = len(E.membros)
            try:
                return montar()
            except ValueError:
                del E.membros[n0:]
        raise ValueError("não achei ramificação dentro do limite de balanço; troque semente_ramos")

    def longo(nome, f, alvo, zw, r0, rm, r1):
        """Ramo longo: passa bem por baixo da linha do berço em zw e só então sobe até ela, para
        chegar na metade da frente."""
        w2 = ponto_em_z(trilhos[alvo], zw) - np.array([U(-1.5, 1.5), U(8.0, 10.0), 0.0])
        w1 = (np.asarray(f) + w2) / 2 + np.array([U(-1.5, 1.5), U(-2.5, -0.5), 0.0])   # arco leve para baixo
        return caminho(nome, [tuple(f), tuple(w1), tuple(w2)], alvo, r0, r1, rm=rm)

    def arvore_E():      # pé E: forquilha baixa (borda), outra mais acima (dois cordões) e um ramo longo
        p0 = (-22.0, -13.0 - P["desce_pes"], 0.0)
        f1 = rumo(p0, sob("T1", 60), U(13, 18))
        f2 = rumo(f1, sob("T2", 70), U(31, 37))
        tronco("E tronco", p0, f1, 4.2, 2.8, 2.9)
        caminho("E→borda", [f1, abre(f1, sob("L", 40), U(8, 10))], "L", 2.5, 2.2, rm=1.8)
        tronco("E tronco 2", f1, f2, 2.8, 2.3, 2.6)
        caminho("E→cordão 1", [f2, abre(f2, sob("T1", 48), U(7, 9))], "T1", 2.3, 2.1, rm=1.7)
        longo("E→cordão 2 (frente)", f2, "T2", U(68, 72), 2.5, 2.0, 2.3)

    def arvore_D():      # pé D: tronco longo, forquilha de três ramos, um deles longo, até o cordão do centro
        p0 = (22.5, -12.0 - P["desce_pes"], 0.0)
        f1 = rumo(p0, sob("T3", 64), U(22, 28))
        tD = tronco("D tronco", p0, f1, 4.2, 2.7, 3.0)
        caminho("D→borda", [f1, abre(f1, sob("R", 46), U(8, 10))], "R", 2.5, 2.2, rm=1.8)
        f2 = rumo(f1, sob("T3", 60), f1[2] + U(9, 13))
        tronco("D tronco 2", f1, f2, 2.8, 2.3, 2.6)
        caminho("D→cordão 3", [f2, abre(f2, sob("T3", 56), U(7, 9))], "T3", 2.3, 2.1, rm=1.7)
        longo("D→cordão 2 (frente)", f2, "T2", U(72, 76), 2.5, 2.0, 2.3)

    def galho_mic():
        """Articulação do mic (v17): um membro só, da terceira raiz até a boca do furo. Desce a
        ~39° enquanto avança e, nos últimos curva_mic mm, vai virando aos poucos até ficar alinhada
        com o eixo do furo (curva longa, sem cotovelo). Grossa na raiz, afina, e volta a engrossar
        devagar, começando antes da curva, até os 10 mm da boca: a ponta é uma gota, não um
        cilindro emendado. O furo do P2 fica no centro da peça."""
        boca = T + BOCA * a
        fundo = boca - (P["prof_p2"] + 2.5) * a                # atrás do fundo do furo: aqui a curva termina
        y0 = P["raiz_mic"][1]
        s0, sa = -0.80, a[1] / a[2]                            # inclinação dy/dz na descida e no eixo do furo
        zF = float(fundo[2]); L = P["curva_mic"]
        sm = (s0 + sa) / 2
        z1 = zF - L                                            # onde a curva começa
        # a descida reta mais a curva têm de chegar exatamente em fundo: ajusta o comprimento da curva
        z1 = (fundo[1] - y0 - sm * zF) / (s0 - sm)
        z = np.linspace(0.0, zF, 90)
        u = np.clip((z - z1) / (zF - z1), 0, 1)
        incl = s0 + (sa - s0) * (u * u * (3 - 2 * u))          # vira aos poucos (sem quebra)
        y = y0 + np.r_[0, np.cumsum((incl[1:] + incl[:-1]) / 2 * np.diff(z))]
        y += (fundo[1] - y[-1]) * (z / zF)                     # fecha o erro numérico
        x = P["raiz_mic"][0] + (2.5 + U(-0.6, 0.6)) * np.sin(math.pi * z / zF) ** 2     # leve S de lado
        curva = np.column_stack([x, y, z])
        reta = fundo + np.linspace(0.4, P["prof_p2"] + 2.5 + 2.0, 24)[:, None] * a      # até 2 mm além da boca
        pts = np.vstack([curva, reta])
        sc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        s_ini = float(np.interp(z1 - 9.0, pts[:, 2], sc))      # começa a engrossar antes da curva
        s_fim = float(np.interp(zF + 8.0, pts[:, 2], sc))      # e só chega aos 10 mm já no trecho do furo
        raiz = 2.0 * np.exp(-(sc / (0.30 * s_ini)) ** 2)       # grossa na raiz, afinando
        t = np.clip((sc - s_ini) / (s_fim - s_ini), 0, 1); t = t * t * (3 - 2 * t)
        rad = 2.8 + raiz + (P["r_ponta_mic"] - 2.8) * t
        return E.add("articulação do mic", pts, rad)

    def ramo_mic(nome, mic, z0, lado):
        """Ramo que sai do meio da articulação do mic e se emenda numa articulação da árvore do
        lado dado ("E" ou "D"): procura o ponto mais baixo dela que se alcança dentro do limite."""
        ini = ponto_em_z(mic, z0)
        melhor = None
        for nm, pts, _rad, _g in E.membros:
            if not nm.startswith(lado) or "dedo" in nm or "tronco" in nm and "2" not in nm:
                continue
            for q in pts[::3]:
                dz = q[2] - ini[2]
                if dz < 12 or q[2] > 62:
                    continue
                if math.hypot(q[0] - ini[0], q[1] - ini[1]) <= 0.74 * dz and (melhor is None or q[2] < melhor[2]):
                    melhor = q
        if melhor is None:
            raise ValueError(f"{nome}: não alcança a árvore {lado}")
        meio = (ini + melhor) / 2 + np.array([U(-1.2, 1.2), U(-1.8, -0.4), 0.0])
        return osso(nome, [tuple(ini), tuple(meio), tuple(melhor)], 2.8, 2.0, 2.7)

    planta(arvore_E)
    planta(arvore_D)
    mic = planta(galho_mic)

    def apoio_mic():
        """Escora do tubo do mic: sai de um pé pequeno no centro, na parte de baixo da base, sobe
        em arco suave e se funde por baixo ao tubo, onde ele começa. Com a articulação de cima,
        fecha um triângulo com a parede."""
        ax, ay, az = P["apoio_mic"]
        p0 = np.array([ax, ay, 0.0])
        fim = ponto_em_z(mic, az) + np.array([0.0, -1.8, 0.0])
        meio = (p0 + fim) / 2 + np.array([U(-1.0, 1.0), U(-2.2, -1.2), 0.0])
        return osso("apoio do mic", [tuple(p0), tuple(meio), tuple(fim)], 4.0, 2.5, 3.7)

    planta(apoio_mic)
    planta(lambda: ramo_mic("ramo do mic → E", mic, U(15, 19), "E"))
    planta(lambda: ramo_mic("ramo do mic → D", mic, U(21, 26), "D"))
    return E


def smin_poly(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def smax_poly(a, b, k):
    return -smin_poly(-a, -b, k)


def lamina(X, Z, E):
    """Topo (ys), espessura (tb) e meia-largura (W) da lâmina do berço em cada (x, z)."""
    t = P["esp_berco"]
    C = E.trilhos["C"]; L = E.trilhos["L"]
    rL, rC = E.raios["L"], E.raios["C"]
    yC_top = np.interp(Z, C[:, 2], C[:, 1] + rC) + P["baixa_trilho_C"]
    yL_top = np.interp(Z, L[:, 2], L[:, 1] + rL)
    W = np.maximum(np.interp(Z, L[:, 2], np.abs(L[:, 0])), 1e-3)
    u = np.clip(np.abs(X) / W, 0, 1.2)
    meio = (P["z_ponta"] - P["z_tras"]) / 2
    dm = np.abs(Z - (P["z_ponta"] + P["z_tras"]) / 2)
    # topo em cúpula (liso no centro) que encontra os trilhos laterais no "ombro", 0,8 mm abaixo do topo
    ys = yC_top - (yC_top - (yL_top - 0.3)) * u * u
    # espessura: fina no meio, mísulas que descem para dentro dos trilhos e reforço na convergência
    tb = (t + 1.6 * np.exp(-((np.abs(X) - W) / 3.5) ** 2)
          + sum(1.2 * np.exp(-((X - np.interp(Z, E.trilhos[n][:, 2], E.trilhos[n][:, 0])) / 3.0) ** 2)
                for n in E.cordoes)                              # mísulas finas sobre os cordões
          + 2.5 * np.clip((dm + 1) / 18, 0, 1) * np.clip((meio - 4 - dm) / 12, 0, 1))   # reforço nas duas convergências
    return ys, tb, W


def sdf_berco(X, Y, Z, E):
    """Lâmina do berço que nasce dos trilhos: topo definido pelos próprios trilhos (sem degrau),
    mísulas por baixo escorrendo para dentro deles e nervuras de borda totalmente arredondada."""
    ys, tb, W = lamina(X, Z, E)
    ym = ys - tb / 2
    q1 = np.abs(Y - ym) - tb / 2
    # contorno 2D da lâmina (até o eixo dos trilhos e o fim da ponta) menos os vazios
    z_fim = P["z_ponta"] - 4.0                          # a lâmina afina e termina dentro da cabeça da ponta
    sol2d = np.maximum(np.maximum(np.abs(X) - W, Z - z_fim), P["z_tras"] + 4.0 - Z)
    sol2d = np.maximum(sol2d, -vazios_fibras(X[:, 0, :], Z[:, 0, :], E)[:, None, :])
    # bordas arredondadas (raio limitado para não comer as nervuras finas)
    re = np.minimum(tb / 2 - 0.05, 0.6)
    a1 = q1 + re; a2 = sol2d + re
    return np.sqrt(np.maximum(a1, 0) ** 2 + np.maximum(a2, 0) ** 2) + np.minimum(np.maximum(a1, a2), 0) - re


def sdf_corte_vazios(X, Y, Z, E):
    """Corte final dos vazios (negativo dentro): o mesmo desenho 2D, 0,25 mm para dentro, só na
    espessura da lâmina. Remove qualquer película que as fusões deixem dentro de um vazio."""
    ys, tb, _ = lamina(X, Z, E)
    vaz = vazios_fibras(X[:, 0, :], Z[:, 0, :], E)[:, None, :] + 0.25
    return np.maximum(vaz, np.maximum(Y - (ys + 2.0), (ys - tb) - Y))


BOCA = 3.0   # boca do encaixe, em mm ao longo do eixo a partir de mic_topo


def eixos_mic(E):
    T, a = E.mic
    th = math.radians(P["mic_elev"])
    w = -np.array([0.0, math.cos(th), -math.sin(th)])  # perpendicular ao eixo; -w = ponta reta do bloco
    # (v14: w invertido; a ponta reta fica para cima e a redonda, com o P2, para baixo, em uso)
    u = np.array([1.0, 0.0, 0.0])
    return T, a, w, u


def sdf_bloco2d(p, q, folga):
    """Seção do bloco: círculo Ø bloco_larg centrado no P2 + retângulo até a ponta reta (lado -w)."""
    Rr = P["bloco_larg"] / 2 + folga
    Ls = P["bloco_comp"] - P["bloco_larg"] / 2 + folga
    circ = np.sqrt(p * p + q * q) - Rr
    ret = np.maximum(np.maximum(np.abs(q) - Rr, -p - Ls), p)
    return np.minimum(circ, ret)


def linhas_berco(E):
    """Linhas que correm da parede à ponta, da esquerda para a direita: bordas, cordões e fibras
    finas. Cada uma é (z, x, meia_largura) e limita os vazios dos dois lados."""
    if hasattr(E, "_linhas"):
        return E._linhas
    rng = np.random.default_rng(P["semente"] + 7)
    L = E.trilhos["L"]
    z = np.arange(P["z_tras"], P["z_ponta"], 0.25)
    W = np.interp(z, L[:, 2], np.abs(L[:, 0]))
    rL = np.interp(z, L[:, 2], E.raios["L"])
    linhas = [(-1.0, z, -W, rL + 0.6), (1.0, z, W, rL + 0.6)]
    for n, u in zip(E.cordoes, P["cordoes"]):
        tr = E.trilhos[n]
        linhas.append((u, z, np.interp(z, tr[:, 2], tr[:, 0]), np.interp(z, tr[:, 2], E.raios[n]) + 0.15))
    for u in P["fibras"]:
        fase, lam, amp = rng.uniform(0, 2 * math.pi), rng.uniform(30, 50), rng.uniform(0.8, 1.6)
        x = u * W + amp * np.sin(2 * math.pi * z / lam + fase) * W / W.max()
        linhas.append((u, z, x, np.full(len(z), P["fibra_larg"] / 2)))
    linhas.sort(key=lambda l: l[0])
    E._linhas = [l[1:] for l in linhas]
    return E._linhas


def _fuso(X2, Z2, A, B, f):
    """SDF aproximado (negativo dentro) de um vazio em fuso entre as linhas A e B."""
    zc, b, cheio, torto = f
    lo = np.interp(Z2, A[0], A[1] + A[2]); hi = np.interp(Z2, B[0], B[1] - B[2])
    # corpo cheio (acompanha as duas fibras) e pontas que fecham em ângulo imprimível
    t = np.clip((Z2 - zc) / b, -1, 1)
    ponta = 0.62 * (b - np.abs(Z2 - zc)) * (1 + 0.2 * torto * t)
    meia = cheio * np.maximum(smin_poly(np.maximum(hi - lo, 0) / 2, ponta, 1.5), 0)
    # o vazio só existe onde tem pelo menos 1,6 mm de largura: sem frestas mais finas que a malha
    # (e que o bico), as pontas terminam arredondadas
    return np.maximum(np.maximum(np.abs(X2 - (lo + hi) / 2) - meia, 0.8 - meia), np.abs(Z2 - zc) - b)


def fusos(E):
    """Entre cada par de linhas vizinhas, uma corrente de vazios em fuso de comprimentos sorteados
    (sem espelhar). Onde um fuso acaba, as duas fibras se juntam por 'fuso_ponte' mm. Cada fuso é
    estreitado até as bordas ficarem dentro do limite de balanço (≤ 40° da vertical da impressão)."""
    if hasattr(E, "_fusos"):
        return E._fusos
    rng = np.random.default_rng(P["semente"] + 1)
    lin = linhas_berco(E)
    z_ini, z_fim = P["z_tras"] + 8.0, P["z_ponta"] - 8.0
    px = 0.2
    aceitos = []
    for k in range(len(lin) - 1):
        A, B = lin[k], lin[k + 1]
        z0 = z_ini + rng.uniform(0, 6)
        while z0 < z_fim - 6:
            comp = rng.uniform(*P["fuso_comp"])
            z1 = min(z0 + comp, z_fim)
            zc, b = (z0 + z1) / 2, (z1 - z0) / 2
            zz = np.arange(z0, z1 + px, px)
            xx = np.arange(float(np.interp(zz, A[0], A[1]).min()) - 1, float(np.interp(zz, B[0], B[1]).max()) + 1, px)
            X2, Z2 = np.meshgrid(xx, zz, indexing="ij")
            torto = rng.uniform(-1, 1)
            for cheio in (1.0, 0.88, 0.76, 0.64, 0.52, 0.4):
                d = _fuso(X2, Z2, A, B, (zc, b, cheio, torto))
                dentro = d < 0
                if dentro.sum() * px * px < 7.0:
                    cheio = None
                    break
                # bordas esquerda/direita do vazio em cada z e sua inclinação
                cols = dentro.any(axis=0)
                esq = np.where(dentro, X2, 1e9).min(axis=0)[cols]; dirt = np.where(dentro, X2, -1e9).max(axis=0)[cols]
                if len(esq) < 8:
                    cheio = None
                    break
                sua = lambda v: np.convolve(v, np.ones(7) / 7, mode="valid")
                incl = max(np.abs(np.diff(sua(esq))).max(), np.abs(np.diff(sua(dirt))).max()) / px
                if incl <= TG + 0.03:
                    break
            else:
                cheio = None
            if cheio is not None and (dirt - esq).max() >= 2.6:
                aceitos.append((k, zc, b, cheio, torto))
                z0 = z1 + P["fuso_ponte"]
            else:
                z0 += 4.0                 # faixa estreita demais aqui: tenta de novo mais adiante
    E._fusos = aceitos
    return aceitos


def vazios_fibras(X2, Z2, E):
    """SDF 2D (x,z) dos vazios do berço, negativo dentro do vazio."""
    lin = linhas_berco(E)
    total = np.full(X2.shape, 1e9)
    for k, zc, b, cheio, torto in fusos(E):
        m = np.abs(Z2 - zc) <= b + 1.0
        if not m.any():
            continue
        cols = m.any(axis=0)
        total[:, cols] = np.minimum(total[:, cols], _fuso(X2[:, cols], Z2[:, cols], lin[k], lin[k + 1], (zc, b, cheio, torto)))
    return total


def sdf_cabeca_mic(X, Y, Z, E):
    """Ponta do galho do mic (v16): cilindro em volta do furo do P2, com a boca arredondada."""
    T, a, w, u = eixos_mic(E)
    vx, vy, vz = X - T[0], Y - T[1], Z - T[2]
    s = vx * a[0] + vy * a[1] + vz * a[2]
    p = vx * w[0] + vy * w[1] + vz * w[2]
    q = vx * u[0] + vy * u[1] + vz * u[2]
    tt = np.clip((s - (BOCA - P["prof_p2"] - 2.5)) / 10.0, 0, 1); tt = tt * tt * (3 - 2 * tt)
    d2 = np.sqrt(p * p + q * q) - (3.0 + (P["r_ponta_mic"] - 3.0) * tt)     # engrossa do galho até a boca
    re = 1.5
    a1 = d2 + re; a2 = (s - BOCA) + re
    d = np.sqrt(np.maximum(a1, 0) ** 2 + np.maximum(a2, 0) ** 2) + np.minimum(np.maximum(a1, a2), 0) - re
    return np.maximum(d, (BOCA - P["prof_p2"] - 4.5) - s)


def sdf_furo_mic(X, Y, Z, E):
    T, a, w, u = eixos_mic(E)
    vx, vy, vz = X - T[0], Y - T[1], Z - T[2]
    s = vx * a[0] + vy * a[1] + vz * a[2]
    p = vx * w[0] + vy * w[1] + vz * w[2]
    q = vx * u[0] + vy * u[1] + vz * u[2]
    rad = np.sqrt(p * p + q * q)
    fundo_bolso = BOCA - P["bolso_prof"]
    fundo_p2 = fundo_bolso - P["prof_p2"]
    d1 = np.maximum(rad - P["furo_p2"] / 2 - np.clip(s - (BOCA - 0.6), 0, 0.6), fundo_p2 - s)   # boca escareada
    chanfro = np.clip(s - (BOCA - 0.8), 0, 0.8)
    d2 = np.maximum(sdf_bloco2d(p, q, P["folga_bloco"]) - chanfro, fundo_bolso - s)
    # Depois da boca o corte continua como um corredor (contorno do bloco + 0,8 mm): garante a
    # passagem do conector entre os dois braços da bifurcação.
    topo = s - (BOCA + 30.0)
    boca_plana = np.maximum(BOCA - s, rad - 9.0)       # tira o que passa da boca, em volta do eixo
    return np.minimum(np.maximum(np.minimum(d1, d2), topo), boca_plana)


# ---------------------------------------------------------------- pés separados


# Raízes da base (v17): onde cada tronco nasce. (x, y do tronco na parede; inclinação dx/dz e dy/dz
# do tronco; raio do tronco ali; quanto o pé se abre para dentro, para fora e ao longo de y; lado de
# fora: -1 = esquerda, +1 = direita, 0 = raiz do centro, simétrica)
RAIZES = [
    (-22.0, -13.0 - P["desce_pes"], -0.05, 0.68, 4.0, 9.0, 3.0, 10.0, -1.0),     # pé E
    (22.5, -12.0 - P["desce_pes"], 0.04, 0.65, 4.0, 9.0, 3.0, 10.0, 1.0),        # pé D
    (P["raiz_mic"][0], P["raiz_mic"][1], 0.0, -0.6, 4.6, 5.5, 5.5, 5.5, 0.0),    # raiz do mic
    (P["apoio_mic"][0], P["apoio_mic"][1], 0.0, 0.3, 3.8, 3.2, 3.2, 3.2, 0.0),   # pé do apoio do tubo do mic
]
ALT_PE = 10.0      # altura em que o pé já virou tronco


def sdf_pes(X, Y, Z):
    """Base da v17: membrana em amêndoa de pé (borda fina, concordância e cúpula baixa e lisa) e,
    sobre ela, um pé por tronco. O pé não é uma peça recortada: é o próprio tronco se abrindo em
    trombeta ao chegar na parede, estreito na largura (cabe dentro do contorno) e alongado ao longo
    da amêndoa. Por fora ele desce quase reto até a borda fina; por dentro, numa curva longa até a
    membrana. Não há anel nem degrau entre pé, tronco e base."""
    R, lab = P["r_pe"], P["labio_pe"]
    g = lambda z: R - np.sqrt(np.clip(z, 0, R) * (2 * R - np.clip(z, 0, R)))
    chanfro = np.clip(P["chanfro_base"] - Z, 0, P["chanfro_base"])            # chanfro na mesa
    t = (1 - np.clip(Z / ALT_PE, 0, 1)) ** 2                # 1 na parede, 0 em ALT_PE (trombeta côncava)
    pes = np.full(X.shape, 1e9, np.float32)
    for x0, y0, ix, iy, rt, w_in, w_out, w_y, lado in RAIZES:
        dx = X - (x0 + ix * Z - lado * 1.2 * t)             # na parede o pé recua um pouco para dentro
        dy = Y - (y0 + iy * Z)
        ax = rt + np.where(dx * lado > 0, w_out, w_in) * t
        ay = rt + w_y * t
        e = (np.sqrt((dx / ax) ** 2 + (dy / ay) ** 2) - 1) * np.minimum(ax, ay)
        np.minimum(pes, (e + 0.9 * np.maximum(Z - ALT_PE, 0)).astype(np.float32), out=pes)   # some dentro do tronco
    ea = sdf_amendoa(X[:, :, 0], Y[:, :, 0])[:, :, None]
    za = P["alt_membrana"]
    borda = g(lab) - g(np.clip(Z, lab, za))               # borda fina + concordância, igual em todo o contorno
    cap = 10.0                                            # a profundidade satura: cúpula lisa, sem aresta
    ea_c = np.where(ea < 0, -cap * np.tanh(-ea / cap), ea)
    memb = (ea_c + borda + 4.0 * np.maximum(Z - za, 0)).astype(np.float32)
    base = smin_poly(pes, memb, 4.0)
    # nada passa do contorno junto à parede (acima da borda pode abrir até o limite de balanço)
    base = smax_poly(base, (ea - 0.84 * np.maximum(Z - lab, 0)).astype(np.float32), 1.5)
    return base + chanfro


_AMENDOA = {}


def sdf_amendoa(X2, Y2):
    """Distância 2D (negativa dentro) do contorno em amêndoa de pé: lente com as pontas em cima
    e embaixo, |x| <= a * (1 - ((y - cy) / b)^2)."""
    if "f" not in _AMENDOA:
        from scipy.ndimage import distance_transform_edt as edt
        from scipy.interpolate import RegularGridInterpolator
        a, b, cy = P["amendoa"]
        h = 0.2
        gx = np.arange(-a - 14, a + 14 + h, h); gy = np.arange(cy - b - 14, cy + b + 14 + h, h)
        GX, GY = np.meshgrid(gx, gy, indexing="ij")
        t = (GY - cy) / b
        dentro = (np.abs(t) <= 1.0) & (np.abs(GX) <= a * (1 - t * t))
        sd = (edt(~dentro) - edt(dentro)) * h
        _AMENDOA["f"] = RegularGridInterpolator((gx, gy), sd, bounds_error=False, fill_value=60.0)
    return _AMENDOA["f"](np.stack([X2, Y2], axis=-1))


def dist_tendao(Xs, Ys, Zs, pts, rad):
    d = np.full(Xs.shape, 1e9, np.float32)
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        ra, rb = rad[i], rad[i + 1]
        ba = b - a
        L2 = ba @ ba
        if L2 < 1e-9:
            continue
        px, py, pz = Xs - a[0], Ys - a[1], Zs - a[2]
        h = np.clip((px * ba[0] + py * ba[1] + pz * ba[2]) / L2, 0, 1)
        ex, ey, ez = px - h * ba[0], py - h * ba[1], pz - h * ba[2]
        di = np.sqrt(ex * ex + ey * ey + ez * ez) - (ra + h * (rb - ra))
        np.minimum(d, di, out=d)
    return d


def campo(passo, eps=0.0):
    lo = np.array([-46.0, -70.0, -2.0])
    hi = np.array([46.0, 54.0, P["z_ponta"] + 4])
    xs = np.arange(lo[0], hi[0] + passo, passo)
    ys = np.arange(lo[1], hi[1] + passo, passo)
    zs = np.arange(lo[2], hi[2] + passo, passo)
    k = P["k_mistura"]
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
    acc = np.exp(-np.clip(sdf_pes(X, Y, Z), -30, 60) / k).astype(np.float64)
    del X, Y, Z
    E = estrutura()
    trilhos_min = np.full(acc.shape, 1e9, np.float32)
    for _nome, pts, rad, grupo in E.membros:
        marg = rad.max() + 6 * k
        bl = pts.min(0) - marg
        bh = pts.max(0) + marg
        ix = slice(max(0, int((bl[0] - lo[0]) / passo)), min(len(xs), int((bh[0] - lo[0]) / passo) + 2))
        iy = slice(max(0, int((bl[1] - lo[1]) / passo)), min(len(ys), int((bh[1] - lo[1]) / passo) + 2))
        iz = slice(max(0, int((bl[2] - lo[2]) / passo)), min(len(zs), int((bh[2] - lo[2]) / passo) + 2))
        Xs, Ys, Zs = np.meshgrid(xs[ix], ys[iy], zs[iz], indexing="ij")
        d = dist_tendao(Xs.astype(np.float32), Ys.astype(np.float32), Zs.astype(np.float32), pts, rad)
        if grupo == "trilho":
            np.minimum(trilhos_min[ix, iy, iz], d, out=trilhos_min[ix, iy, iz])
        else:
            acc[ix, iy, iz] += np.exp(-np.clip(d, -30, 60) / k)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
    D = -k * np.log(acc)                                         # pés + tendões (fusão larga)
    # O berço entra com uma união de alcance limitado: a fusão larga somava a influência de tudo
    # que passa por perto e criava películas dentro dos vazios da lâmina.
    # As articulações não podem empurrar a borda do berço para fora: na faixa de altura da borda,
    # o que é articulação fica 0,6 mm por dentro do contorno dela (o contorno é só do berço).
    Lb = E.trilhos["L"]
    larg = np.interp(Z, Lb[:, 2], np.abs(Lb[:, 0])) + np.interp(Z, Lb[:, 2], E.raios["L"]) - 0.6
    y_borda = np.interp(Z, Lb[:, 2], Lb[:, 1])
    fora = np.maximum(np.maximum(larg - np.abs(X), (y_borda - 9.0) - Y), P["z_tras"] + 2.0 - Z)   # negativo = fora da borda
    D = smax_poly(D, (-fora).astype(np.float32), 1.0)
    del larg, y_borda, fora
    berco = smin_poly(sdf_berco(X, Y, Z, E), trilhos_min, 1.6)
    D = smin_poly(D, berco, 1.5)
    # cabeça do mic unida ao pescoço sem "inflar" (a soma suave criava um anel/degrau na emenda)
    # v17: a ponta do mic é o próprio membro haste do mic; a boca é aplainada no corte do furo
    D = D - (0.12 + eps)               # +0,12 mm em tudo: funde quase-contatos menores que a malha
                                       # (eps: reforço extra quando a extração sai beliscada; entra antes
                                       # dos cortes dos vazios e do furo do mic, que ficam na medida)
    D = smax_poly(D, -sdf_corte_vazios(X, Y, Z, E), 0.4)   # vazios do berço limpos
    D = smax_poly(D, -sdf_furo_mic(X, Y, Z, E), 0.5)   # o encaixe do mic é cortado depois, na medida
    del X, Y, Z
    campo.E = E
    return xs, ys, zs, D.astype(np.float32)


def conferir_mic(tm, E):
    """Mic encaixado: plugue, bloco 7 x 9,45 x 14,5 e haste (Ø 5 mm, reta por 130 mm) não tocam a peça."""
    T, a, w, u = eixos_mic(E)
    ang = np.linspace(0, 2 * math.pi, 24, endpoint=False)
    anel = np.cos(ang)[:, None] * u + np.sin(ang)[:, None] * w
    fundo_bolso = BOCA - P["bolso_prof"]
    fundo_p2 = fundo_bolso - P["prof_p2"]
    # contorno do bloco (sem folga), amostrado
    Rr = P["bloco_larg"] / 2; Ls = P["bloco_comp"] - Rr
    cont = [(Rr * math.cos(t), Rr * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 13)]
    cont += [(-Ls * f, Rr) for f in np.linspace(0, 1, 6)] + [(-Ls * f, -Rr) for f in np.linspace(0, 1, 6)]
    cont += [(-Ls, Rr * f) for f in np.linspace(-1, 1, 7)]
    cont = np.array([pp * w + qq * u for pp, qq in cont])
    topo_bloco = fundo_bolso + P["bloco_alt"]
    testes = [("plugue Ø3,5", np.arange(fundo_p2 + 0.4, fundo_bolso, 1.0), 1.75 * anel),
              ("bloco 7x9,45", np.arange(fundo_bolso + 0.3, topo_bloco, 1.0), cont),
              ("haste Ø5", np.arange(topo_bloco, 130, 2.0), 2.5 * anel)]
    ok = True
    for nome, ss, forma in testes:
        p = (T + ss[:, None, None] * a + forma[None]).reshape(-1, 3)
        dentro = tm.contains(p).sum()
        ok &= dentro == 0
        print(f"mic {nome}: {dentro} pontos de {len(p)} batendo na peça")
    return ok


def malha(passo):
    if passo > 0.8:              # rascunho em malha grossa: só para ver a forma, não precisa fechar
        return _malha(passo, 0.0)
    for eps in (0.0, 0.06, 0.12, 0.18):
        tm = _malha(passo, eps)
        if tm.is_watertight and tm.is_volume and len(tm.split(only_watertight=False)) == 1:
            return tm
        print(f"malha beliscada com eps={eps:.2f}; tentando com um pouco mais de material nas junções")
    raise SystemExit("não consegui uma malha fechada; troque semente_ramos")


def _malha(passo, eps):
    xs, ys, zs, D = campo(passo, eps)
    lo = (xs[0], ys[0], zs[0])
    nx, ny, nz = D.shape
    Dl = D.tolist()  # acesso rápido em Python puro

    def f(x, y, z):
        fx = (x - lo[0]) / passo
        fy = (y - lo[1]) / passo
        fz = (z - lo[2]) / passo
        i = min(max(int(fx), 0), nx - 2); j = min(max(int(fy), 0), ny - 2); k = min(max(int(fz), 0), nz - 2)
        tx = min(max(fx - i, 0.0), 1.0); ty = min(max(fy - j, 0.0), 1.0); tz = min(max(fz - k, 0.0), 1.0)
        a0, a1 = Dl[i], Dl[i + 1]
        c00 = a0[j][k] * (1 - tz) + a0[j][k + 1] * tz
        c01 = a0[j + 1][k] * (1 - tz) + a0[j + 1][k + 1] * tz
        c10 = a1[j][k] * (1 - tz) + a1[j][k + 1] * tz
        c11 = a1[j + 1][k] * (1 - tz) + a1[j + 1][k + 1] * tz
        v = (c00 * (1 - ty) + c01 * ty) * (1 - tx) + (c10 * (1 - ty) + c11 * ty) * tx
        return -v  # manifold: positivo = dentro

    # Quase-contatos menores que a grade podem sair "beliscados" (vértice compartilhado por duas
    # folhas). Se acontecer, desloca a grade de extração e tenta de novo; o campo não muda.
    corte = m3d.Manifold.cube([200, 300, 300]).translate([-100, -150, 0])  # mantém z >= 0
    for dg in (0.37, 0.11, 0.63, 0.83, 0.23):
        g = dg * passo
        b = [xs[0] + passo + g, ys[0] + passo + g, zs[0] + passo + g, xs[-1] - passo, ys[-1] - passo, zs[-1] - passo]
        mesh = (m3d.Manifold.level_set(f, b, passo) ^ corte).to_mesh()
        tm = trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts), process=True)
        corpos = len(tm.split(only_watertight=False))
        print(f"extração (grade +{dg:.2f} passo): fechada={tm.is_watertight}, corpos={corpos}")
        if tm.is_watertight and tm.is_volume and corpos == 1:
            break
    return tm


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--versao", default="17")
    ap.add_argument("--semente", type=int, help="semente da ramificação (padrão: a do arquivo)")
    ap.add_argument("--passo", type=float, default=0.6)
    args = ap.parse_args()
    if args.semente is not None:
        P["semente_ramos"] = args.semente
    t0 = time.time()
    tm = malha(args.passo)
    conferir_mic(tm, campo.E)
    sec = tm.section(plane_origin=[0, 0, 0.3], plane_normal=[0, 0, 1]).to_2D()[0]
    pes = sorted(sec.polygons_full, key=lambda g: -g.area)
    print(f"pés na parede: {len(pes)}, áreas mm²: {[round(g.area) for g in pes]}, total {sum(g.area for g in pes):.0f}")
    out = Path(__file__).with_name(f"suporte_headset_v{args.versao}.stl")
    tm.export(out)
    print(f"{out.name}: {len(tm.faces)} triângulos, {time.time() - t0:.0f} s")
    print("bbox", np.round(tm.bounds, 2).tolist(), "volume cm3", round(tm.volume / 1000, 2),
          "watertight", tm.is_watertight, "corpos", len(tm.split(only_watertight=False)))
