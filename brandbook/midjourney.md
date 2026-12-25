# Midjourney — inserts e artes conceituais

O Midjourney gera matéria-prima visual; o KV, o Claude e o HyperFrames fazem direção de arte, diagramação, autoria e motion. Priorizar fotos reais autorizadas e licenciadas. Usar geração para metáforas, ilustrações, colagens e texturas, nunca para simular documentação, pessoas reais ou pratos reais do acervo.

## Integração
- Sessão Chrome existente: operação manual. Claude prepara prompts; operador gera, escolhe e baixa; Claude importa e anima localmente.
- MCP oficial: programa limitado anunciado em outubro de 2026. Ativar somente após acesso autorizado pelo fornecedor.
- AceDataCloud: https://github.com/AceDataCloud/MidjourneyMCP. Endpoint de terceiros https://midjourney.mcp.acedata.cloud/mcp. Exige conta/credencial AceDataCloud com acesso prévio ao serviço, atualmente fora do catálogo público; não usa a assinatura Chrome. Não instalar nem acionar sem aprovação de acesso, termos e custo. Descoberta de ferramentas não prova acesso à geração. Não guardar tokens no Git.
- Não utilizar automação não autorizada do navegador ou Discord, bots, cookies ou credenciais compartilhadas. Nenhuma contratação ou chamada paga sem aprovação. Não enviar acervo privado a terceiros sem autorização. Conferir direitos e visibilidade do plano.
- Fontes: https://docs.midjourney.com/hc/en-us/articles/32083055291277-Terms-of-Service e README do projeto acima (verificados em 2026-12-25).

## Prompt master
Em inglês: assunto, metáfora visual, enquadramento, materialidade, luz, atmosfera, espaço negativo e proporção. São Paulo, sofisticação, provocação, poesia visual, modernismo brasileiro e editorial independente. Preto #080808, papel #F4F3EF, concreto, cinza quente e laranja #E4572E pontual. O HEX gerado não é garantido: aplicar token exato localmente. Não gerar tipografia, marca, assinatura ou personagem; usar sprites oficiais.

Modelo:
[subject and visual metaphor], [framing], Brazilian modernist editorial art direction, São Paulo material culture, restrained analog print texture, high contrast monochrome ink and warm paper, [optional single burnt orange accent], intentional negative space, [lighting] --ar [ratio] --no text, watermark, logo

Style Reference: usar imagens aprovadas e autorizadas. Códigos --sref e --p somente se reais e aprovados; não inventar. Conferir parâmetros do modelo ativo. 9:16 para Reel, 4:5 para feed, 1:1 para insert, 16:9 para plano horizontal.

## Ilustração: brutalismo + Bauhaus
Lierson recusa ilustração genérica. **É proibido desenhar cena, comida, objeto ou ícone em código** (SVG, CSS, formas vetoriais simples): o resultado parece banco de ícone. O código compõe texto, molduras, filetes e diagramas do KV; ilustração é foto real ou arte do Midjourney.

Quando a ideia pedir ilustração:
1. `python scripts/midjourney.py "assunto em inglês" --preset bauhaus` para uma cena, ou `--preset pecas` para objetos separados que serão montados aqui.
2. O agente gera no Chrome, na conta de Lierson, com poucas gerações por peça, e escolhe a variação de fundo mais liso e peças mais separadas. Limpar antes as referências que sobraram na barra de criação. Se aparecer login, CAPTCHA, termo novo ou cobrança, parar e chamar Lierson. Até a arte chegar, a cena usa foto real ou só tipografia; nunca um desenho provisório.
3. `python scripts/recorte.py` separa as peças com transparência. Se o recorte morder peças claras, usar `--tolerancia 11`.
4. A montagem segue a grade do KV: massa pesada, círculo, barra, arco e diagonal, com laranja em um só ponto. As peças entram uma a uma, na palavra falada. Em vídeo, a montagem é stop motion: cada recorte cai no lugar a 15 quadros por segundo, com borda branca de tesoura e sombra curta, e pronta continua com um respiro leve de papel. A animação do próprio Midjourney também pode ser usada.

Este é o caminho padrão para todo asset, imagem, insert ou montagem que não exista no acervo.

Para comparar variações da mesma coisa, use as mesmas peças em todas: gere uma folha só e monte cada versão.

## Presets
- Metáfora editorial: objeto isolado, ideia visual única, contraste e espaço negativo.
- Colagem analógica: papel recortado, offset, fotocópia, tinta.
- Textura: concreto, papel, impressão, sem formas gratuitas.
- Insert de humor: caricatura de objeto fictício, traço preto e impressão vintage, contorno branco adicionado localmente.
- Fundo modernista: volumes abstratos, sombra dura, sem alegar lugar real.
- Comida: ilustração conceitual explicitamente identificada; para prato real, buscar fotografia licenciada.

## Fluxo
1. Ler brand.json, CLAUDE.md e motion. Priorizar acervo e Vecteezy licenciado; não gerar por conveniência.
2. Rodar scripts/midjourney.py para preparar fila JSON/TXT, por cena. Operador gera no site https://www.midjourney.com/create ou utiliza conector expressamente autorizado.
3. Salvar resultado em output/<projeto>/inserts/. Registrar prompt, provedor, job/link se disponível, data, licença, aprovação e indicação de geração.
4. Revisar qualidade; preparar máscara alpha localmente. Não confundir quadriculado gravado com transparência.
5. HyperFrames anima inserts; texto e assinatura aplicados pelo KV. Personagem oficial fala durante toda narração em off. Revisar em escala de celular.
