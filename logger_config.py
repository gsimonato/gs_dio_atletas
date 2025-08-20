import logging
import sys

def setup_logger():
    # Configurar o logger
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),  # Força output no stdout
            logging.FileHandler('debug.log')    # Também salva em arquivo
        ]
    )
    return logging.getLogger(__name__)

logger = setup_logger()

#           Configure o logger
# logging.basicConfig(level=logging.DEBUG)
# logger = logging.getLogger(__name__)
#           Log para arquivo e console
# logger.info(f"=== DEBUG TEST ===")
# logger.info(f"Nome recebido: {nome}")
# logger.info(f"CPF recebido: {cpf}")
    


def plt(msg: str) -> None:
    print(f"\n\t\t\t\t\t***********************************", flush=True)
    print(f"\n\t\t\t\t\t{msg}/n", flush=True)
    print(f"\n\t\t\t\t\t***********************************\n", flush=True)