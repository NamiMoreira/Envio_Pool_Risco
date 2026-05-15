from database.ConnDatabase import ConnDatabase
from services.ProcessSend import ProcessSend
from services.GetNextId import GetNextId
from services.FindStatus import FindStatus
from services.SaveData import SaveData
from services.EmailService import EmailService
class Process:

    def processamento(self,progress_window,parametros):
        processarEnvios = ProcessSend()
        save_data = SaveData()
        find_status = FindStatus()
        next_id = GetNextId()
        db = ConnDatabase()
        emailService = EmailService()                 


        conn =  db.conectar()
        
        id = next_id.obter_proximo_id_envio(conn,progress_window)
        
        grupos = db.busca_grupos(conn,progress_window,parametros)
        
        if grupos == []:
            linhas = "\n".join(f"{chave}: {valor}" for chave, valor in parametros.items())
            erro_msg = f"\n✖ Nenhum registro encontrado com os parametros:\n{linhas}"
            progress_window.add_log(erro_msg)  
            conn.close()  
        else:  

            grupos = find_status.busca_status(grupos,conn,parametros,progress_window)
            
            if grupos == []:
                erro_msg = f"\n✖ Todos os registro desse parâmetro ja foram enviados. \n"
                progress_window.add_log(erro_msg)
                conn.close()
            else:
                status,caminho_log = processarEnvios.processar_envios(conn, grupos, progress_window,parametros)
                if status == 'sucesso':
                    status = save_data.salvar_enviados(conn,id,parametros,status,grupos)
                     
                        
                else:
                    if status == 'error':
                        with open("template/report.html", "r", encoding="utf-8") as file:
                            html1 = file.read()  
                            emailService = EmailService()  
                            statusError = emailService.enviar_email(
                            "cadastro@unimedpinda.com.br",
                            "[Relatório de Erros] Cartas de Pool Risco",
                            html1,
                            caminho_log
                            )  
                    if status == 'parcial':
                        progress_window.add_log(f"\n✖ Houve um envio parcial dos contratos. \n")
                        with open("template/report.html", "r", encoding="utf-8") as file:
                            html1 = file.read()  
                            emailService = EmailService()  
                            statusError = emailService.enviar_email(
                            "cadastro@unimedpinda.com.br",
                            "[Relatório de Erros] Cartas de Pool Risco",
                            html1,
                            caminho_log
                            )  
        progress_window.complete()
