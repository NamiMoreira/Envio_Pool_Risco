from datetime import datetime
import pandas as pd
class SaveData:
    def salvar_enviados(self,conn,id,parametros,status,grupos):
       try:
        for chave,row in grupos: 
            id += 1 
            if grupos == []:
                exit
            item = row.iloc[0]
            cursor = conn.cursor()
            data_envio = datetime.now().strftime('%d/%m/%Y')
            hora_envio = datetime.now().strftime('%H:%M:%S')
            
            # Converter CD_PROPOSTAs para string se for lista
            if isinstance(item['CD_PROPOSTA'], list):
                cd_contrat_str = ", ".join([str(u) for u in item['CD_PROPOSTA'] if pd.notna(u)])
            else:
                cd_contrat_str = str(item['CD_PROPOSTA']) if pd.notna(item['CD_PROPOSTA']) else ""
            
            sql = """
            INSERT INTO cst_carta_pool_risco
            (id_envio, cd_usuario, data_envio, hora_envio, status_envio, ds_email,pr_propost,pr_contrat,dt_mes,ano)
            VALUES 
            (:id_envio,:cd_usuario, TO_DATE(:data_envio, 'DD/MM/YYYY'), 
            :hora_envio, :status_envio, :ds_email,:pr_propost,:pr_contrat,:dt_mes,:ano)
            """
            
            cursor.execute(sql, {
                'id_envio': int(id),
                'cd_usuario': str(cd_contrat_str),
                'data_envio': data_envio,
                'hora_envio': str(hora_envio),
                'status_envio': str(status),
                'ds_email': str(item['EMAIL']),
                'pr_propost' : int(item['PROPOST']),
                'pr_contrat': int(item['CONTRAT']),
                'dt_mes' : int(parametros['mes']),
                'ano' : int(parametros['ano'])
                
            })
            conn.commit()
            print(f"Registro inserido para família {item['CD_PROPOSTA']} - status: {status} - ID Envio: {id}")
       except Exception as e:
            print(f"Erro ao inserir registro . {e}")
            conn.rollback()