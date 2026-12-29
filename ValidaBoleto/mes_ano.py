MESES = {
    1: "Janeiro", 2: "Fevereiro", 3: "Março",
    4: "Abril", 5: "Maio", 6: "Junho",
    7: "Julho", 8: "Agosto", 9: "Setembro",
    10: "Outubro", 11: "Novembro", 12: "Dezembro"
}


def obter_mes_ano(cot, geracao):
    mes_boleto = int(cot)
    ano = geracao.year
    # Boleto sai no mês anterior ou no próprio mês da cota; cota menor que o mês é do ano seguinte.
    if mes_boleto < geracao.month:
        ano += 1
    return f"{MESES.get(mes_boleto, 'Mês Desconhecido')}/{ano}"
