import logging
from datetime import datetime

from app.config import LOG_DIR


def setup_logger():
    # A pasta logs/ guarda o historico de auditoria.
    # Para localizar execucoes antigas, basta ordenar os arquivos pelo nome,
    # pois o timestamp no formato ano-mes-dia_hora-minuto-segundo e cronologico.
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    # O timestamp registra o momento exato em que a execucao iniciou.
    # Formato usado: 2026-05-06_10-35-20.
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    # Cada execucao recebe um arquivo proprio, evitando mistura de historicos.
    # Exemplo gerado: logs/log_2026-05-06_10-35-20.log.
    log_file = LOG_DIR / f"log_{timestamp}.log"

    # A auditoria funciona registrando os principais passos operacionais:
    # inicio, bancos processados, tamanhos antes/depois, shrink, Telegram,
    # erros e status final. Isso facilita troubleshooting por execucao.
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        encoding="utf-8",
        force=True,
    )

    logger = logging.getLogger(__name__)
    logger.info(f"Arquivo de auditoria criado: {log_file}")

    return logger
