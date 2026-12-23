# PDV

- Entrar por `/pdv` → "Acessar PDV" (abrir a rota do app direto cai num layout sem menu).
- O usuário precisa ter uma pessoa com atribuição Vendedor. Caixa e pré-vendas ficam no estabelecimento do terminal.
- Shift+Enter vai ao pagamento: Dinheiro Shift+F1, Cartão F2, Pix F4, Cheque F7, Duplicata F8. "Adicionar pagamento" → "Incluir pagamento"; excedente vira troco.
- Pix manual exige Conta Pix. Preço unitário é bloqueado.
- Pré-venda (Alt+P): Shift+N nova; faturar com Shift+Enter. Sair sem concluir deixa `EM_FATURAMENTO` e ela some da lista.
- Sem permissão de faturar, o botão fica desabilitado / "Acesso negado".
