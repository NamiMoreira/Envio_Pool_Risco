import os
import sys
import pandas as pd
from datetime import datetime
from services.CreatePDF import CreatePDF
from services.EmailService import EmailService
from services.CreateReport import CreateReport

class ProcessSend:
    
    def get_resource_path(self, relative_path):
        """Obtém o caminho correto para o arquivo, seja em dev ou no executável"""
        if hasattr(sys, '_MEIPASS'):
            # Estamos rodando no .exe
            return os.path.join(sys._MEIPASS, relative_path)
        # Estamos rodando no ambiente de desenvolvimento
        return relative_path
    
    def processar_envios(self, conn, grupos, progress_window, parametros):
        familias_com_erro = []    
        pasta_cartas = 'cartas_pools_risco'
        os.makedirs(pasta_cartas, exist_ok=True)
        emailService = EmailService()
        create_report = CreateReport()
        
        for _, grupo in grupos:
            controle = True
            primeiro_registro = grupo.iloc[0]
            print(primeiro_registro)

            email_familia =  'cadastro@unimedpinda.com.br'#primeiro_registro['EMAIL']
            dscarta = primeiro_registro['DSCARTA']
            cd_usuario = primeiro_registro['CD_PROPOSTA']
            
            dados_familia = {
                'dscarta': dscarta,  
                'email': email_familia,
                'cd_usuario': cd_usuario
            }
            
            nome_arquivo = f"{pasta_cartas}/pool_risco_{cd_usuario}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            
            try:
                createPDF = CreatePDF()
                createPDF.gerar_pdf(dados_familia, nome_arquivo)
                progress_window.add_log(f"✔ PDF gerado para Contrato {cd_usuario}")
                
            except Exception as e:
                erro_msg = f"✖ Erro ao gerar PDF para Contrato {cd_usuario}: {str(e)}"
                print(e)
                progress_window.add_log(erro_msg)
                familias_com_erro.append({
                    'contratante': cd_usuario,
                    'motivo': f"Geração de PDF falhou: {str(e)}"
                })
                progress_window.update_progress(False)
                controle = False
                continue

            # Validação do e-mail
            destinatario = dados_familia['email']
            if not isinstance(destinatario, str) or '@' not in destinatario:
                erro_msg = f"✖ E-mail inválido para Contrato {cd_usuario}"
                progress_window.add_log(erro_msg)
                familias_com_erro.append({
                    'usuario': cd_usuario,
                    'motivo': 'E-mail inválido ou ausente'
                })
                progress_window.update_progress(False)
                controle = False
                continue
  
            caminho_log = create_report.gerar_relatorio_falhas(familias_com_erro)
            
            # Finalização
            if controle:
                print("Nenhum erro encontrado. Relatório não será enviado.")
                status = 'sucesso'
                
                # CORREÇÃO: Usar o caminho correto para o template
                template_path = self.get_resource_path("template/carta.html")
                
                try:
                    with open(template_path, "r", encoding="utf-8") as file:
                        html = file.read()
                    
                    sucesso = emailService.enviar_email(
                        destinatario=dados_familia['email'],
                        assunto=f"Informativo de Reajuste - Contrato {cd_usuario} - {datetime.now().strftime('%d/%m/%Y')}",
                        html=html,
                        anexo_path=nome_arquivo
                    )
                    
                    if sucesso:
                        progress_window.add_log(f"✔ E-mail enviado para {destinatario}")
                        envio_sucesso = True
                    else:
                        erro_msg = f"✖ Falha no envio para {destinatario}"
                        progress_window.add_log(erro_msg)
                        familias_com_erro.append({
                            'usuario': cd_usuario,
                            'motivo': 'Falha no envio do e-mail'
                        })
                        
                except Exception as e:
                    erro_msg = f"✖ Erro ao carregar template HTML: {str(e)}"
                    progress_window.add_log(erro_msg)
                    familias_com_erro.append({
                        'usuario': cd_usuario,
                        'motivo': f'Erro no template: {str(e)}'
                    })

        if familias_com_erro == []:
            return 'sucesso', caminho_log
        else:
            if len(familias_com_erro) < grupo['total']:
                return 'parcial', caminho_log
            else:
                return 'error', caminho_log