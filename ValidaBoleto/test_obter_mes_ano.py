import datetime

from mes_ano import obter_mes_ano


def test_cota_de_janeiro_gerada_em_dezembro():
    assert obter_mes_ano('01', datetime.datetime(2026, 12, 22)) == 'Janeiro/2027'


def test_cota_gerada_no_proprio_mes():
    assert obter_mes_ano('01', datetime.datetime(2027, 1, 5)) == 'Janeiro/2027'
    assert obter_mes_ano('12', datetime.datetime(2026, 12, 9)) == 'Dezembro/2026'


def test_cota_gerada_no_mes_anterior():
    assert obter_mes_ano('02', datetime.datetime(2027, 1, 23)) == 'Fevereiro/2027'
    assert obter_mes_ano('12', datetime.datetime(2026, 11, 24)) == 'Dezembro/2026'


def test_cota_sem_zero_a_esquerda():
    assert obter_mes_ano('7', datetime.datetime(2026, 6, 26)) == 'Julho/2026'
