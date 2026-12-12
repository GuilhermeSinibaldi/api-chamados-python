from fastapi.testclient import TestClient
from app.main import app, chamados_db

client = TestClient(app)


def setup_function():
    chamados_db.clear()


def test_criar_e_listar_chamado():
    resposta = client.post(
        "/chamados",
        json={
            "titulo": "Trocar cabo de rede",
            "descricao": "Ponto de rede sem sinal na sala 02",
            "prioridade": "alta",
        },
    )
    assert resposta.status_code == 201
    dados = resposta.json()
    assert dados["id"] == 1
    assert dados["status"] == "aberto"

    lista = client.get("/chamados")
    assert lista.status_code == 200
    assert len(lista.json()) == 1


def test_validacao_prioridade_invalida():
    resposta = client.post(
        "/chamados",
        json={
            "titulo": "Teste inválido",
            "descricao": "Prioridade fora do padrão aceito",
            "prioridade": "urgente_maxima",
        },
    )
    assert resposta.status_code == 422


def test_atualizar_e_remover_chamado():
    criado = client.post(
        "/chamados",
        json={
            "titulo": "Atualizar impressora",
            "descricao": "Instalar driver atualizado no micro",
            "prioridade": "media",
        },
    ).json()

    chamado_id = criado["id"]
    att = client.put(
        f"/chamados/{chamado_id}",
        json={
            "titulo": "Atualizar impressora de rede",
            "descricao": "Driver instalado e fila testada",
            "prioridade": "baixa",
        },
    )
    assert att.status_code == 200
    assert att.json()["titulo"] == "Atualizar impressora de rede"

    rem = client.delete(f"/chamados/{chamado_id}")
    assert rem.status_code == 204

    consulta = client.get(f"/chamados/{chamado_id}")
    assert consulta.status_code == 404
