# Acervo fotográfico

Os originais ficam no Drive. O repositório guarda só o catálogo (`photo-index.json`) e a origem de cada pasta (`sources.json`).

## Ligar as pastas ao computador
O Google Drive para computador precisa estar instalado e as pastas, visíveis nele. `photos.py link`, sem mais nada, procura as pastas sozinho. Se não achar, vincule à mão:

```bash
.venv/bin/python scripts/photos.py link favoritas "/caminho/FOTOS QUE EU MAI GOSTO"
.venv/bin/python scripts/photos.py link burgers "/caminho/BURGERS"
.venv/bin/python scripts/photos.py link complementar "/caminho/FOTOS"
```

Os caminhos ficam em `photography/local.json`, fora do Git.

## Quando o acervo não tem a comida
1. Procure primeiro na galeria de Lierson. Só saia dela se a comida do texto não estiver lá.
2. Busque uma foto real, não gerada por IA. No Vecteezy, use o filtro Non-AI. No Wikimedia Commons, aceite só CC0, domínio público e CC BY.
3. Confirme que é mesmo aquela comida: título, descrição e imagem precisam bater. Na dúvida, escolha outra.
4. Foto CC BY leva crédito na legenda e entrada em `licensed/credits.json`. Foto gratuita do Vecteezy também pede crédito; confira a licença na página da foto.
5. **Foto de banco pago nunca entra neste repositório, que é público.** Guarde fora dele e aponte no briefing com `path` e um `id` como `vecteezy:12345`.
6. Entre no banco com a conta de Lierson já aberta no navegador. Se pedir senha, pare e peça a ele.

## Catalogar
`photos.py index <pasta>` acrescenta fotos novas com ID, dimensões e hash, sem descrição. `--subfolder` limita a busca. O ID do Drive é lido automaticamente no macOS; em outros sistemas a foto recebe um ID pelo conteúdo.

Descreva só o que foi visto. `status` diz a verdade sobre cada foto: `acessível, descrita` ou `acessível, não descrita`.

As descrições não afirmam quem são as pessoas. Fotos de terceiros, de crianças ou com marca de outra empresa em destaque pedem confirmação antes do uso.
