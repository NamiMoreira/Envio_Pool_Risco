from services.ProgressWindow  import ProgressWindow
from database.ConnDatabase import ConnDatabase
from services.ProcessSend import ProcessSend
from services.GetNextId import GetNextId
import threading


def main():
    """Função principal"""
    progress_window = ProgressWindow(0)


    # Inicia a thread de carregamento de dados
    # loadData = LoadData()
    # threading.Thread(target=loadData.thread_carregar_dados, daemon=True).start()
    
    # Inicia a interface gráfica
    progress_window.start()


if __name__ == "__main__":
    main()
    