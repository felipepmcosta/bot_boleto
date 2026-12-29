UNIDADES = {
    "01": "Bento Ribeiro",
    "02": "Madureira",
    "03": "Santa Cruz",
    "04": "Cascadura",
    "05": "Taquara",
    "06": "Nilopolis",
    "07": "Nova Iguacu",
    "09": "Seropedica",
    "10": "Barra da Tijuca",
    "11": "Campo Grande",
    "13": "Mangueira",
    "14": "Marica",
    "15": "Ilha do Governador",
    "16": "Freguesia",
    "17": "Recreio dos Bandeirantes",
}


def pega_unidade(matricula):
    """Nome da unidade pelos 2 primeiros dígitos da matrícula; None se a unidade não está no mapa."""
    return UNIDADES.get(matricula[:2])
