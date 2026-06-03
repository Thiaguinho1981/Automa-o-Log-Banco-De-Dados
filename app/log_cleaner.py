import logging
from datetime import datetime

from app.config import TARGET_SIZE_MB
from app.database import get_connection


def obter_logs_database(database: str):
    logging.info(f"{database} | Consultando arquivos de transaction log")

    sql = """
    SELECT
        name AS logical_name,
        size * 8.0 / 1024 AS total_mb,
        FILEPROPERTY(name, 'SpaceUsed') * 8.0 / 1024 AS used_mb
    FROM sys.database_files
    WHERE type_desc = 'LOG';
    """

    with get_connection(database) as conn:
        cursor = conn.cursor()
        cursor.execute(sql)

        return [
            {
                "logical_name": row.logical_name,
                "total_mb": float(row.total_mb),
                "used_mb": float(row.used_mb),
            }
            for row in cursor.fetchall()
        ]


def alterar_recovery(database: str, modo: str):
    logging.info(f"{database} | Alterando recovery model para {modo}")

    sql = f"ALTER DATABASE [{database}] SET RECOVERY {modo};"

    with get_connection("master") as conn:
        cursor = conn.cursor()
        cursor.execute(sql)


def shrink_log(database: str, log_name: str):
    logging.info(
        f"{database} | Executando DBCC SHRINKFILE no log {log_name} "
        f"para {TARGET_SIZE_MB} MB"
    )

    sql = f"DBCC SHRINKFILE ([{log_name}], {TARGET_SIZE_MB});"

    with get_connection(database) as conn:
        cursor = conn.cursor()
        cursor.execute(sql)


def processar_database(database: str):
    resultado = {
        "database": database,
        "status": "OK",
        "antes_mb": 0,
        "depois_mb": 0,
        "limpo_mb": 0,
        "erro": None,
    }

    try:
        logging.info(f"{database} | Iniciando processamento do banco")

        logs_antes = obter_logs_database(database)
        total_antes = sum(log["total_mb"] for log in logs_antes)
        resultado["antes_mb"] = total_antes

        logging.info(
            f"{database} | Tamanho antes: {total_antes:.2f} MB | "
            f"Arquivos de log encontrados: {len(logs_antes)}"
        )

        alterar_recovery(database, "SIMPLE")

        for log in logs_antes:
            shrink_log(database, log["logical_name"])

        alterar_recovery(database, "FULL")

        logs_depois = obter_logs_database(database)
        total_depois = sum(log["total_mb"] for log in logs_depois)

        resultado["depois_mb"] = total_depois
        resultado["limpo_mb"] = max(total_antes - total_depois, 0)

        logging.info(
            f"{database} | Tamanho depois: {total_depois:.2f} MB | "
            f"Limpo: {resultado['limpo_mb']:.2f} MB"
        )
        logging.info(
            f"{database} | Status: OK | Antes: {total_antes:.2f} MB | "
            f"Depois: {total_depois:.2f} MB | "
            f"Limpo: {resultado['limpo_mb']:.2f} MB"
        )

    except Exception as erro:
        resultado["status"] = "ERRO"
        resultado["erro"] = str(erro)

        logging.exception(f"{database} | Status: ERRO | {erro}")

        try:
            logging.info(f"{database} | Tentando voltar recovery model para FULL")
            alterar_recovery(database, "FULL")
        except Exception as erro_full:
            logging.exception(
                f"{database} | ERRO ao voltar recovery model para FULL: {erro_full}"
            )

    return resultado


def processar_databases(databases):
    resultados = []
    logging.info(f"Iniciando processamento de {len(databases)} banco(s)")

    for database in databases:
        resultado = processar_database(database)
        resultados.append(resultado)

    total_ok = sum(1 for resultado in resultados if resultado["status"] == "OK")
    total_erro = len(resultados) - total_ok
    logging.info(
        f"Processamento concluido | Sucesso: {total_ok} | Erro: {total_erro}"
    )

    return resultados


def montar_mensagem(resultados):
    data_execucao = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    total_limpo = sum(r["limpo_mb"] for r in resultados if r["status"] == "OK")

    mensagem = (
        "<b>Limpeza de logs SQL Server</b>\n\n"
        f"{data_execucao}\n"
        f"Total limpo: {total_limpo:.2f} MB\n\n"
    )

    for resultado in resultados:
        if resultado["status"] == "OK":
            mensagem += (
                f"<b>{resultado['database']}</b>\n"
                f"Antes: {resultado['antes_mb']:.2f} MB\n"
                f"Depois: {resultado['depois_mb']:.2f} MB\n"
                f"Limpo: {resultado['limpo_mb']:.2f} MB\n\n"
            )
        else:
            mensagem += (
                f"<b>{resultado['database']}</b>\n"
                f"Erro: {resultado['erro']}\n\n"
            )

    return mensagem
