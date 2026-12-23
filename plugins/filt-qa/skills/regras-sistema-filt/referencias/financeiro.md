# Financeiro

## Acerto Financeiro
- As formas dependem da natureza (`NATUREZA_OPERACAO_FORMA_PAGAMENTO`). Adiantamento/Crédito Devolução só aparecem se a pessoa tiver saldo.
- Duplicata: Forma Parcelamento → Gerar → (vencimento editável na grade) → Salvar → Concluir. Forma com data fixa no passado devolve 400 sem mensagem na tela.
- Cartão: Cobrança Manual, Crédito/Débito, À Vista/Parcelado, Operadora, Bandeira, NSU, Código de Autorização → Adicionar → Salvar → Concluir. Gera título CARTAO quitado + recebível DUPLICATA da operadora.
- Cheque: `#banco`, `#numeroAgencia`, `#numeroConta`, `#numeroCheque`; "Cheque Terceiros" libera nome e identificação. Cheque cancelado pode ser reaproveitado após confirmação.

## Lançamento Financeiro (`/financeiro/lancamento-financeiro/form`)
- Natureza, Pessoa (pode abrir "Limite de crédito"), Conta Contábil, Valor → Salvar → Acerto → **Salvar de novo**. Não há campo de Data de Entrada: grava o dia da criação.

## Baixa, estorno e cartões
- Baixa de Duplicatas (`/financeiro/acerto-financeiro-baixa`): exige Estabelecimento; sem datas pede confirmação. Marcar a linha pelo checkbox → Baixar. Recebível de cartão não aparece aqui.
- Recebimento Cartões › "Acertar Cartões": Administradora libera as datas → marcar o cartão → Filtrar → Baixar.
- Estorno (`/financeiro/estorno`): Data Baixa obrigatória; linhas agrupadas por `GRUPO_BAIXA`.

## Moeda indexadora
- Natureza com "Utiliza moeda indexadora"; cotação em Moeda Diária (`/fiscal/moeda-diaria/form`, tabela `MOEDA_DIARIA`).
- No lançamento digita-se o valor na moeda; o valor em R$ fica calculado e bloqueado. Grava `DOCUMENTO_FINANCEIRO_MOEDA_INDEXADORA` (cotação com 2 casas).
- Baixa: tem "Data Cotação" (a cotação vem da Moeda Diária da data). A quitação usa o saldo em R$ e a diferença vira Variação Cambial; pagar acima do saldo é recusado. Exige as contas de Variação Cambial na Configuração da Contabilização.
- A baixa grava `DOCUMENTO_FINANCEIRO_BAIXA_MOEDA_INDEXADORA`.
