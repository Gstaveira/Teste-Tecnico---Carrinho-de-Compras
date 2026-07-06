# Desafio Técnico - API Carrinho de Compras

Solução full-stack para simulação de um carrinho de compras, atendendo a todos os requisitos do desafio.

## Tecnologias Utilizadas
* **Back-end:** Python 3.11+, FastAPI, SQLAlchemy, PostgreSQL (Docker)
* **Front-end:** React (Vite), TypeScript, Axios

## Como Executar o Projeto

### 1. Banco de Dados
Na pasta `carrinho-python`, inicie o contêiner do PostgreSQL:
```bash
cd carrinho-python
docker-compose up -d
```

### 2. Back-end (API)
Crie o ambiente virtual, instale as dependências e popule o banco:
```bash
python -m venv venv
# No Windows: .\venv\Scripts\activate
# No Linux/Mac: source venv/bin/activate

python -m pip install fastapi[all] sqlalchemy psycopg2-binary

# Popular o banco (Seed de Produtos e Cupons)
python seed.py

# Iniciar o servidor
uvicorn main:app --reload
```
A documentação interativa (Swagger) ficará disponível em `http://localhost:8000/docs`.

### 3. Front-end (React)
Em um novo terminal, navegue até a pasta `carrinho-front`:
```bash
cd carrinho-front
npm install
npm run dev
```
Acesse a aplicação no link fornecido no terminal (geralmente `http://localhost:5173`).

---

## Decisões de Design e Premissas Assumidas

Para garantir um código escalável e pronto para produção, as seguintes premissas e padrões arquiteturais foram adotados:

1. **Separação de Camadas (SOLID):** A regra de negócio foi totalmente extraída dos controladores da API. 
   * `main.py`: Apenas roteamento e exposição dos endpoints.
   * `services.py`: Regras de negócio, cálculos e validações de estoque.
   * `schemas.py`: Contratos de entrada e saída (Pydantic).
   * `models.py`: Entidades de banco de dados e persistência.
2. **Precisão Monetária:** Foi evitado o uso de `float` devido aos conhecidos problemas de arredondamento de ponto flutuante. Todo o sistema financeiro (preços, subtotal, desconto e total) utiliza o tipo `Decimal` (no Python) e `Numeric` (no banco de dados).
3. **Regras de Cupons:** 
   * Assumiu-se que a aplicação de um novo cupom substitui o anterior automaticamente.
   * Foi criada uma rota extra (`DELETE /cupom`) para permitir que o usuário desista de usar o cupom antes de fechar a compra, recalculando o total dinamicamente.
4. **Proteção de Estado (Checkout):** O sistema utiliza uma trava rígida baseada em status. Carrinhos marcados como "Finalizado" bloqueiam qualquer requisição de alteração via API (HTTP 400), garantindo consistência transacional.
5. **Containerização do Banco:** O uso do PostgreSQL em Docker via `docker-compose` foi escolhido para eliminar atritos na avaliação do código, padronizando portas e credenciais.
