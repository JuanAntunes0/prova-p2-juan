import os
from typing import List, Generator
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from pydantic import BaseModel, Field, field_validator

# Configuração do Banco de Dados via Variável de Ambiente
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/ecom_dev")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Modelo de Dados ORM - SQLAlchemy
class ProdutoModel(Base):
    __tablename__ = "produtos"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False)
    preco = Column(Float, nullable=False)
    estoque = Column(Integer, default=0)
    ativo = Column(Boolean, default=True)

# Schemas de Validação - Pydantic
class ProdutoBase(BaseModel):
    nome: str = Field(..., min_length=1, description="Nome do produto não pode ser vazio")
    preco: float = Field(..., description="Preço em reais")
    estoque: int = Field(default=0)
    ativo: bool = Field(default=True)

    @field_validator('nome')
    @classmethod
    def nome_nao_vazio(cls, v: str) -> str:
        if not v.strip():
            raise ValueError('O nome do produto não pode ser composto apenas por espaços em branco.')
        return v.strip()

    @field_validator('preco')
    @classmethod
    def preco_maior_que_zero(cls, v: float) -> float:
        if v <= 0:
            raise ValueError('O preço deve ser maior que zero.')
        return v

class ProdutoCreate(ProdutoBase):
    pass

class ProdutoResponse(ProdutoBase):
    id: int

    class Config:
        from_attributes = True

# Inicialização da Aplicação
app = FastAPI(title="API de Gerenciamento de Produtos")

# Criação das tabelas para o ambiente de desenvolvimento
# (Nos testes, isso será controlado pela fixture do conftest)
if os.getenv("TESTING") != "True":
    Base.metadata.create_all(bind=engine)

# Injeção de Dependência da Sessão do Banco
def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Endpoints da API
@app.get("/produtos", response_model=List[ProdutoResponse], status_code=status.HTTP_200_OK)
def listar_produtos(db: Session = Depends(get_db)):
    return db.query(ProdutoModel).all()

@app.post("/produtos", response_model=ProdutoResponse, status_code=status.HTTP_201_CREATED)
def criar_produto(produto: ProdutoCreate, db: Session = Depends(get_db)):
    db_produto = ProdutoModel(
        nome=produto.nome,
        preco=produto.preco,
        estoque=produto.estoque,
        ativo=produto.ativo
    )
    db.add(db_produto)
    db.commit()
    db.refresh(db_produto)
    return db_produto

@app.get("/produtos/{id}", response_model=ProdutoResponse, status_code=status.HTTP_200_OK)
def buscar_produto_por_id(id: int, db: Session = Depends(get_db)):
    db_produto = db.query(ProdutoModel).filter(ProdutoModel.id == id).first()
    if not db_produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return db_produto

@app.delete("/produtos/{id}", status_code=status.HTTP_204_NO_CONTENT)
def deletar_produto(id: int, db: Session = Depends(get_db)):
    db_produto = db.query(ProdutoModel).filter(ProdutoModel.id == id).first()
    if not db_produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    db.delete(db_produto)
    db.commit()
    return