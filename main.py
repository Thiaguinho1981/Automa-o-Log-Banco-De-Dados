from app.config import DATABASES
from app.log_cleaner import montar_mensagem, processar_databases
from app.logger import setup_logger
from app.teams_notifier import enviar_teams
from app.monitoramento_disco import deve_executar_limpeza


def main():
    logger = setup_logger()
    logger.info("Iniciando execucao")

    try:
        executar, disco = deve_executar_limpeza()

        if not executar:
            logger.info(
                f"Nenhuma limpeza executada | "
                f"Disco livre: {disco['percentual_livre']}% | "
                f"Livre: {disco['livre_gb']} GB"
            )
            return

        logger.warning(
            f"Limite atingido | "
            f"Disco livre: {disco['percentual_livre']}% | "
            f"Livre: {disco['livre_gb']} GB"
        )

        resultados = processar_databases(DATABASES)
        mensagem = montar_mensagem(resultados)
        enviar_teams(mensagem)

        total_ok = sum(1 for resultado in resultados if resultado["status"] == "OK")
        total_erro = len(resultados) - total_ok

        logger.info(
            f"Status final: execucao concluida | Sucesso: {total_ok} | Erro: {total_erro}"
        )

    except Exception as erro:
        logger.exception(f"Status final: erro inesperado na execucao | {erro}")
        raise


if __name__ == "__main__":
    main()
