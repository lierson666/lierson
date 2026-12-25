# Motion Lierson — narrador oficial

**Toda narração em off em vídeo de motion da marca Lierson exige o personagem Lierson em cena, falando em sincronia com a voz.** Não vale só aparecer na abertura ou assinatura. Não se aplica a vídeos sem narração ou de outras marcas.

## Biblioteca
[CHARACTER SHEET — Drive oficial](https://drive.google.com/drive/folders/165bgirvsAEsOfqUJACFwfn6mzAAd_BvS).
Três originais RGB de 4928 × 3712, cada um com 9 × 5 rostos. Total 135 posições (algumas semelhantes). A pasta SPRITES PNG contém recortes RGBA individuais 640 × 640 com contorno branco, nomes em português e catalog.json. Os nomes descrevem visualmente poses, não certificam fonemas. A aparência colorida do personagem é uma exceção autorizada à paleta monocromática, sem mudar a paleta gráfica #E4572E.

- Usar os originais aprovados, nunca gerar outro rosto.
- Cabeça flutuante, sem corpo, sem acessórios, com recorte intencionalmente tosco. Sem morphing, realismo ou suavização exagerada.
- Âncora superior central comum; preservar escala e validar olhos/mandíbula em sequência. Não deformar.
- Poses fechadas em silêncio e M/B/P; abertura pequena/média/grande conforme a fala; O/U arredondados; E/I mais horizontais; F/V, L, S/Z, CH/J usar a aproximação visual mais adequada. Se não houver uma pose fiel, indicar a limitação.
- Reações pontuais (ironia, surpresa, riso, irritação, dúvida) orientadas pelo sentido; jamais sortear expressões a cada frame.
- Trocas secas em cadência de aproximadamente 12 poses/s; manter expressões por tempo suficiente; fechar boca nas pausas.
- Voz original gravada por Lierson. Não clonar voz.
- Personagem permanece visível durante toda a narração, com pequenas mudanças de posição, sem cobrir texto, comida, créditos ou legendas. Reservar área segura. Não exportar como aprovado sem revisão humana.

## Carrossel + Reel
Um argumento, duas peças. Gancho, contexto, desenvolvimento, argumento, conclusão e CTA de compartilhar. O Reel é adaptado a 1080 × 1920, não um vídeo estático de seis PNGs. Animar texto e fotografia separadamente, cortes com propósito, alternar fotos reais de origens diferentes por cena, ritmo poético/editorial, preservar assinatura, @lierson, site e crédito. Usar Rethink Sans e laranja oficial. Narração pode expandir a ideia; não precisa ler cada slide. Legendas curtas em português, sincronizadas, legíveis; sem áudio, entregar roteiro para Lierson gravar, nunca simular entrega final.

## Uso local
1. Sincronizar Git. Produzir carrossel aprovado via scripts/render.py.
2. Gravar áudio original. Marcar os intervalos das cenas e legendas a partir do áudio; mapear visemas por escuta/alinhamento e escolher IDs no motion/character-catalog.json. Usar HyperFrames local para transcrição quando disponível (verificar suporte pt-BR; revisar). Não chamar serviços pagos ou externos sem autorização.
3. Localizar SPRITES PNG no Drive sincronizado. Se não existir, executar: `python scripts/character.py "/pasta/CHARACTER SHEET" "/pasta/CHARACTER SHEET/SPRITES PNG"`.
4. Executar `python scripts/motion.py output/tema narracao.wav "/pasta/SPRITES PNG" output/tema-motion --timing timing.json`. GSAP local do RAIZ-STUDIO por padrão, ou --gsap /caminho/gsap.min.js. FFmpeg deve estar no PATH.
5. Executar `hyperframes lint output/tema-motion`, `hyperframes validate output/tema-motion` e `hyperframes render output/tema-motion --fps 30 -o output/tema-motion/reel.mp4` (ou usar o binário local do RAIZ-STUDIO). Revisar cortes, autoria, áudio, legendas, personagem, área segura. Entregar MP4, HTML editável, timing.json, relatório e carrossel. Nunca publicar na rede social.
6. O gerador oferece um protótipo de animação por amplitude RMS quando não recebe visemas; isso NÃO é lip-sync fonético. Ajustar antes de entregar como final. A duração por cena sem timing é provisória. O relatório começa sempre com finalApproved=false.

### timing.json
```json
{"scenes":[{"start":0,"end":3},{"start":3,"end":6}],"visemes":[{"start":0.2,"end":0.35,"id":"f1_r01_c08"}],"captions":[{"start":0,"end":1.4,"text":"Conceito não é decoração."}]}
```
Exemplo de duas cenas para 6 segundos; adaptar ao número de slides e duração real. IDs correspondem ao catálogo.

## Git
O repositório é público no momento: não fazer commit dos arquivos de imagem, gravações, conteúdo licenciado ou caminhos pessoais. Somente regras, catálogo de nomes/IDs e scripts. Originais e sprites permanecem no Drive autorizado. O editor necessita acesso à pasta. Não repetir cópias do KV no RAIZ-STUDIO.
