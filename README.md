# API de Gerenciamento de Produtos - FastAPI + PostgreSQL + Docker

## Descrição

API REST para gerenciamento de produtos desenvolvida com FastAPI e SQLAlchemy, utilizando PostgreSQL como banco de dados. O projeto possui uma suíte de testes automatizados com Pytest executando contra um banco PostgreSQL isolado em Docker.

---

## Pré-requisitos

* Docker
* Docker Compose
* Python 3.11+
* Pip

---

## Como subir o banco de testes com Docker

Execute o comando abaixo na raiz do projeto:

```bash
docker-compose up -d
```

O Docker criará dois containers:

| Serviço | Porta | Banco     |
| ------- | ----- | --------- |
| db_dev  | 5432  | ecom_dev  |
| db_test | 5433  | ecom_test |

Verifique se os containers estão ativos:

```bash
docker ps
```

---

## Instalação das dependências

```bash
pip install -r requirements.txt
```

---

## Comando exato para executar os testes

```bash
pytest -v
```

Para visualizar também a cobertura:

```bash
pytest -v --cov=.
```

---

## Saída esperada do Pytest

Exemplo de execução bem-sucedida:

```text
============================= test session starts =============================
platform win32 -- Python 3.x.x
collected 11 items

tests/test_produtos.py::test_listar_produtos_banco_vazio PASSED
tests/test_produtos.py::test_criar_produto_sucesso PASSED
tests/test_produtos.py::test_produto_criado_aparece_na_listagem PASSED
tests/test_produtos.py::test_buscar_produto_por_id_sucesso PASSED
tests/test_produtos.py::test_buscar_produto_id_inexistente PASSED
tests/test_produtos.py::test_deletar_produto_sucesso PASSED
tests/test_produtos.py::test_deletar_e_confirmar_remocao PASSED
tests/test_produtos.py::test_deletar_produto_inexistente PASSED
tests/test_produtos.py::test_validacao_payloads_invalidos PASSED
tests/test_produtos.py::test_isolamento_ambiente_a PASSED
tests/test_produtos.py::test_isolamento_ambiente_b PASSED

============================== 11 passed ===============================
```

> Opcionalmente, pode ser inserido aqui um print da execução dos testes.

---

## Como funciona o isolamento entre testes

O isolamento é garantido pela fixture `client()` definida em `conftest.py`.

Fluxo executado para cada teste:

1. As tabelas são criadas no banco PostgreSQL de testes (`ecom_test`).
2. O FastAPI recebe uma sessão exclusiva de banco para aquele teste.
3. O teste é executado.
4. Ao final, todas as tabelas são removidas com:

```python
Base.metadata.drop_all(bind=engine)
```

Dessa forma, nenhum dado criado em um teste permanece disponível para os testes seguintes.

Os testes `test_isolamento_ambiente_a` e `test_isolamento_ambiente_b` comprovam esse comportamento:

* O teste A cria um produto.
* O teste B verifica que o banco inicia vazio.
* Se o isolamento falhar, o teste B falhará.

---

## Estrutura do Projeto

```text
.
├── main.py
├── conftest.py
├── docker-compose.yml
├── requirements.txt
├── pytest.ini
├── tests/
│   └── test_produtos.py
└── README.md
```
