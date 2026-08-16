from pydantic import BaseModel

class Investimento(BaseModel):
    nome: str
    tipo: str
    valor_aquisicao: float
    valor_atual: float