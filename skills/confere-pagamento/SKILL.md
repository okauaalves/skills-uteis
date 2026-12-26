---
name: confere-pagamento
description: "Confere um Pix copia e cola, um boleto ou uma conta antes de pagar: mostra o valor, o vencimento, o banco, o nome que está no código e se o código foi alterado. Use quando a pessoa colar um código Pix ou uma linha digitável, mandar foto de boleto, ou perguntar se uma cobrança é golpe."
license: MIT
---

# Conferir antes de pagar

1. Pegue o código como texto. Se vier uma foto ou PDF, transcreva a linha digitável e avise que um número lido errado aparece como erro de dígito: peça para a pessoa copiar o texto antes de concluir que há alteração.
2. Rode `python scripts/conferir.py "codigo"`.
3. Responda em linguagem simples: valor, vencimento, banco ou nome no código, e cada item de `alertas`.
4. Pergunte: "Quem você quer pagar, e quanto?". Compare com o resultado e aponte diferenças.

## O que dizer e o que não dizer

- `integro: false`: oriente a não pagar e a pedir a cobrança de novo pelo canal oficial de quem cobra.
- `integro: true` não significa que é seguro. Golpistas criam códigos válidos com o próprio nome ou conta. Nunca diga "pode pagar" nem "não é golpe".
- O banco do boleto é quem emitiu o código, não necessariamente quem recebe.
- O nome no Pix é o que foi escrito no código. O nome que vale é o que o app do banco mostra na confirmação.
- Se a pessoa já pagou e suspeita de golpe: procurar o banco imediatamente (no Pix, pedir o MED, Mecanismo Especial de Devolução) e registrar boletim de ocorrência.
- Não pague, não acesse links do código e não pesquise o dono de chaves, CPF ou telefone.
