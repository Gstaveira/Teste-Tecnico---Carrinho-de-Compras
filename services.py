from sqlalchemy.orm import Session
from fastapi import HTTPException
from decimal import Decimal
import models, schemas

def recalcular_carrinho(db: Session, carrinho: models.Carrinho):
    subtotal = sum((item.precoItem for item in carrinho.itens), Decimal('0.00'))
    desconto = Decimal('0.00')
    if carrinho.cupom:
        desconto = subtotal * (carrinho.cupom.percentualDesconto / Decimal('100'))
    total = subtotal - desconto

    carrinho.subtotal = subtotal
    carrinho.desconto = desconto
    carrinho.total = total
    
    db.commit()
    db.refresh(carrinho)
    return carrinho

def listar_produtos(db: Session):
    return db.query(models.Produto).all()

def criar_carrinho(db: Session):
    novo_carrinho = models.Carrinho()
    db.add(novo_carrinho)
    db.commit()
    db.refresh(novo_carrinho)
    return novo_carrinho

def consultar_carrinho(db: Session, carrinho_id: int):
    carrinho = db.query(models.Carrinho).filter(models.Carrinho.id == carrinho_id).first()
    if not carrinho:
        raise HTTPException(status_code=404, detail="Carrinho não encontrado.")
    return carrinho

def adicionar_item(db: Session, carrinho_id: int, item_in: schemas.ItemAdd):
    if item_in.quantidade <= 0:
        raise HTTPException(status_code=400, detail="A quantidade deve ser maior que zero.")

    carrinho = consultar_carrinho(db, carrinho_id)
    if carrinho.status == "Finalizado":
        raise HTTPException(status_code=400, detail="Carrinho já finalizado.")

    produto = db.query(models.Produto).filter(models.Produto.id == item_in.produtoId).first()
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado no catálogo.")

    item_existente = db.query(models.ItemCarrinho).filter(
        models.ItemCarrinho.carrinho_id == carrinho_id,
        models.ItemCarrinho.produto_id == item_in.produtoId
    ).first()

    nova_qtd = (item_existente.quantidade + item_in.quantidade) if item_existente else item_in.quantidade

    if nova_qtd > produto.quantidadeEstoque:
        raise HTTPException(status_code=400, detail=f"Estoque insuficiente. Disponível: {produto.quantidadeEstoque}")

    preco_calculado = nova_qtd * produto.precoLiquido

    if item_existente:
        item_existente.quantidade = nova_qtd
        item_existente.precoItem = preco_calculado
    else:
        novo_item = models.ItemCarrinho(
            carrinho_id=carrinho.id,
            produto_id=produto.id,
            quantidade=nova_qtd,
            precoItem=preco_calculado
        )
        db.add(novo_item)

    db.commit()
    db.refresh(carrinho)
    return recalcular_carrinho(db, carrinho)

def alterar_quantidade(db: Session, carrinho_id: int, produto_id: int, quantidade: int):
    if quantidade <= 0:
        raise HTTPException(status_code=400, detail="A quantidade deve ser maior que zero.")

    carrinho = consultar_carrinho(db, carrinho_id)
    if carrinho.status == "Finalizado":
        raise HTTPException(status_code=400, detail="Carrinho já finalizado.")

    produto = db.query(models.Produto).filter(models.Produto.id == produto_id).first()
    item = db.query(models.ItemCarrinho).filter(
        models.ItemCarrinho.carrinho_id == carrinho_id,
        models.ItemCarrinho.produto_id == produto_id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Item não encontrado no carrinho.")

    if quantidade > produto.quantidadeEstoque:
        raise HTTPException(status_code=400, detail=f"Estoque insuficiente. Limite: {produto.quantidadeEstoque}")

    item.quantidade = quantidade
    item.precoItem = quantidade * produto.precoLiquido
    db.commit()
    db.refresh(carrinho)
    return recalcular_carrinho(db, carrinho)

def remover_item(db: Session, carrinho_id: int, produto_id: int):
    carrinho = consultar_carrinho(db, carrinho_id)
    if carrinho.status == "Finalizado":
        raise HTTPException(status_code=400, detail="Carrinho já finalizado.")

    item = db.query(models.ItemCarrinho).filter(
        models.ItemCarrinho.carrinho_id == carrinho_id,
        models.ItemCarrinho.produto_id == produto_id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="O produto informado não existe neste carrinho.")

    db.delete(item)
    db.commit()
    db.refresh(carrinho)
    return recalcular_carrinho(db, carrinho)

def aplicar_cupom(db: Session, carrinho_id: int, cupom_in: schemas.CupomAdd):
    carrinho = consultar_carrinho(db, carrinho_id)
    if carrinho.status == "Finalizado":
        raise HTTPException(status_code=400, detail="Carrinho já finalizado.")

    cupom = db.query(models.Cupom).filter(models.Cupom.codigoCupom == cupom_in.codigoCupom).first()
    if not cupom:
        raise HTTPException(status_code=404, detail="Cupom inválido ou inexistente.")

    carrinho.cupom_id = cupom.id
    db.commit()
    db.refresh(carrinho)
    return recalcular_carrinho(db, carrinho)

def remover_cupom(db: Session, carrinho_id: int):
    carrinho = consultar_carrinho(db, carrinho_id)
    if carrinho.status == "Finalizado":
        raise HTTPException(status_code=400, detail="Carrinho já finalizado.")

    carrinho.cupom_id = None
    db.commit()
    db.refresh(carrinho)
    return recalcular_carrinho(db, carrinho)

def finalizar_carrinho(db: Session, carrinho_id: int):
    carrinho = consultar_carrinho(db, carrinho_id)
    if carrinho.status == "Finalizado":
        raise HTTPException(status_code=400, detail="Este carrinho já foi finalizado.")

    carrinho.status = "Finalizado"
    db.commit()
    return {"message": "Carrinho finalizado com sucesso!", "total": carrinho.total}