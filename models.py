from pydantic import BaseModel, ConfigDict, Field


class Investimento(BaseModel):
    # As descrições e os exemplos só aparecem na documentação (/docs):
    # não mudam nenhuma regra de validação.
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "nome": "Tesouro Selic 2029",
                    "tipo": "renda_fixa",
                    "valor_aquisicao": 1000.0,
                    "valor_atual": 1087.5,
                }
            ]
        }
    )

    nome: str = Field(description="Nome do ativo, como aparece na corretora.")
    tipo: str = Field(description="Categoria livre usada no relatório, por exemplo renda_fixa, acao ou fii.")
    valor_aquisicao: float = Field(description="Quanto foi investido, em reais.")
    valor_atual: float = Field(description="Quanto o ativo vale hoje, em reais.")
