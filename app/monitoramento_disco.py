import psutil


DISCO_MONITORADO = "C:\\"
LIMITE_LIVRE_PERCENTUAL = 15


def obter_info_disco(disco=DISCO_MONITORADO):
    uso = psutil.disk_usage(disco)

    total_gb = round(uso.total / (1024 ** 3), 2)
    usado_gb = round(uso.used / (1024 ** 3), 2)
    livre_gb = round(uso.free / (1024 ** 3), 2)

    percentual_usado = uso.percent
    percentual_livre = round(100 - percentual_usado, 2)

    return {
        "total_gb": total_gb,
        "usado_gb": usado_gb,
        "livre_gb": livre_gb,
        "percentual_usado": percentual_usado,
        "percentual_livre": percentual_livre,
    }


def deve_executar_limpeza():
    disco = obter_info_disco()

    if disco["percentual_livre"] < LIMITE_LIVRE_PERCENTUAL:
        return True, disco

    return False, disco