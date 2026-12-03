import math

import pytest

from ampere.nucleo.config import Config
from ampere.rag.embeddings import EmbedderFalso, EmbedderFastEmbed


def similaridade(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))  # vetores já normalizados


def test_vetores_tem_a_dimensao_configurada():
    embedder = EmbedderFalso(dimensao=32)
    vetores = embedder.embutir_documentos(["um texto", "outro texto"])
    assert [len(v) for v in vetores] == [32, 32]


def test_vetor_e_normalizado():
    vetor = EmbedderFalso().embutir_consulta("prazo de reembolso")
    assert math.isclose(sum(x * x for x in vetor), 1.0)


def test_e_deterministico():
    embedder = EmbedderFalso()
    assert embedder.embutir_consulta("garantia") == embedder.embutir_consulta("garantia")


def test_textos_com_palavras_em_comum_ficam_mais_proximos():
    embedder = EmbedderFalso(dimensao=256)
    consulta = embedder.embutir_consulta("prazo de reembolso")
    perto, longe = embedder.embutir_documentos(
        ["reembolso em até 7 dias, prazo corrido", "rastreamento enviado por e-mail"]
    )
    assert similaridade(consulta, perto) > similaridade(consulta, longe)


@pytest.mark.integration
def test_embedder_local_aproxima_pergunta_da_resposta_certa():
    """Baixa o modelo na 1ª execução (~0,2 GB); não gasta token."""
    config = Config(_env_file=None)
    embedder = EmbedderFastEmbed(config.modelo_embedding, config.dimensao_embedding)
    consulta = embedder.embutir_consulta("Qual o prazo de reembolso?")
    reembolso, rastreio = embedder.embutir_documentos(
        ["Compras podem ser devolvidas em até 7 dias corridos.", "O rastreio vai por e-mail."]
    )
    assert len(consulta) == config.dimensao_embedding
    assert similaridade(consulta, reembolso) > similaridade(consulta, rastreio)
