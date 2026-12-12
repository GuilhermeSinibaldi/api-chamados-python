from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="API de Chamados", version="1.0.0")


class ChamadoCreate(BaseModel):
    titulo: str = Field(..., min_length=3, max_length=100)
    descricao: str = Field(..., min_length=5, max_length=500)
    prioridade: str = Field(default="media", pattern="^(baixa|media|alta)$")


class Chamado(ChamadoCreate):
    id: int
    status: str = "aberto"


chamados_db: list[Chamado] = []
proximo_id = 1


@app.get("/chamados", response_model=list[Chamado])
def listar_chamados():
    return chamados_db


@app.get("/chamados/{chamado_id}", response_model=Chamado)
def obter_chamado(chamado_id: int):
    for chamado in chamados_db:
        if chamado.id == chamado_id:
            return chamado
    raise HTTPException(status_code=404, detail="Chamado não encontrado")


@app.post("/chamados", response_model=Chamado, status_code=201)
def criar_chamado(dados: ChamadoCreate):
    global proximo_id
    novo = Chamado(
        id=proximo_id,
        titulo=dados.titulo,
        descricao=dados.descricao,
        prioridade=dados.prioridade,
        status="aberto",
    )
    chamados_db.append(novo)
    proximo_id += 1
    return novo


@app.put("/chamados/{chamado_id}", response_model=Chamado)
def atualizar_chamado(chamado_id: int, dados: ChamadoCreate):
    for i, chamado in enumerate(chamados_db):
        if chamado.id == chamado_id:
            atualizado = Chamado(
                id=chamado.id,
                titulo=dados.titulo,
                descricao=dados.descricao,
                prioridade=dados.prioridade,
                status=chamado.status,
            )
            chamados_db[i] = atualizado
            return atualizado
    raise HTTPException(status_code=404, detail="Chamado não encontrado")


@app.delete("/chamados/{chamado_id}", status_code=204)
def remover_chamado(chamado_id: int):
    for i, chamado in enumerate(chamados_db):
        if chamado.id == chamado_id:
            chamados_db.pop(i)
            return
    raise HTTPException(status_code=404, detail="Chamado não encontrado")
