from pydantic import BaseModel
from typing import List, Optional
from decimal import Decimal

class ItemAdd(BaseModel):
    produtoId: int
    quantidade: int

class CupomAdd(BaseModel):
    codigoCupom: str

class ProdutoResumo(BaseModel):
    descricaoProduto: str
    precoLiquido: Decimal
    quantidadeEstoque: int

    class Config:
        from_attributes = True

class ItemResposta(BaseModel):
    produto_id: int
    quantidade: int
    precoItem: Decimal
    produto: ProdutoResumo

    class Config:
        from_attributes = True

class CupomResumo(BaseModel):
    codigoCupom: str
    percentualDesconto: Decimal

    class Config:
        from_attributes = True

class CarrinhoResposta(BaseModel):
    id: int
    status: str
    subtotal: Decimal
    desconto: Decimal
    total: Decimal
    cupom: Optional[CupomResumo] = None
    itens: List[ItemResposta] = []

    class Config:
        from_attributes = True