from sqlalchemy import Column, Integer, String, Numeric, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Produto(Base):
    __tablename__ = "produtos"
    id = Column(Integer, primary_key=True, index=True)
    descricaoProduto = Column(String, nullable=False)
    quantidadeEstoque = Column(Integer, nullable=False)
    precoLiquido = Column(Numeric(10, 2), nullable=False)

class Cupom(Base):
    __tablename__ = "cupons"
    id = Column(Integer, primary_key=True, index=True)
    codigoCupom = Column(String, unique=True, index=True, nullable=False)
    percentualDesconto = Column(Numeric(5, 2), nullable=False)

class Carrinho(Base):
    __tablename__ = "carrinhos"
    id = Column(Integer, primary_key=True, index=True)
    status = Column(String, default="Aberto")
    subtotal = Column(Numeric(10, 2), default=0)
    desconto = Column(Numeric(10, 2), default=0)
    total = Column(Numeric(10, 2), default=0)
    cupom_id = Column(Integer, ForeignKey("cupons.id"), nullable=True)
    cupom = relationship("Cupom")
    itens = relationship("ItemCarrinho", back_populates="carrinho")

class ItemCarrinho(Base):
    __tablename__ = "itens_carrinho"
    id = Column(Integer, primary_key=True, index=True)
    carrinho_id = Column(Integer, ForeignKey("carrinhos.id"))
    produto_id = Column(Integer, ForeignKey("produtos.id"))
    quantidade = Column(Integer, nullable=False)
    precoItem = Column(Numeric(10, 2), nullable=False)
    carrinho = relationship("Carrinho", back_populates="itens")
    produto = relationship("Produto")