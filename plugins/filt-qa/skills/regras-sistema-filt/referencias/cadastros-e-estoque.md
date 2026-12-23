# Cadastros e estoque

## Item
- Digitar a descrição abre "Validação Descrição"; "Utilizar" copia tipo, unidade, origem, NCM e tributações, mas não família nem locais de estoque.
- [regra] Os códigos de barras do item sugerido não são copiados. Sugestão de item não compartilhado pode ser usada várias vezes na mesma filial (IDs novos a cada salvamento); item compartilhado é recusado por duplicidade.
- Item copiado para outra filial vem sem local de estoque padrão: o Salvar não dispara nem avisa até preencher.
- Gênero 27 exige Produto ANP. Item similar exige conversão e fator e grava o vínculo inverso.
- DESCONTOS › "Replicar Para Tabelas De Preço": salvar o item antes; o tipo de desconto é o que o item já usa.

## Pessoa
- Endereço não tem "Inativo" (só o complemento). Indicador "Isento" grava IE = "ISENTO"; para IE vazia usar "Não Contribuinte".
- Formas de pagamento do cliente: `PESSOA_FORMA_PAGAMENTO`. Pode abrir tutorial cobrindo os campos (`.introjs-skipbutton`).

## Natureza, preço e outros
- Natureza de Operação: o `?id=` do form é o da natureza na filial, não o código. O tipo de documento troca o formulário.
- Parâmetro de Preço (`/precificacao/parametro-preco`): Margem Aplicada trava o custo em Última Compra; Projeção trava em Projetado.
- Salvar tabela de preço compartilhada pergunta se replica para as demais filiais.
- Cultivar (`/fiscal/cultivar`): filtro por código busca pelo início; Enter não filtra.

## Estoque
- Recálculo de Saldos (`/fiscal/recalculo-saldo-estoque`): Filtrar → marcar item → Próximo → Data Inicial → Recalcular.
- [regra] No recálculo, pedido de compra pendente soma em "A receber" e em "Disponível".
- Inventário: item em inventário aberto não entra em outro; item com lote só conta pela Seleção de Lotes; inventário fechado não é excluído.
- Transferência entre locais (`/fiscal/transferencia-locais-estoque`): exige natureza tipo TES; mesma filial; origem = destino é barrado; data só pelo calendário.
