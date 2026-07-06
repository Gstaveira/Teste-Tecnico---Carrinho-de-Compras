export interface Produto {
  id: number;
  descricaoProduto: string;
  quantidadeEstoque: number;
  precoLiquido: number;
}

export interface ItemCarrinho {
  produto_id: number;
  quantidade: number;
  precoItem: number;
}

export interface Carrinho {
  id: number;
  status: string;
  subtotal: number;
  desconto: number;
  total: number;
  itens: ItemCarrinho[];
}