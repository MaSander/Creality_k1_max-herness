# Modelagem assistida por esboços

Padrão para projetar ou alterar a **forma** de uma peça junto com quem pediu, sem gastar gerações em mal-entendidos. Nasceu no suporte de headset (v11 a v17, novembro de 2026): toda vez que a modelagem começou antes de um esboço aprovado, a versão foi reprovada; com o esboço, quase sempre passou na primeira.

A regra central: **mudança de forma só é modelada depois que um esboço 2D dela foi aprovado.** Ajuste de um número (um ângulo, uma folga, um diâmetro) não precisa de esboço: diga o valor antigo e o novo e siga.

## O ciclo
1. **Repetir o pedido em tópicos.** "Entendi assim: 1…, 2…", separando o que muda do que **não** muda. Se uma palavra do pedido tiver duas leituras, diga qual você adotou.
2. **Esboçar** (seção abaixo) e mostrar na conversa.
3. **Avisar antes o que não sai como pedido.** Restrição física ou de impressão que muda o resultado (por exemplo: "para descer 30 mm dentro do limite de 40°, a boca vai para 60 mm da parede"), com 2 ou 3 saídas e a recomendada primeiro. Listar também as escolhas que você fez sozinho e que a pessoa pode mudar.
4. **Esperar o "pode modelar".** Se vier ajuste, refaça o esboço e volte ao passo 3. Não modele "só para ver".
5. **Modelar em versão nova** (`<peca>_v<N+1>` e, em peça por script, um gerador novo). A versão anterior fica intacta. Mexa só no que foi pedido e, se algo além disso mudar, diga.
6. **Rascunho antes da versão final** (seção "Gerar sem travar o computador").
7. **Conferir por código** e **mostrar as prévias**: as 4 vistas e um close da região alterada.
8. **Relatar:** o que mudou, o que foi conferido, o que não foi verificado e os **defeitos que você mesmo vê** nas prévias. Quem pediu não deve descobrir o defeito sozinho.

## Como é o esboço
- **Vistas ortogonais em 2D**, só as que mostram a mudança: de frente (olhando para a parede ou para a face principal), de lado, de cima. Se uma vista não muda, diga isso em vez de redesenhar.
- **Corte** quando a dúvida é uma junção, uma espessura ou um perfil. Foi o corte que resolveu a união dos pés com a base, depois de três tentativas sem ele.
- **"Hoje × proposta" lado a lado**, na mesma escala, quando o pedido é corrigir algo que já existe. Marque com um círculo onde está o defeito de hoje.
- **Cores fixas:** cinza = fica igual; verde = novo ou alterado; laranja tracejado = sai ou é o contorno antigo. Uma linha de legenda embaixo.
- **Em escala, com as medidas que importam** escritas (largura, altura, distância da parede, diâmetro). Quando a peça já existe, tire a silhueta ou a seção da própria malha (`trimesh.section`) em vez de desenhar de memória: o primeiro esboço com contornos reais mostrou o que o desenho aproximado escondia.
- **Rótulos curtos, com linha de chamada**, todos de um lado. O texto longo vai na mensagem, não no desenho.
- **Esquema, não ilustração.** Diga quando o desenho mostra só a posição e a forma final será outra (por exemplo, ramos orgânicos desenhados como traços).
- Exemplos em `exemplos/`: `esboco-corte-hoje-proposta.svg` (corte de uma junção) e `esboco-emenda-hoje-proposta.svg` (vista lateral de uma emenda).

Na conversa do Claude, o esboço sai como SVG pelo recurso de visualização. Sem esse recurso, grave o SVG ou um PNG na pasta da peça e mostre o arquivo.

## Gerar sem travar o computador
A geração por campo de distância usa de 2 a 3 GB por processo. Quatro em paralelo travaram o Mac de 16 GB e derrubaram um aplicativo.
- **Uma geração por vez.** Nunca em paralelo, nem para comparar sementes.
- **Rascunho em malha grossa primeiro** (passo de 1,0 mm, cerca de 30 s): serve para ver a forma e pode sair aberto. Só depois a resolução final (passo de 0,6 mm).
- **Baixa prioridade** (`nice -n 15`) e em segundo plano, avisando quem pediu de que está rodando.
- "Pare tudo" é para parar na hora: mate os processos, confira que não sobrou nenhum e diga o que ficou pela metade.

## Conferência por código (peça por script)
- Malha fechada, um corpo só; o gerador **para com erro** se não conseguir.
- Contato com a mesa (número de regiões e área), para a fita ou o brim.
- Balanço acima de 45° por faixa de altura, comparado com a versão anterior.
- Folga das peças que encaixam, testada com a peça par como nuvem de pontos (no headset: plugue, conector e haste do microfone).
- Parede mínima em volta de furos.

## Lições de forma orgânica (ramos, pés, emendas)
- **Um membro por trecho.** Tronco até a forquilha, depois cada ramo. Se dois caminhos coincidem num trecho, a união suave soma as espessuras e os ramos demoram a se separar.
- **Forquilha aberta:** o ramo sai da forquilha quase no limite de inclinação, na direção do próprio destino.
- **Assimetria por sorteio com semente**, não por pontos escolhidos à mão (que saem espelhados). Se um ramo sorteado passa do limite de balanço, sorteie de novo; se não fechar, pare com erro.
- **Osso, não haste:** grosso nas juntas, fino no meio do vão. Haste de espessura constante parece cano.
- **Braço fino e longo fica bambo:** 4 mm de diâmetro em 90 mm de vão balançou em PETG. Engrosse ou amarre com um reforço a outro membro.
- **Não recorte, redesenhe.** Cortar uma forma por outra deixa quina e degrau. O pé que precisava caber numa base menor só ficou bom quando virou o próprio tronco se abrindo em trombeta até a base, com a mesma borda dela.
- **Emenda sem cotovelo:** a mudança de direção se espalha por um trecho longo (curva de 15 a 20 mm), e o engrossamento começa **antes** da curva e termina depois dela. Engrossar em cima da curva forma um colar.
- **Chegada espalhada:** ramo que encosta numa superfície pode abrir em dedos, mas cada dedo termina sob uma parte cheia, nunca sob um furo (sob furo, vira lasca e a malha abre).
- **Furo decorativo em base de fixação** ficou ruim e tira área da fita: não proponha.
- **Aresta no meio de uma membrana** feita por distância ao contorno: sature a profundidade (`tanh`) para virar cúpula.
- **Malha "beliscada"** que não fecha em nenhuma grade: engrosse o campo de 0,06 em 0,06 mm **antes** dos cortes de furos, que ficam na medida.
- **O limite de 40° manda no alcance.** Um ramo que sobe ou desce `h` precisa avançar pelo menos `h / 0,84`. Faça essa conta antes de prometer onde ele chega.

## O que deu errado quando o padrão não foi seguido
| O que foi feito | Resultado |
|---|---|
| Modelar direto um pedido de "base mais fluida" | Duas gerações de 20 min reprovadas ("está a mesma coisa") |
| Esboço com formas aproximadas | A pessoa aprovou uma coisa e viu outra; refeito com contornos reais |
| Unir duas formas por recorte, sem corte no esboço | Reprovado duas vezes; o corte "hoje × proposta" resolveu |
| Quatro gerações em paralelo | Computador travado |
