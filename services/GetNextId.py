import traceback

class GetNextId:

    def obter_proximo_id_envio(self,conn,progress_window):
        try:
            cursor = conn.cursor()
            progress_window.add_log("Obtendo próximo ID de envio...")
            cursor.execute("SELECT NVL(MAX(id_envio), 1) FROM cst_carta_pool_risco")
            
            ultimo_id = cursor.fetchone()[0]
            return ultimo_id +1
        except Exception as e:
            print(f"Erro ao obter próximo ID de envio: {e}")
            progress_window.add_log(f"Erro ao obter próximo ID de envio...")
            return 1
