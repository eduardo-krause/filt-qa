# Baixa de Duplicatas e Gestão de Caixa/Bancos (financeiro)

## Baixa de Duplicatas
Rota `/financeiro/acerto-financeiro-baixa`.
- Filtrar **sem Data de Emissão/Vencimento** abre a confirmação "Nenhuma data de emissão e vencimento foi informada, deseja filtrar mesmo assim? **Sim/Não**".
- Selecionar a duplicata + **Baixar** abre o modal "Acerto Financeiro - <data>" (Data da Baixa = **hoje** por padrão).
- Forma **Dinheiro** exige **Valor\*** e **Conta Bancária/Caixa\*** (autocomplete) → **Salvar** da forma → **Concluir**.
- Serve para originar baixas reais que depois são estornadas (ver `estorno-de-duplicatas.md`).

## Gestão Caixa e Bancos
Rota `/financeiro/caixas-contas`.
- Lista as contas com saldo; clicar numa conta abre o **extrato** com colunas Data Lançamento / Situação / Documento / Descrição / Crédito / Débito / Saldo e o botão **"Ocultar Estornos"**.
