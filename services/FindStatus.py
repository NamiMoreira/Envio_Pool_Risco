import pandas as pd

class FindStatus:
    def busca_status(self, grupos, conn, parametros,progress_window):

        cursor = conn.cursor()
        progresso = f"\n Buscando status dos registros encontrados..."
       
        progress_window.add_log(progresso)
        novos_grupos = []

        script_base = """
            SELECT 1
            FROM cst_carta_pool_risco p
            WHERE p.pr_propost = :proposta
              AND p.pr_contrat = :contrato
              AND p.dt_mes = :mes
              AND p.ano = :ano
        """

        for chave, row in grupos:

            item = row.iloc[0]

            proposta = int(item['PROPOST'])
            contrato = int(item['CONTRAT'])
            result = cursor.execute(script_base, {
                "proposta": proposta,
                "contrato": contrato,
                "mes": parametros['mes'],
                "ano": parametros['ano']
            })

            existe = result.fetchone()

            # 🔥 REGRA PRINCIPAL
            if not existe:
                novos_grupos.append((chave, row))
            # se existe → simplesmente ignora (remove)

        return novos_grupos