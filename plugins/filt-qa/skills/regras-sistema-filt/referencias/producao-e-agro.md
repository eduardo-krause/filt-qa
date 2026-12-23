# Ordem de produção e agro

## Ordem de Produção (`/producao-interna/ordem-producao`)
- Gerar monta a Produção; só grava no Salvar, que já movimenta estoque (saída das matérias-primas, entrada do produto). Salvar de novo refaz os movimentos sem duplicar.
- Cancelar/Excluir estornam o estoque; só ordem aberta é excluída; com apontamento vinculado há bloqueio.
- O setor pode preencher e travar a natureza. Natureza sem "natureza para baixar matéria-prima" é barrada ao salvar.
- Local de estoque da matéria-prima lista só locais com saldo do item.

## Receituário e SIAGRO
- Pedido: botão "Receituário" na linha do item abre o modal "Defensivo".
- Avulso (`/reag/receituario-agronomico`): busca a nota pelo número + série → Carregar → editar cada linha pelo lápis (receituário padrão, quantidade, equipamento). ⋮ › "Nota Fiscal de Origem" abre a nota.
- SIAGRO (PR) (`/reag/geracao-siagro`): gera `receita.csv` e `venda.csv` (ISO-8859-1). Nota cancelada sai dos arquivos. O filtro guarda o último estabelecimento.
- Devolução de Embalagens: escolher a Pessoa antes do Estabelecimento (a pessoa limpa o estabelecimento).

## Produtor rural
- Registrar Atividades: há filtro oculto com os mesmos rótulos (usar o id). Configuração de patrimônio exige ao menos uma máquina.
- Recomendação Agronômica: Fazenda → Área → Cultivar (cultivar e percentual por talhão obrigatórios) → Itens.
