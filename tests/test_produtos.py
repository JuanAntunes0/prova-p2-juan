import pytest

# 1. Listar produtos quando o banco está vazio
def test_listar_produtos_banco_vazio(client):
    response = client.get("/produtos")
    assert response.status_code == 200
    assert response.json() == []

# 2. Criar produto e verificar persistência no banco
def test_criar_produto_sucesso(client):
    payload = {"nome": "Mouse Gamer", "preco": 199.90, "estoque": 50, "ativo": True}
    response = client.post("/produtos", json=payload)
    assert response.status_code == 201
    
    data = response.json()
    assert "id" in data
    assert data["nome"] == payload["nome"]
    assert data["preco"] == payload["preco"]
    assert data["estoque"] == payload["estoque"]

# 3. Criar produto e verificar que aparece na listagem
def test_produto_criado_aparece_na_listagem(client):
    payload = {"nome": "Monitor 144Hz", "preco": 1299.00, "estoque": 10, "ativo": True}
    client.post("/produtos", json=payload)
    
    response = client.get("/produtos")
    assert response.status_code == 200
    lista = response.json()
    assert len(lista) == 1
    assert lista[0]["nome"] == "Monitor 144Hz"

# 4. Buscar produto por id — caso de sucesso (Usa fixture auxiliar)
def test_buscar_produto_por_id_sucesso(client, produto_existente):
    id_produto = produto_existente["id"]
    response = client.get(f"/produtos/{id_produto}")
    assert response.status_code == 200
    assert response.json()["nome"] == produto_existente["nome"]

# 5. Buscar produto com id inexistente — deve retornar 404
def test_buscar_produto_id_inexistente(client):
    response = client.get("/produtos/9999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Produto não encontrado"

# 6. Deletar produto — deve retornar 204
def test_deletar_produto_sucesso(client, produto_existente):
    id_produto = produto_existente["id"]
    response = client.delete(f"/produtos/{id_produto}")
    assert response.status_code == 204

# 7. Deletar produto e confirmar remoção com GET subsequente
def test_deletar_e_confirmar_remocao(client, produto_existente):
    id_produto = produto_existente["id"]
    # Deleta
    del_response = client.delete(f"/produtos/{id_produto}")
    assert del_response.status_code == 204
    # Confirma sumiço
    get_response = client.get(f"/produtos/{id_produto}")
    assert get_response.status_code == 404

# 8. Deletar produto inexistente — deve retornar 404
def test_deletar_produto_inexistente(client):
    response = client.delete("/produtos/9999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Produto não encontrado"

# 9. Teste parametrizado cobrindo payloads inválidos (Status 422)
@pytest.mark.parametrize("payload_invalido, campo_erro", [
    ({"nome": "", "preco": 50.0}, "nome"),                  # Nome vazio
    ({"nome": "   ", "preco": 50.0}, "nome"),                # Nome só com espaços
    ({"nome": "Cabo HDMI", "preco": 0.0}, "preco"),          # Preço igual a zero
    ({"nome": "Cabo HDMI", "preco": -10.5}, "preco"),        # Preço negativo
    ({"preco": 25.0}, "nome"),                               # Falta campo obrigatório
])
def test_validacao_payloads_invalidos(client, payload_invalido, campo_erro):
    response = client.post("/produtos", json=payload_invalido)
    assert response.status_code == 422

# 10. Teste de Isolamento A - Garante banco limpo e adiciona um item
def test_isolamento_ambiente_a(client):
    response_inicial = client.get("/produtos")
    assert response_inicial.status_code == 200
    assert len(response_inicial.json()) == 0  # <--- Linha corrigida aqui!
    
    client.post("/produtos", json={"nome": "Item Isolado A", "preco": 10.0})

# 11. Teste de Isolamento B - Garante que o item do Teste A sumiu completamente devido ao teardown
def test_isolamento_ambiente_b(client):
    # Se o isolamento falhar, o "Item Isolado A" vazaria para cá
    response = client.get("/produtos")
    assert response.status_code == 200
    assert response.json() == []