import pytest

from ampere.rag.chunking import carregar_chunks, dividir_markdown

DOC = """# Política X

## Primeira

Corpo um.

## Segunda

- item a
- item b
"""


def test_um_chunk_por_secao():
    chunks = dividir_markdown(DOC, "x.md")
    assert [c.secao for c in chunks] == ["Primeira", "Segunda"]


def test_chunk_leva_titulo_do_documento_e_da_secao():
    primeiro = dividir_markdown(DOC, "x.md")[0]
    assert primeiro.texto == "# Política X\n\n## Primeira\n\nCorpo um."


def test_corpo_nao_vaza_para_o_chunk_vizinho():
    primeiro, segundo = dividir_markdown(DOC, "x.md")
    assert "item a" not in primeiro.texto
    assert "Corpo um" not in segundo.texto


def test_id_identifica_fonte_e_secao():
    assert dividir_markdown(DOC, "x.md")[1].id == "x.md#Segunda"


def test_documento_sem_titulo_falha():
    with pytest.raises(ValueError, match="sem título"):
        dividir_markdown("## Solta\n\ntexto", "y.md")


def test_base_de_conhecimento_real_vira_chunks():
    chunks = carregar_chunks()
    assert {c.fonte for c in chunks} == {"entrega.md", "garantia.md", "reembolso.md"}
    assert all(c.texto.startswith("# Política de ") for c in chunks)
    assert len({c.id for c in chunks}) == len(chunks)  # ids únicos
