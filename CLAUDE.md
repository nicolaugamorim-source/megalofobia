# Megalofobia: Planeta Ymir — brief para Claude Code

Mod de Minecraft **26.2 (Java), Fabric**. O jogador é um investigador enviado para o planeta alienígena colossal **Ymir**. Responde ao utilizador sempre em **português**, de forma direta e organizada.

## Stack e build
- Fabric Loader 0.20.1, Loom 1.19-SNAPSHOT, Fabric API 0.161.1+26.2, **Java 25**, Gradle 9.8.2 (wrapper incluído), mapeamentos **mojmap** (26.x não é ofuscado).
- Pacote Java: `pt.nicolau.megalofobia`. Namespace dos recursos: `megalo` (modid `megalofobia`).
- `./gradlew build` gera `build/libs/megalofobia-<versão>.jar`. A versão está em `gradle.properties`.
- O CI (`.github/workflows/build.yml`) compila em cada push e, no `main`, publica uma release `dev-N` com o jar.
- APIs novas do 26.x que já usámos e que funcionam:
  - `GuiGraphicsExtractor`, com `extractRenderState` / `extractBackground` / `extractTooltip`.
  - `ValueInput`/`ValueOutput` para guardar dados; `Identifier` (o antigo ResourceLocation).
  - `AbstractContainerScreen(menu, inv, title, w, h)`; `ServerPlayer.sendSystemMessage(c, true)`.
  - `UseEntityCallback` para interagir com entidades (em vez de fazer override de `interact`).

## Estrutura
- `src/main/java/...`
  - `Megalofobia.java`: registos de blocos, itens, BEs, menus e entidades, e a aba criativa "Ymir".
  - `Catalogo.java`: pesquisas (item → tempo, info, receitas desbloqueadas) e as 9 receitas de fabrico.
  - `Pesquisas.java`: attachment persistente e sincronizado com as pesquisas de cada jogador.
  - `Veiculos.java`: 16 cores e RGB, melhorias (motor, blindagem, suspensão; nível máximo 3) e custos.
  - `Protecao.java`: impede partir blocos da estação (caixa à volta de `storage megalo:estado` bx/by/bz), exceto a tag `megalo:colheita` e o modo criativo.
  - `maquina/`: `MaquinaBlock` (FACING + ATIVO), BEs e menus da mesa de pesquisa, da mesa de fabricação e da mesa de veículos. Os botões usam `clickMenuButton`, sem pacotes custom.
  - `entidade/VeiculoEntidade.java`: carro e submarino. A condução é autoritativa no cliente (WASD); o submarino segue o pitch da câmara. Shift + bater recolhe o veículo para item.
  - `item/`: `VeiculoItem` (põe o veículo no mundo e chama `megalo:veiculo/pecas_<tipo>` com `{cor,risca,rgb,rgb_risca}`) e `OvoItem` (spawn da lula).
  - `cliente/`: ecrãs e `NoopRenderer` para os veículos. O modelo visual são `item_display` montados como passageiros.
- `src/main/resources/data/megalo` (datapack embutido):
  - worldgen: noise settings, 13 biomas, árvores colossais, icebergs, arcos e slabs de suavização;
  - override do `dimension_type` overworld com min_y −2032 e altura 4064;
  - estruturas `.nbt`;
  - funções: arranque e escolha do local da base, cutscene, kit, step assist (Shift+Saltar), IA da lula, regras (sem mobs vanilla, portais desativados) e peças dos veículos.
- `src/main/resources/assets/megalo`: modelos, texturas, lang `pt_pt`/`en_us`, GUIs e o panorama do ecrã inicial.
- `tools/gen/*.py`: **geradores em Python** de quase todos os recursos.
  - `worldgen2.py`: terreno e biomas.
  - `detalhes.py`: detalhe de superfície e árvores.
  - `estacao.py`: estação de pesquisa.
  - `lula.py`: Lula Colossal.
  - `funcs.py`: funções do datapack e traduções.
  - `veiculos.py`: submarino e ícones.
  - `buggy.py`: buggy v4.
  - `java_assets.py`: máquinas, itens e GUIs.
  - `panorama.py`: panorama do ecrã inicial.
  - `nbtt.py`: escritor de NBT que valida blocos e propriedades.
  - ⚠️ Os scripts têm caminhos absolutos (`/home/claude/mod/src`, `/home/claude/ref/...`). Para os usar, muda `OUT` para `src/main/resources`. O `nbtt.py` precisa dos dados de blocos do misode/mcmeta 26.2 (`summary/blocks`). Ordem de execução: `veiculos.py` antes de `buggy.py`.

## Já feito (v0.7.1)
- **Mundo**: sem ecrã de escolha de tipo de mundo e altura de construção máxima.
  - Terreno realista esticado à volta do nível do mar: montanhas de 400–500 blocos, muita terra, rios largos, oceanos e fossas.
  - 13 biomas (selva jurássica, vale nebuloso, planalto místico, picos rochosos, montanhas geladas, tundra, mar glacial com icebergs, deserto colossal, canhões, savana, rio largo, fossa abissal, oceano antigo).
  - Estratos e gradiente de altitude (neve, gravilha, terra grossa), musgo e slabs a suavizar.
  - Árvores colossais orgânicas.
- **Regras**: sem mobs vanilla; portais do Nether e do End não acendem.
- **Estação de pesquisa** no spawn, numa zona plana escolhida por amostragem, com terraplanagem e alicerces. É o design original melhorado:
  - 2 pisos, fachada com pilares salientes, varanda, toldo, jardim no telhado e antena;
  - laboratório futurista, 2 cápsulas com camas laranja;
  - estufa com trigo, cenoura, batata, beterraba, bagas e melancia.
  - Fica protegida mas utilizável.
- **Cutscene** inicial de 10 s com legendas da LYRA (PT/EN) e kit inicial com livro.
- **Lula Colossal** (~100 blocos, estilo Cobblemon, 59 peças de display, nada na horizontal):
  - IA: mantém a profundidade, cerca o jogador e ataca;
  - spawn natural nos oceanos e ovo próprio.
- **Máquinas**:
  - mesa de pesquisa: metes um item, aprendes se é comestível e como se planta, e desbloqueias receitas;
  - mesa de fabricação: receitas bloqueadas por pesquisa;
  - mesa de veículos: fabrica o carro e o submarino, escolhe a cor e aplica melhorias.
- **Veículos** como entidades Java conduzíveis.
  - Buggy v4: box-UV 1:1, cores sólidas com sombreamento nas arestas, rodas de 16 lados com jante em plano transparente, para-brisas, grelha, matrícula e espelhos em planos.
- Itens: placa de liga, circuito, motor, cristal de sonar, casco pressurizado. Comidas vegetais: ração de campo, pão proteico, barra de algas.
- Aba criativa, traduções PT/EN e panorama do ecrã inicial.

## Falta (prioridade)
1. **Testar no jogo** a v0.7.x e corrigir erros de runtime:
   - entrar e conduzir os veículos;
   - ecrãs das máquinas;
   - spawn da estação;
   - texturas e transparência do buggy em `item_display`.
2. **Submarino**: refazer com a técnica do buggy v4. Formato do submarino do Alex's Caves, estilo e cores do buggy, vidro da cúpula em planos.
3. **Modelos no Blockbench**: passar o buggy, o submarino e a lula para `.bbmodel`, para os editar à mão. Há o plugin MCP do Blockbench em `http://localhost:3000/bb-mcp`.
4. **Radar**: encontra estruturas do mod (bússola/ecrã com direção e distância).
5. **Terminal de armazenamento** estilo Applied Energistics, com HDDs como itens que guardam N tipos.
6. Máquinas com 2 blocos de altura ou 2x2x2 e animações mais ricas (modelos animados tipo Oritech, `BlockEntityRenderer`).
7. Proteção da base: confirmar que a caixa (dx −9..15, dy −12..21, dz −9..11) cobre a estação nova.

## Ideias para depois
- **Fauna de Ymir**: um mob por bioma, todos com ovo e estilo Cobblemon.
  - Exemplos: leviatã das fossas, manadas de herbívoros gigantes na savana, aves planadoras nos picos, enguias luminosas nos rios.
- **Progressão por pesquisa**: um diário da LYRA com entradas desbloqueadas, e a mesa de pesquisa a dar "dados" que se gastam em upgrades.
- **Sobrevivência alienígena**: oxigénio ou pressão nas fossas (o submarino resolve), frio nas montanhas geladas e calor no deserto, com fatos de proteção a fabricar.
- **Estruturas**: destroços de naves, postos avançados abandonados, ruínas de uma civilização antiga, ninhos de criaturas colossais. O radar mostra-as.
- **Escala megalofóbica**: esqueletos gigantes no fundo do mar, sombras de criaturas a passar por baixo do submarino, sons graves à distância e eventos raros (a lula a passar).
- **Agricultura**: plantas alienígenas para pesquisar e cultivar na estufa, com efeitos (visão noturna, resistência ao frio).
- **Veículos**: drone de exploração, mini-mecha para escalar e melhorias do submarino (sonar, holofote, profundidade máxima).
