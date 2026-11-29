# Suporte de parede para headset (Logitech PRO X 2)

- **Origem:** projeto nosso (Marcelo), gerado por código no estilo generative design (membros ramificados, como ossos e tendões). Fixação na parede com fita VHB.
- **Malhas (STL e .3mf):** ficam no Google Drive pessoal do Marcelo, não no GitHub. No repositório ficam só as prévias, o código que gera cada versão e este registro. Link da pasta no Drive: _a adicionar depois do upload_.
- **Status:** v17 impressa em 28/11/2026 em PETG MASTERPRINT, bico 0,6, e aprovada com ressalvas (veja "Impressões"). Fechada como está.

## Arquivos
| Arquivo | O que é |
|---|---|
| `suporte_headset_v17.stl` (no Drive) | **Versão atual.** Base única em amêndoa de pé, com os pés como parte dela; berço oval (raio 57, para o arco do fone de 110 × 40 mm por dentro) solto da parede; articulações ramificadas por sorteio; mic num galho com o furo do P2 (Ø 3,7) no centro e escora por baixo. A ponta de trás do berço fica em balanço: imprimir com suporte |
| `gerar_suporte_v17.py` | Gera a v17 (`manifold3d`, level set). Uso: `uv run pecas/suporte-headset-parede/gerar_suporte_v17.py` (`--passo 1.0` para um rascunho leve) |
| `gerar_suporte_v13.py` a `gerar_suporte_v16.py` | Geradores das versões anteriores (STL de cada uma em `local/`) |
| `gerar_suporte.py` | Gerador da v12 (placa de parede inteira). Uso: `--versao <n>` |
| `previa.py` | Renderiza as prévias PNG (4 vistas e balanço) |
| `local/` (fora do git) | Cópia local das malhas v1 a v17 e do projeto `suporte_headset_v6.3mf`, até subirem para o Drive. Para recriar uma versão sem o Drive, rode o gerador dela |
| `previa_v*.png`, `opcoes_berco_v10.png` | Prévias de cada versão; as da v17 têm closes da base, do mic e da borda do berço |

## Configuração da última impressão (v17)
Projeto `Suporte_headset_v17_PETG_bico_0.6_2paredes_25pct.3mf`, 2 h 06 min, 43,8 g:
- Creality K1 Max 0.6 nozzle, `0.30mm Standard @Creality K1 Max 0.6 nozzle`, PETG MASTERPRINT sem alteração (220/230 °C, mesa 80 °C), High Temp Plate.
- 2 paredes, 25% gyroid, fundo 3, topo 4; Arachne; parede externa 80 mm/s.
- Suporte tree(auto) Organic, só a partir da mesa, limite 40°, folga Z 0,3, sem interface, XY 0,6.
- Brim outer_only de 5 mm encostado (gap 0, pé de elefante 0).

## Pendências conhecidas (não corrigidas)
- **Furo do P2 apertado:** projetado com Ø 3,7 mm; na próxima versão, começar com 3,9 mm.
- **Topo da base em amêndoa:** a membrana é uma cúpula muito baixa (~2 mm na borda, ~6 mm no meio). Com camada de 0,3 mm, o acabamento de topo saiu espalhado por 8 camadas (3,6 a 5,7 mm) e a última camada não ficou lisa. Na próxima versão, topo plano (~3 mm) com a borda arredondada só no contorno.

## Como a forma chegou aqui
De v13 a v17 cada mudança de forma foi esboçada em 2D e aprovada antes de modelar (padrão em `.claude/skills/modelagem-3d/modelagem-assistida.md`). Em resumo:
- **v13:** berço solto da parede sobre três pés; sem placa.
- **v14:** articulações em osso, braços do mic grossos com reforços, bolso do mic com mais folga e girado.
- **v15:** ramificação por sorteio (sem espelhamento), ramos mais finos, tronco único embaixo.
- **v16:** dois pés; o mic vira um galho solto só com o furo do P2; dedos nas chegadas ao berço.
- **v17:** base única em amêndoa, terceira raiz com o mic no centro, emenda do tubo sem cotovelo, escora do tubo e borda do berço sem calombo.

## Impressões

### 27/11/2026 – aprovada com ressalvas (Marcelo)
- **G-code:** `Suporte headset v13_PETG_2h45m53s.gcode` – concluída na impressora, iniciada em 27/11/2026 23:27, 2h44, 16,13 m de filamento
- **Projeto:** `Suporte_headset_v13_PETG_bico_0.6.3mf` – Creality K1 Max 0.6 nozzle; filamento PETG MASTERPRINT(Suporte_headset_v13_PETG_bico_0.6.3mf) (220 °C, mesa 80 °C, flow 0.95, PA 0.025); processo 0.30mm Standard @Creality K1 Max 0.6 nozzle, camada 0.3 mm, 4 paredes, 40% gyroid; suporte tree(auto) / organic, folga Z 0.25; brim outer_only 5 mm (gap 0, pé de elefante 0)
- **Resultado:** v13 (berço solto sobre três pés). Impressão em si muito boa: textura, camadas bem coladas, suporte extremamente fácil de tirar. Fatiada pela janela do Creality Print a partir do projeto entregue. Problemas do projeto: os dois braços que saem do tronco do mic, finos (~4 mm), ficaram bambos e tinham perdido a ligação com as outras articulações; o bolso retangular do conector do mic (folga 0,25 mm por lado) ficou apertado; as articulações perderam o desenho orgânico.
- **Lições:**
  - PETG MASTERPRINT no bico 0,6 com o processo da v13 (0.30mm Standard, Arachne, Organic sem interface, folga Z 0,3) imprime bem e o suporte solta fácil.
  - Braço de ~4 mm de diâmetro em ~90 mm de vão fica bambo: engrossar ou amarrar a outro membro.
  - Bolso com 0,25 mm de folga por lado fica apertado em PETG no bico 0,6.

### 28/11/2026 – aprovada com ressalvas (Marcelo)
- **G-code:** `Suporte_headset_v17_PETG_bico_0.6_2paredes_25pct_2h06m.gcode` – concluída na impressora, iniciada em 28/11/2026 15:53, 2h06, 14,35 m de filamento
- **Projeto:** `Suporte_headset_v17_PETG_bico_0.6_2paredes_25pct.3mf` – Creality K1 Max 0.6 nozzle; filamento PETG MASTERPRINT (220 °C, mesa 80 °C, flow 0.95, PA 0.025); processo 0.30mm Standard @Creality K1 Max 0.6 nozzle, camada 0.3 mm, 2 paredes, 25% gyroid; suporte tree(auto) / organic, folga Z 0.3; brim outer_only 5 mm (gap 0, pé de elefante 0)
- **Resultado:** v17 (base única em amêndoa, terceira raiz com o mic no centro, escora do tubo do mic). Ficou boa. Ressalvas: o furo do P2 (Ø 3,7 mm projetado) ficou apertado; a última camada do topo da base em amêndoa não ficou lisa (aspecto estranho). Furo não medido.
- **Lições:**
  - Furo de 3,7 mm para o plugue P2 de 3,5 mm sai apertado em PETG no bico 0,6 (furo quase vertical na impressão).
  - Topo da membrana da base é uma cúpula baixa (~5 mm, quase plana): com camada de 0,3 mm o topo vira degraus rasos e a última camada não sai lisa.
