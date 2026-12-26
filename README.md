# Skills úteis

Três ajudantes de graça para o Claude (e outros agentes que leem `SKILL.md`), feitos para o dia a dia. Sem cadastro e sem chave de API.

| Skill | Peça assim | Baixar |
|---|---|---|
| **Conferir pagamento** | "Confere esse Pix antes de eu pagar" | [confere-pagamento.zip](https://github.com/okauaalves/skills-uteis/raw/master/dist/confere-pagamento.zip) |
| **Limpar foto** | "Tira a localização dessa foto" | [limpa-foto.zip](https://github.com/okauaalves/skills-uteis/raw/master/dist/limpa-foto.zip) |
| **Que fonte é essa** | "Que fonte é a desse print?" | [que-fonte.zip](https://github.com/okauaalves/skills-uteis/raw/master/dist/que-fonte.zip) |

## Instalar no app do Claude

1. Baixe o `.zip` (o link baixa o arquivo direto). Não precisa descompactar.
2. Deixe ligada a opção de execução de código e criação de arquivos, em **Settings > Capabilities**.
3. Em **Customize > Skills**, clique em **+**, depois **Create skill** e **Upload a skill**. Em versões mais novas, o caminho é **Plugins > Add > Upload plugin**.
4. Abra uma conversa nova e peça em português.

## Instalar no Claude Code ou Codex

```bash
npx skills add okauaalves/skills-uteis
```

## O que cada uma faz (e não faz)

**Conferir pagamento** lê o código do Pix, boleto ou conta e mostra valor, vencimento, banco ou nome, e se os dígitos conferem. Ela **não sabe se a cobrança é verdadeira**: um golpe pode ter um código perfeito. Compare o nome no app do banco.

**Limpar foto** mostra e apaga GPS, aparelho, data e outros dados escondidos, numa cópia. O que aparece na imagem continua aparecendo.

**Que fonte é essa** compara o print com 39 famílias gratuitas e mostra as 5 mais parecidas. Em testes com textos desenhados pelo navegador, usando só fontes da lista, ela acertou a primeira posição em 40 de 40 prints simples, 24 de 24 com letras espaçadas e 24 de 24 borrados. Prints reais (foto, efeito, inclinação) tendem a acertar menos, e fonte fora da lista nunca é identificada.

## Privacidade

Os scripts não usam a internet. Mas o que você anexa numa conversa é enviado ao serviço de IA que você usa: não anexe o que não poderia mostrar a ele.

## Testar

```bash
pip install pillow
python testar.py
```

## Licença

Código: MIT. As fontes em `skills/que-fonte/fontes` têm licença própria, em `skills/que-fonte/licencas`.
