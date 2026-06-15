import os
import pytest
from fastapi.testclient import TestClient

# Sobrescreve as variáveis de ambiente ANTES de importar a aplicação main
os.environ["TESTING"] = "True"
os.environ["DATABASE_URL"] = "postgresql://postgres:password@localhost:5433/ecom_test"

from main import app, Base, engine, get_db, SessionLocal, ProdutoModel

@pytest.fixture(scope="function")
def client():
    """
    Fixture principal que prepara o banco de dados antes de cada teste,
    injeta a dependência de sessão limpa e limpa tudo ao final.
    """
    # (a) Cria as tabelas limpas no banco de dados real do Docker (Porta 5433)
    Base.metadata.create_all(bind=engine)
    
    # Configuração da sessão local para a substituição de dependência
    def override_get_db():
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()
            
    # (b) Aplica o dependency overrides no FastAPI
    app.dependency_overrides[get_db] = override_get_db
    
    # (c) Retorna o TestClient para a execução do teste
    with TestClient(app) as test_client:
        yield test_client
        
    # Limpeza preventiva das sobreposições de dependência
    app.dependency_overrides.clear()
    
    # (d) Destrói completamente o esquema no teardown para isolamento total
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def produto_existente(client):
    """
    Fixture auxiliar que pré-popula o banco isolado com um produto válido
    e retorna o payload contendo o ID gerado pelo PostgreSQL.
    """
    payload = {"nome": "Teclado Mecânico", "preco": 349.90, "estoque": 15, "ativo": True}
    response = client.post("/produtos", json=payload)
    return response.json()