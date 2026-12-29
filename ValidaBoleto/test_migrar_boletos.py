from migrar_boletos import escolher_bases, separar_base


def test_so_ano_atual():
    assert escolher_bases({'sae0126': '2026-11-24 00:00:00'}, 2026) == [('01', '26')]


def test_virada_boleto_de_janeiro_ja_gerado_na_base_nova():
    bases = {'sae0126': '2026-11-24 00:00:00', 'sae0127': '2026-12-22 00:00:00'}
    assert escolher_bases(bases, 2026) == [('01', '27')]


def test_base_nova_existe_mas_sem_boleto():
    bases = {'sae0126': '2026-11-24 00:00:00', 'sae0127': None}
    assert escolher_bases(bases, 2026) == [('01', '26')]


def test_segunda_via_de_dezembro_depois_do_lote_de_janeiro():
    bases = {'sae0126': '2026-12-26 00:00:00', 'sae0127': '2026-12-22 00:00:00'}
    assert escolher_bases(bases, 2026) == [('01', '26')]


def test_empate_fica_com_ano_novo():
    bases = {'sae0126': '2026-12-22 00:00:00', 'sae0127': '2026-12-22 00:00:00'}
    assert escolher_bases(bases, 2026) == [('01', '27')]


def test_unidade_nova_entra_sozinha():
    bases = {'sae0127': '2026-12-22 00:00:00', 'sae0727': '2026-12-22 00:00:00'}
    assert escolher_bases(bases, 2026) == [('01', '27'), ('07', '27')]


def test_janeiro_ignora_base_do_ano_anterior():
    bases = {'sae0126': '2026-12-26 00:00:00', 'sae0127': '2026-12-22 00:00:00'}
    assert escolher_bases(bases, 2027) == [('01', '27')]


def test_ano_com_quatro_digitos():
    assert escolher_bases({'sae012027': '2026-12-22 00:00:00'}, 2026) == [('01', '2027')]


def test_nome_fora_do_padrao():
    assert separar_base('saeteste', 2026) is None
    assert separar_base('Alunos', 2026) is None
    assert escolher_bases({'sae0125': '2025-11-24 00:00:00'}, 2026) == []
