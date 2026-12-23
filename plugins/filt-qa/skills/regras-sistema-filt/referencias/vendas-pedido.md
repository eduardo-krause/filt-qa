# Vendas: pedido, ordem de entrega e antecipação

## Pedido de venda (`/vendas/pedido` → Novo)
- Modal "Condições de Venda": os campos exigidos variam por base (`/vendas/configuracao-venda`, accordion "Abertura do Pedido", tabela Opção/Exibe/Obrigatório). Forma de pagamento só aparece depois de uma natureza que gera financeiro.
- Com Cartão/Duplicata aparece Forma de parcelamento e o campo de data vira "Data último pagamento" (`#dataPagamento`); data que não bate com o parcelamento faz o Confirmar não fazer nada.
- Cliente com duplicata vencida abre "Aviso" → Fechar. Vendedor: digitar (a seta não filtra).
- Item: `input[placeholder*="Pesquise o item"]` + Enter (só itens com preço de venda) → "ADICIONAR" (texto no card) → painel "Adicionar Item ao carrinho" → Confirmar → botão "Carrinho" (`/vendas/carrinho?id=`).
- Item agrotóxico exige "Equipamento de Aplicação" e "Busca de Receituário Padrão" (lista só padrões do registro MA do item); sem os dois o Confirmar fica desabilitado, sem mensagem. O receituário do item grava em `PEDIDO_ITEM_RECEITUARIO.ID_REAG_RECEITUARIO_PADRAO`.
- Concluir Pedido exige Tipo do Frete e Faturamento; sem eles o botão não faz nada. Pode cair em ANALISE → Aprovação de Pedido (CPF, senha e motivo do aprovador). Toast fixo pode cobrir o botão: fechar antes.
- Grid: agrupa por cliente; expandir pela seta à esquerda do nome.
- O id de `/vendas/carrinho?id=` nem sempre é igual ao número do pedido.
- Menu ⋮ do pedido é dropdown Bootstrap `#dropdown-help`.
- Card Frete é accordion (`span.title`): `#valorFrete`, `#valorTotalFrete`, `p-dropdown#tipoDoFrete`.

## Status e consulta
- Faixa de status: `app-status-bar-pedido .status`. Pendente/Aprovado azul; Análise/Parcialmente entregue roxo; Reprovado/Negado amarelo; Faturado/Totalmente entregue verde; Cancelado vermelho.
- Consulta Pedido (`/vendas/consulta-pedido`): botão "Legendas"; a coluna Ações só tem imprimir.

## Cancelamento e edição
- ⋮ › Cancelar: parcial = quantidade + motivo → Processar; total = preencher o motivo ANTES de "Cancelar Todos" → Sim. Grava `PEDIDO_ITEM.QUANTIDADE_CANCELADA` e `PEDIDO_ITEM_CANCELADO`.
- Saldo comprometido em solicitação de entrega aprovada aparece como Saldo 0 e bloqueado.
- Cancelar pedido com antecipação vinculada é bloqueado ("Desvincule a antecipação para continuar").
- Editar pedido aprovado pede confirmação e volta para PENDENTE; ordem de entrega já criada continua APROVADO.

## Ordem de entrega e faturamento
- Criar: `#quantidadeEntrega-N` (máscara com as casas da unidade) + "Selecionar Lotes" (inputs `#quantidade-N`, vem sugerido pela validade) → Confirmar → Adicionar. Exige estoque; sem saldo o campo de quantidade fica desabilitado.
- Faturar: ícone `i.ph-currency-circle-dollar` → Itens › Próximo → Assinatura (receituário) → Faturamento → Gerar Nota → Finalizar. Em entrega parcial o frete inteiro vai na 1ª nota.
- A linha da ordem só tem Imprimir e Excluir. Cancelar a NF da ordem devolve a ordem a APROVADO, com o lote ainda reservado.

## Venda futura
- GERAR NOTA abre a nota em outra aba (nova aba a cada clique). Cancelar a NF de venda futura cancela o pedido automaticamente, sem registro em `PEDIDO_ITEM_CANCELADO`, e apaga a duplicata.
- A nota de venda futura sai sem frete; o frete vai na remessa.
- Pedido aprovado já reserva: tipo de saldo 2 saída + tipo 6 entrada.

## Antecipação (`/vendas/antecipacao-financeira-pedido`)
- Estabelecimento, datas, Pessoa → Carregar → "Valor a baixar" + "Gerar antecipações" → só adiantamentos de CLIENTE → Salvar. O Salvar só habilita com "Valor a utilizar" = "Valor a baixar".
- Desvincular: ícone Histórico → lixeira "Desvincular adiantamento".
- GERAR NOTA com antecipação avisa e já traz o Adiantamento no acerto; cancelar a NF desfaz o vínculo e o adiantamento volta ABERTO.
