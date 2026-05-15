import pandas as pd

class CreateReport:
    def gerar_relatorio_falhas(self,familias_com_erro):
        """Gera um arquivo CSV com as famílias que falharam"""
        if not familias_com_erro:
            return None

        df_erro = pd.DataFrame(familias_com_erro)
        caminho_log = "contratos_erro.csv"
        df_erro.to_csv(caminho_log, index=False)
        return caminho_log
