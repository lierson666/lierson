# Prompt para o designer

Cole no Claude Code (aba Code do app Claude ou terminal):

```text
Instale neste computador o KV oficial de Lierson Mattenhauer Jr e deixe pronto para eu produzir.

Fonte única: https://github.com/lierson666/lierson

1. Confira se há Git e Python 3.10 ou mais novo. Se faltar algum, me diga como instalar e espere.
2. Se ~/lierson não existir, rode: git clone https://github.com/lierson666/lierson.git ~/lierson
   Se já existir, rode: git -C ~/lierson pull --ff-only
3. Rode: python3 ~/lierson/scripts/setup.py
   Ele prepara o ambiente, instala a skill /kv-lierson e procura as fotos no Google Drive para computador.
4. Se alguma pasta de fotos não for encontrada, me explique como resolver usando ~/lierson/photography/guidelines.md. Os links das pastas estão em ~/lierson/photography/sources.json.
5. Leia ~/lierson/CLAUDE.md, ~/lierson/brandbook/direction.md e ~/lierson/docs/guia-social-media.md.
6. Teste: renderize ~/lierson/examples/conceito/brief.json em ~/lierson/output/teste e me mostre a prévia. Esse exemplo precisa das fotos do Drive.
7. Diga o que funcionou, o que ficou pendente e a versão do KV instalada.

Regras que valem sempre:
- A identidade permanece, a imagem muda. Cada slide tem uma foto diferente.
- Não altere cor, fonte, assinatura, rodapé nem topo. Mudança de marca só com aprovação de Lierson, no repositório.
- Não gere imagem de Lierson por IA e não redesenhe a assinatura.
- Não envie nada ao GitHub nem publique em redes sem minha ordem.
- Antes de cada produção, sincronize com o GitHub.

Depois disso, vou pedir as peças assim: /kv-lierson Crie um carrossel sobre <tema>.
```

Se a skill não aparecer logo após instalar, abra uma nova sessão do Claude Code.
