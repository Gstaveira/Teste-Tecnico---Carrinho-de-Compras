import json
from database import SessionLocal, engine, Base
import models

# Garante que as tabelas sejam criadas no banco antes de inserir os dados
Base.metadata.create_all(bind=engine)

def seed_db():
    db = SessionLocal()
    try:
        # Lendo e inserindo Produtos
        with open("produtos.json", "r", encoding="utf-8") as f:
            produtos_data = json.load(f)
            for p in produtos_data:
                produto = models.Produto(
                    id=p["id"], 
                    descricaoProduto=p["descricaoProduto"], 
                    quantidadeEstoque=p["quantidadeEstoque"], 
                    precoLiquido=p["precoLiquido"]
                )
                db.merge(produto) # O merge insere ou atualiza, evitando duplicação

        # Lendo e inserindo Cupons
        with open("cupons.json", "r", encoding="utf-8") as f:
            cupons_data = json.load(f)
            for c in cupons_data:
                cupom = models.Cupom(
                    id=c["id"], 
                    codigoCupom=c["codigoCupom"], 
                    percentualDesconto=c["percentualDesconto"]
                )
                db.merge(cupom)
        
        db.commit()
        print("Tabelas criadas e dados inseridos com sucesso!")
    except Exception as e:
        print(f"Erro ao inserir dados: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_db()