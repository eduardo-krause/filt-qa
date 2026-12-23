# Lotes e importação de XML

## Cadastro de lote (`/fiscal/lotes`)
- Form: `input#lote` (máx. 19), item, origem, fabricação, validade; o tipo vem de `ITEM_FILIAL.TIPO_LOTE`. Semente grava também `LOTE_SEMENTE`.
- Lote com movimentação fica todo bloqueado. Repetição (filial + número + item + fabricação + validade) abre "Aviso" com link para o existente.
- Filtro em `.p-sidebar` (Esc fecha); lista só a filial logada.

## Lote em notas
- Entrada: após a quantidade abrem "Lotes"/"Lote"; lote igual na filial é reaproveitado ("Carregado lotes existentes").
- Saída: "Seleção de Lotes" aceita quantidade acima do saldo; o Salvar devolve "Saldo insuficiente ... com o lote".
- Excluir nota apaga os lotes que ficam sem movimentação; é bloqueado se o lote já teve saída.
- Manutenção de Lotes (`/fiscal/manutencao-lotes`): item, lote de origem, justificativa → lotes de destino (`#quantidade-<ID_LOTE>`).

## Importação XML (`/nota/nota-fiscal-importacao-xml`)
- Arquivo → Natureza → Fornecedor (casado pelo CNPJ) → Item (Dados Lote por linha) → Impostos → Financeiro → Finalizar abre a nota em nova aba → Concluir → Salvar. Grava `TIPO_INCLUSAO` AUTOMATICA.
- Cancelar em "Dados Lote" oferece restaurar os dados do XML.
- Item sem peso no cadastro bloqueia o salvamento.
- [regra] Com informações idênticas no Relacionamento CFOP da Configuração de Importação XML, a Operação Fiscal não é preenchida (o usuário preenche) e a nota fica inelegível para a entrada simplificada.
