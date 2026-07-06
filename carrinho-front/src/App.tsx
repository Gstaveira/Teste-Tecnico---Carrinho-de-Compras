import { useEffect, useState } from 'react';
import { api } from './services/api';
import type { Produto, Carrinho } from './types';
import './App.css';

function App() {
  const [produtos, setProdutos] = useState<Produto[]>([]);
  const [carrinho, setCarrinho] = useState<Carrinho | null>(null);
  const [cupom, setCupom] = useState('');
  const [erro, setErro] = useState('');

  useEffect(() => {
    carregarDadosIniciais();
  }, []);

  const carregarDadosIniciais = async () => {
    try {
      const resProdutos = await api.get<Produto[]>('/produtos');
      setProdutos(resProdutos.data);

      const resCarrinho = await api.post<Carrinho>('/carrinho');
      setCarrinho(resCarrinho.data);
    } catch (error) {
      setErro("Falha ao carregar os dados iniciais da loja.");
    }
  };

  const adicionarAoCarrinho = async (produtoId: number) => {
    if (!carrinho || carrinho.status === "Finalizado") return;
    setErro('');
    try {
      const res = await api.post<Carrinho>(`/carrinho/${carrinho.id}/itens`, { produtoId, quantidade: 1 });
      setCarrinho(res.data);
    } catch (error: any) {
      setErro(error.response?.data?.detail || "Erro ao adicionar item.");
    }
  };

  const alterarQuantidade = async (produtoId: number, novaQuantidade: number) => {
    if (!carrinho || carrinho.status === "Finalizado") return;
    if (novaQuantidade <= 0) {
      removerItem(produtoId);
      return;
    }
    setErro('');
    try {
      const res = await api.put<Carrinho>(`/carrinho/${carrinho.id}/itens/${produtoId}?quantidade=${novaQuantidade}`);
      setCarrinho(res.data);
    } catch (error: any) {
      setErro(error.response?.data?.detail || "Erro ao atualizar quantidade.");
    }
  };

  const removerItem = async (produtoId: number) => {
    if (!carrinho || carrinho.status === "Finalizado") return;
    setErro('');
    try {
      const res = await api.delete<Carrinho>(`/carrinho/${carrinho.id}/itens/${produtoId}`);
      setCarrinho(res.data);
    } catch (error: any) {
      setErro(error.response?.data?.detail || "Erro ao remover item.");
    }
  };

  const aplicarCupom = async () => {
    if (!carrinho || !cupom) return;
    setErro('');
    try {
      const res = await api.post<Carrinho>(`/carrinho/${carrinho.id}/cupom`, { codigoCupom: cupom.toUpperCase() });
      setCarrinho(res.data);
    } catch (error: any) {
      setErro(error.response?.data?.detail || "Cupom inválido.");
    }
  };

  const removerCupom = async () => {
    if (!carrinho || carrinho.status === "Finalizado") return;
    setErro('');
    try {
      const res = await api.delete<Carrinho>(`/carrinho/${carrinho.id}/cupom`);
      setCarrinho(res.data);
      setCupom(''); // Limpa o campo de texto
    } catch (error: any) {
      setErro(error.response?.data?.detail || "Erro ao remover cupom.");
    }
  };

  const finalizarCompra = async () => {
    if (!carrinho) return;
    setErro('');
    try {
      await api.post(`/carrinho/${carrinho.id}/checkout`);
      setCarrinho({ ...carrinho, status: "Finalizado" });
      alert("Pedido finalizado com sucesso!");
    } catch (error: any) {
      setErro(error.response?.data?.detail || "Erro ao finalizar compra.");
    }
  };

  const getNomeProduto = (id: number) => {
    return produtos.find(p => p.id === id)?.descricaoProduto || "Produto";
  };

  const formatarMoeda = (valor: number) => {
    return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(valor);
  };

  if (!carrinho) return <div className="loading">Carregando loja...</div>;

  const totalItens = carrinho.itens.reduce((acc, item) => acc + item.quantidade, 0);

  return (
    <div className="app-container">
      <header className="navbar">
        <div className="navbar-content">
          <div className="logo">TechStore</div>
          <div className="nav-cart">
            🛒 Carrinho <span className="cart-count">{totalItens}</span>
          </div>
        </div>
      </header>
      
      {erro && <div className="toast-error">{erro}</div>}

      <main className="main-content">
        <section className="produtos-section">
          <h1 className="section-title">Produtos em Destaque</h1>
          <div className="grid-produtos">
            {produtos.map(p => (
              <div key={p.id} className="card-produto">
                <div className="imagem-placeholder">
                  <img src={`https://placehold.co/400x300/e2e8f0/475569?text=${p.descricaoProduto.split(' ')[0]}`} alt={p.descricaoProduto} />
                </div>
                <div className="card-body">
                  <h3 className="produto-nome">{p.descricaoProduto}</h3>
                  <div className="produto-info">
                    <span className="produto-preco">{formatarMoeda(p.precoLiquido)}</span>
                    <span className="produto-estoque">Restam: {p.quantidadeEstoque}</span>
                  </div>
                  <button 
                    className="btn-adicionar"
                    onClick={() => adicionarAoCarrinho(p.id)}
                    disabled={carrinho.status === "Finalizado" || p.quantidadeEstoque === 0}
                  >
                    {p.quantidadeEstoque === 0 ? "Esgotado" : "Adicionar ao Carrinho"}
                  </button>
                </div>
              </div>
            ))}
          </div>
        </section>

        <aside className="carrinho-sidebar">
          <div className="carrinho-header">
            <h2 className="titulo-carrinho">Resumo do Pedido</h2>
            <span className={`badge ${carrinho.status === 'Finalizado' ? 'badge-finalizado' : 'badge-aberto'}`}>
              {carrinho.status}
            </span>
          </div>

          <div className="itens-lista">
            {carrinho.itens.length === 0 ? (
              <div className="carrinho-vazio">Seu carrinho está vazio.</div>
            ) : (
              [...carrinho.itens].sort((a, b) => a.produto_id - b.produto_id).map((item, index) => (
                <div className="item-linha" key={index}>
                  <div className="item-detalhe">
                    <span className="item-nome">{getNomeProduto(item.produto_id)}</span>
                    
                    <div className="item-controles">
                      <button 
                        className="btn-qtd" 
                        onClick={() => alterarQuantidade(item.produto_id, item.quantidade - 1)}
                        disabled={carrinho.status === "Finalizado"}
                      >-</button>
                      <span className="item-qtd-num">{item.quantidade}</span>
                      <button 
                        className="btn-qtd" 
                        onClick={() => alterarQuantidade(item.produto_id, item.quantidade + 1)}
                        disabled={carrinho.status === "Finalizado"}
                      >+</button>
                      <button 
                        className="btn-remover" 
                        onClick={() => removerItem(item.produto_id)}
                        disabled={carrinho.status === "Finalizado"}
                      >Remover</button>
                    </div>

                  </div>
                  <span className="item-preco">{formatarMoeda(item.precoItem)}</span>
                </div>
              ))
            )}
          </div>

          <div className="cupom-box">
            <input 
              type="text" 
              placeholder="Cupom de desconto" 
              value={cupom}
              onChange={(e) => setCupom(e.target.value)}
              disabled={carrinho.status === "Finalizado" || carrinho.desconto > 0}
            />
            
            {carrinho.desconto > 0 ? (
              <button 
                className="btn-remover"
                style={{ padding: '0 1rem', marginLeft: '8px' }}
                onClick={removerCupom}
                disabled={carrinho.status === "Finalizado"}
              >
                Remover
              </button>
            ) : (
              <button 
                className="btn-aplicar"
                onClick={aplicarCupom}
                disabled={carrinho.status === "Finalizado" || !cupom}
              >
                Aplicar
              </button>
            )}
          </div>

          <div className="resumo-totais">
            <div className="linha-total subtotal">
              <span>Subtotal</span>
              <span>{formatarMoeda(carrinho.subtotal)}</span>
            </div>
            <div className="linha-total desconto">
              <span>Desconto</span>
              <span>- {formatarMoeda(carrinho.desconto)}</span>
            </div>
            <div className="linha-total total-final">
              <span>Total</span>
              <span>{formatarMoeda(carrinho.total)}</span>
            </div>
          </div>

          <button 
            className="btn-checkout"
            onClick={finalizarCompra}
            disabled={carrinho.status === "Finalizado" || carrinho.itens.length === 0}
          >
            Finalizar Compra
          </button>
        </aside>
      </main>
    </div>
  );
}

export default App;