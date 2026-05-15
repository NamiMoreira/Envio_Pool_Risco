from services.GetNextId import GetNextId
import pandas as pd
import oracledb
import sys
from dotenv import load_dotenv
import os

class ConnDatabase:

    def get_resource_path(self, relative_path):
        if hasattr(sys, '_MEIPASS'):
            return os.path.join(sys._MEIPASS, relative_path)
        return os.path.abspath(relative_path)

    def conectar(self):

        dotenv_path = self.get_resource_path(".env")
        load_dotenv(dotenv_path)

        instantclient_path = self.get_resource_path("instantclient_19_26")

        oracledb.init_oracle_client(
            lib_dir=instantclient_path
        )

        conn = oracledb.connect(
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            dsn=os.getenv("DB_HOST")
        )

        print("Conectado ao Oracle com sucesso!")
        return conn

    def busca_grupos(self,conn,progress_window,parametros): 
        try:             
            
            cursor = conn.cursor()
            progress_window.add_log( f"\n Buscando registros no banco de dados ... ")
                                     
            result = cursor.callfunc("cst_cart_pool_risco",oracledb.CURSOR,[parametros['oficio'],parametros['responsavel'],parametros['ano'],parametros['mes']])

            if result is None:
                grupos = []
                return grupos 
            else:  
                df = pd.DataFrame(result.fetchall(), columns=[desc[0] for desc in result.description])
                grupos = list(df.groupby(['DSCARTA','EMAIL','CONTRAT','PROPOST','CONTRAT','CD_PROPOSTA']))
                total_grupos = len(grupos)
                progress_window.progress_bar['maximum'] = total_grupos
                progress_window.total_label.config(text=f"Total: {total_grupos}")
                return grupos     
            
        except Exception as e:
            progress_window.add_log(f"Erro ao carregar dados do Oracle: {e}")
            if 'conn' in locals():
                conn.close()
            progress_window.complete()
            print(e)



