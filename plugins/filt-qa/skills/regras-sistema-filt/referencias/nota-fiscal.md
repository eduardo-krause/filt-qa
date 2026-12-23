No banco de cada cliente (schema `CLIENTE_<codigo>`), a tabela **`NOTA_FISCAL`** tem a coluna **`ENTRADA_SAIDA`** (`varchar(1)`) que identifica se a nota é de entrada (`'E'`) ou saída (`'S'`), de acordo com a natureza de operação (`ID_NATUREZA_OPERACAO_FILIAL` → `NATUREZA_OPERACAO_FILIAL`). Colunas relacionadas na mesma tabela: `DATA_ENTRADA_SAIDA` e `HORA_ENTRADA_SAIDA`. Confirmado em `CLIENTE_<id>`: valores existentes só `'E'` e `'S'`.

Ver `ref_database_connection.md` para acesso ao MySQL de homologação.

## Cancelamento, complemento e XML
- Cancelar: ⋮ › Cancelar Nota → motivo → Salvar (`ID_SITUACAO_DOCUMENTO` = 3).
- ⋮ da nota autorizada: "Exportar XML" e "Imprimir" (DANFE em nova aba).
- Devolução de venda por nota de entrada copia o desconto unitário da venda.
- Complementar (Documentos Referenciados → nota → Itens): no complemento de valor a quantidade é inteira e o unitário recalcula mantendo o total.

## CT-e
- [regra] CT-e de entrada com Entrada/Saída: depois de salvo o campo fica bloqueado.
- CT-e de saída: o Item Predominante vem com um espaço no início e a SEFAZ rejeita (`proPred`); remover o espaço.

## NFS-e
- Salvar a nota de serviço já transmite. "Código de tributação nacional" é obrigatório.
- Com modelo RPS, códigos 990301/990303/990305 abrem os blocos de imóvel, operação imobiliária e ajustes IBS/CBS.
- Arrendamento (99.03): CIB com 8 caracteres e NBS 1.1002.10.00 ou 1.1002.20.00.
- Cancelar NFS-e: Motivo e Justificativa (15–100 caracteres); com duplicata baixada é preciso estornar antes.
