from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import get_db
import schemas
import services

app = FastAPI(
    title="API Carrinho de Compras",
    description="API RESTful aplicando separação de camadas e responsabilidade única.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/produtos", tags=["Catálogo"], summary="Listar todos os produtos")
def listar_produtos(db: Session = Depends(get_db)):
    return services.listar_produtos(db)

@app.post("/api/carrinho", response_model=schemas.CarrinhoResposta, tags=["Carrinho"], summary="Criar novo carrinho")
def criar_carrinho(db: Session = Depends(get_db)):
    return services.criar_carrinho(db)

@app.get("/api/carrinho/{carrinho_id}", response_model=schemas.CarrinhoResposta, tags=["Carrinho"], summary="Consultar carrinho")
def consultar_carrinho(carrinho_id: int, db: Session = Depends(get_db)):
    return services.consultar_carrinho(db, carrinho_id)

@app.post("/api/carrinho/{carrinho_id}/itens", response_model=schemas.CarrinhoResposta, tags=["Carrinho"], summary="Adicionar ou atualizar item")
def adicionar_item(carrinho_id: int, item_in: schemas.ItemAdd, db: Session = Depends(get_db)):
    return services.adicionar_item(db, carrinho_id, item_in)

@app.put("/api/carrinho/{carrinho_id}/itens/{produto_id}", response_model=schemas.CarrinhoResposta, tags=["Carrinho"], summary="Alterar quantidade do item")
def alterar_quantidade(carrinho_id: int, produto_id: int, quantidade: int, db: Session = Depends(get_db)):
    return services.alterar_quantidade(db, carrinho_id, produto_id, quantidade)

@app.delete("/api/carrinho/{carrinho_id}/itens/{produto_id}", response_model=schemas.CarrinhoResposta, tags=["Carrinho"], summary="Remover item")
def remover_item(carrinho_id: int, produto_id: int, db: Session = Depends(get_db)):
    return services.remover_item(db, carrinho_id, produto_id)

@app.post("/api/carrinho/{carrinho_id}/cupom", response_model=schemas.CarrinhoResposta, tags=["Carrinho"], summary="Aplicar cupom")
def aplicar_cupom(carrinho_id: int, cupom_in: schemas.CupomAdd, db: Session = Depends(get_db)):
    return services.aplicar_cupom(db, carrinho_id, cupom_in)

@app.delete("/api/carrinho/{carrinho_id}/cupom", response_model=schemas.CarrinhoResposta, tags=["Carrinho"], summary="Remover cupom")
def remover_cupom(carrinho_id: int, db: Session = Depends(get_db)):
    return services.remover_cupom(db, carrinho_id)

@app.post("/api/carrinho/{carrinho_id}/checkout", tags=["Carrinho"], summary="Finalizar compra")
def finalizar_carrinho(carrinho_id: int, db: Session = Depends(get_db)):
    return services.finalizar_carrinho(db, carrinho_id)