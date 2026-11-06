# Estorno de Duplicatas (financeiro)

Rota `/financeiro/estorno` (menu ERP » Processos » Financeiro » Estorno).

## Tela e filtro
- O filtro fica numa **sidebar à direita**, aberta pelo ícone de funil (`.ph-funnel`) no topo direito; vem **aberta na carga fresca** e some para fora da viewport quando fechada.
- Rádios de tipo de título: `p-radiobutton input[value="RECEBER"|"PAGAR"|"CARTOES"]` (name `tipoDocumento`). **Trocar o tipo reseta as datas** do filtro para o padrão.
- A listagem **só popula após clicar Filtrar** (`button[form=formFiltro]`). O clique precisa ser **normal** (do Playwright); `el.click()` via JS **não submete** o formulário.
- Os `p-calendar` do filtro **não commitam** o modelo quando a data é só digitada (o campo mostra a data, mas o filtro ignora). Para filtrar por data, usar o **picker** (abrir o calendário e clicar o dia) ou deixar o intervalo padrão.

## Listagem e seleção
- As baixas são agrupadas por **`GRUPO_BAIXA`** (coluna "Baixa"). Selecionar = marcar o checkbox `.p-checkbox-box` da linha.
- O botão **Estornar** (canto superior direito) aparece depois que há linha selecionada.
- Três abas: **Duplicatas a Receber**, **Duplicatas a Pagar** e **Cartões** (esta com colunas Data do Acerto/Crédito, Administradora, NSU, Valor Bruto/Líquido; filtra liquidações de recebível de cartão).

## Modal de confirmação e gravação
- Modal "Tem certeza que deseja estornar? / Data do estorno*" com botões **Não/Sim**.
- O campo **Data do estorno** é um `p-calendar` que **abre preenchido com a data de hoje**. Digitar uma data **fora do intervalo permitido limpa o campo**; confirmar com o campo vazio dá validação **"Obrigatório"** e não conclui.
- Concluir grava `DOCUMENTO_FINANCEIRO_BAIXA.DATA_ESTORNO` = data escolhida (+ `ID_USUARIO_ESTORNO`), põe `DOCUMENTO_FINANCEIRO.SITUACAO_DOCUMENTO = ABERTO` e `VALOR_BAIXADO = 0`. Toast **"Estorno realizado com sucesso!"**.

## Regra — intervalo de datas liberado no calendário de estorno
No campo **Data do estorno**, os dias **habilitados** vão:
- **mínimo** = a **data da baixa mais recente entre as baixas selecionadas** (quando há várias baixas selecionadas, vale a mais recente, não a mais antiga);
- **máximo** = **hoje**.

Dias anteriores à data da baixa e dias futuros ficam **bloqueados**. O intervalo é **recalculado a cada abertura** do modal — não fica preso na seleção anterior. Baixa feita hoje → apenas o dia de hoje fica habilitado.

## Banco
- `DOCUMENTO_FINANCEIRO`: `PAGAR_RECEBER`, `SITUACAO_DOCUMENTO`, `VALOR_DOCUMENTO_FINANCEIRO`, `VALOR_BAIXADO`, `NUMERO_DOCUMENTO`, `ID_CARTAO`.
- `DOCUMENTO_FINANCEIRO_BAIXA`: `DATA_BAIXA`, `DATA_ESTORNO`, `GRUPO_BAIXA`, `ID_DOCUMENTO_FINANCEIRO`, `VALOR_DOCUMENTO_FINANCEIRO_BAIXADO`, `ID_FILIAL_BAIXA`.
- Baixa de recebível de cartão = documento com `ID_CARTAO` preenchido.

Veja também: `baixa-de-duplicatas.md` (originar baixas para testar o estorno) e `cartao-a-receber.md`.
