"""Carrega os boletos de cada unidade sem ano nem lista de unidades digitados.

Uso: python migrar_boletos.py [--ensaio]
"""
import datetime
import logging
import os
import re
import sys

import psycopg2

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Base da origem: "sae" + unidade (2 dígitos) + ano (2 ou 4 dígitos), ex.: sae0127.
_PADRAO_BASE = re.compile(r'^sae(\d{2})(\d{2}|\d{4})$')


def ler_env(caminho):
    """Lê pares CHAVE=valor de um arquivo .env; arquivo ausente devolve dicionário vazio."""
    valores = {}
    if not os.path.exists(caminho):
        return valores
    with open(caminho, 'r', encoding='utf-8') as arquivo:
        for linha in arquivo:
            linha = linha.strip()
            if not linha or linha.startswith('#') or '=' not in linha:
                continue
            chave, valor = linha.split('=', 1)
            valores[chave.strip()] = valor.strip().strip('"').strip("'")
    return valores


def separar_base(nome, ano_atual):
    """Devolve (unidade, sufixo_ano, ano) se a base é do ano atual ou do seguinte; senão None."""
    achado = _PADRAO_BASE.match(nome)
    if not achado:
        return None
    unidade, sufixo = achado.groups()
    ano = int(sufixo) if len(sufixo) == 4 else 2000 + int(sufixo)
    if ano not in (ano_atual, ano_atual + 1):
        return None
    return unidade, sufixo, ano


def escolher_bases(ultima_geracao_por_base, ano_atual):
    """Escolhe, por unidade, a base com o boleto gerado mais recentemente.

    Entra: {nome_da_base: texto da última geração, ou None se a base não tem boleto}.
    Sai: lista ordenada de (unidade, sufixo_ano) para passar à migra_boleto.
    Base sem boleto nunca é escolhida; empate fica com o ano mais novo.
    """
    melhor = {}
    for nome, ultima_geracao in ultima_geracao_por_base.items():
        partes = separar_base(nome, ano_atual)
        if partes is None or not ultima_geracao:
            continue
        unidade, sufixo, ano = partes
        candidato = (str(ultima_geracao), ano, sufixo)
        if unidade not in melhor or candidato > melhor[unidade]:
            melhor[unidade] = candidato
    return sorted((unidade, dados[2]) for unidade, dados in melhor.items())


def _conectar_origem(config, base):
    conexao = psycopg2.connect(
        dbname=base,
        host=config['ORIGEM_HOST'],
        port=config.get('ORIGEM_PORT', '5432'),
        user=config['ORIGEM_USER'],
        password=config['ORIGEM_PASS'],
        connect_timeout=10,
    )
    conexao.set_session(readonly=True, autocommit=True)
    return conexao


def consultar_origem(config, ano_atual):
    """Devolve {nome_da_base: última geração de boleto} das bases do ano atual e do seguinte."""
    conexao = _conectar_origem(config, config.get('ORIGEM_DB_CATALOGO', 'postgres'))
    try:
        cursor = conexao.cursor()
        cursor.execute("SELECT datname FROM pg_database WHERE datname LIKE 'sae%' AND NOT datistemplate")
        nomes = [linha[0] for linha in cursor.fetchall() if separar_base(linha[0], ano_atual)]
    finally:
        conexao.close()

    resultado = {}
    for nome in nomes:
        try:
            conexao = _conectar_origem(config, nome)
            try:
                cursor = conexao.cursor()
                cursor.execute("SELECT max(data_gerado::text) FROM boleto")
                resultado[nome] = cursor.fetchone()[0]
            finally:
                conexao.close()
        except psycopg2.Error as erro:
            logger.warning("Base %s ignorada: %s", nome, str(erro).strip().splitlines()[0])
            resultado[nome] = None
    return resultado


def migrar(pares):
    """Chama a migra_boleto existente para cada (unidade, ano). Devolve as unidades que falharam."""
    from db import _DB_PARAMS

    falhas = []
    conexao = psycopg2.connect(**_DB_PARAMS)
    try:
        for unidade, sufixo in pares:
            try:
                cursor = conexao.cursor()
                cursor.execute("SELECT migra_boleto(%s, %s)", (unidade, sufixo))
                conexao.commit()
                cursor.close()
                logger.info("Unidade %s migrada da base sae%s%s", unidade, unidade, sufixo)
            except psycopg2.Error as erro:
                conexao.rollback()
                falhas.append(unidade)
                logger.error("Falha na unidade %s (ano %s): %s", unidade, sufixo, erro)
    finally:
        conexao.close()
    return falhas


def main(argumentos):
    ensaio = '--ensaio' in argumentos
    pasta = os.path.dirname(os.path.abspath(__file__))
    raiz = os.path.dirname(pasta)
    config = {**ler_env(os.path.join(raiz, '.env')), **ler_env(os.path.join(pasta, '.env')), **os.environ}
    faltando = [chave for chave in ('ORIGEM_HOST', 'ORIGEM_USER', 'ORIGEM_PASS') if not config.get(chave)]
    if faltando:
        print(f"Configuração ausente no .env (ValidaBoleto/ ou raiz): {', '.join(faltando)}")
        return 2

    ano_atual = datetime.date.today().year
    ultimas = consultar_origem(config, ano_atual)
    pares = escolher_bases(ultimas, ano_atual)
    if not pares:
        print("Nenhuma base com boleto encontrada na origem.")
        return 1

    for unidade, sufixo in pares:
        base = f"sae{unidade}{sufixo}"
        print(f"unidade {unidade} -> ano {sufixo} (última geração: {ultimas[base]})")
    if ensaio:
        print("Ensaio: nada foi migrado.")
        return 0

    falhas = migrar(pares)
    return 1 if falhas else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
