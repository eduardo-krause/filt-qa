# Relatórios

## Geral
- Filtros em painel lateral, que pode abrir sozinho e cobrir o menu e o botão de filial. O ⋮ (`#dropdown-help`) pode só aparecer depois de filtrar.
- O botão Limpar pode apagar também o campo Empresa/Estabelecimento.
- Autocomplete de Pessoa lista só ativas; nomes iguais vêm com o CNPJ na frente.
- Campos dia/mês: digitar uma tecla por vez, senão o valor embaralha.
- Logo do PDF vem de `FILIAL.URL_LOGO`.

## Por relatório
- Pedido de Venda (`/vendas/relatorios/pedido-venda`): Sintético, Analítico, Antecipação (este tem "Data Acerto"). Com várias filiais há uma aba por estabelecimento; só o Analítico exporta todas.
- Ordem de Entrega (`/vendas/relatorios/ordem-entrega`): Situação Todos/Pendente/Entregue/Sem Ordem; Sem Ordem desabilita a Previsão de Entrega da Ordem. Totalizadores só no PDF.
- Clientes (`/vendas/relatorios/clientes`): "Inativo = Somente" só traz inativos sem Pessoa informada.
- Vendas por Representante (`/vendas/relatorios/venda-representante`): PDF analítico, sintético e CSV.
- Contas a Receber / a Pagar: com Moeda Indexadora aparece Data de Cotação (não aceita futura); sem cotação a API devolve 400. `?pessoaId=` preenche a pessoa.
- Contas a Pagar: a Posição retroativa filtra pela Data de Entrada.
- Pedido de Compra (`/compras/relatorios/pedido-compra`): ⋮ só tem Imprimir.
- Agendar envio: filtrar primeiro para aparecer "Agendar Envio"; tabelas `AGENDAMENTO_RELATORIO` e `_USUARIO`.
