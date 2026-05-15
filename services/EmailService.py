from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email.mime.application import MIMEApplication
from email.utils import formatdate, formataddr
from email import encoders
import email.utils
import smtplib
import os
from cryptography.hazmat.primitives.serialization import pkcs7
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.backends import default_backend
from cryptography.x509 import load_pem_x509_certificate
import traceback
from dotenv import load_dotenv
import os

class EmailService:

    def enviar_email(self, destinatario, assunto, html, anexo_path):
        load_dotenv()
        EMAIL_CONFIG = {
            'email': os.getenv("EMAIL_USER"),
            'senha': os.getenv("EMAIL_PASSWORD"),
            'smtp_server': 'smtp.office365.com',
            'smtp_port': 587,
            'nome': 'Cadastro Unimed Pindamonhangaba'
        }

        if not isinstance(destinatario, str) or '@' not in destinatario:
            print(f"[ERRO] E-mail inválido: {destinatario}")
            return False

        try:
            # =========================
            # 1. ESTRUTURA BASE
            # =========================
            msg = MIMEMultipart('mixed')
            msg['From'] = EMAIL_CONFIG['email']
            msg['To'] = destinatario
            msg['Subject'] = assunto
            msg['Date'] = formatdate(localtime=True)
            msg['Message-ID'] = email.utils.make_msgid(domain='unimedpinda.com.br')
            msg['MIME-Version'] = '1.0'

            msg['Disposition-Notification-To'] = formataddr((EMAIL_CONFIG['nome'], EMAIL_CONFIG['email']))
            msg['Return-Receipt-To'] = f"<{EMAIL_CONFIG['email']}>"
            msg['X-Confirm-Reading-To'] = EMAIL_CONFIG['email']

            # =========================
            # 2. CORPO (CORREÇÃO AQUI)
            # =========================
            body = MIMEMultipart('alternative')

            part_text_plain = MIMEText("Seu cliente de e-mail não suporta HTML.", 'plain', 'utf-8')
            part_text_html = MIMEText(html, 'html', 'utf-8')

            body.attach(part_text_plain)
            body.attach(part_text_html)

            msg.attach(body)

            # =========================
            # 3. ANEXO (INALTERADO)
            # =========================
            if anexo_path and os.path.exists(anexo_path):
                with open(anexo_path, 'rb') as file:
                    part = MIMEApplication(file.read(), Name=os.path.basename(anexo_path))
                    part.add_header('Content-Disposition', 'attachment', filename=os.path.basename(anexo_path))
                    msg.attach(part)

            rcpt_options = [
                'NOTIFY=SUCCESS,FAILURE,DELAY',
                f'ORCPT=rfc822;{destinatario}'
            ]

            # =========================
            # 4. ASSINATURA DIGITAL (CORRIGIDA)
            # =========================
            cert_pem = "certificado.pem"
            key_pem = "chave.key"

            if os.path.exists(cert_pem) and os.path.exists(key_pem):
                print("Preparando assinatura digital...")
                try:
                    with open(cert_pem, 'rb') as cert_file:
                        cert = load_pem_x509_certificate(cert_file.read(), default_backend())

                    with open(key_pem, 'rb') as key_file:
                        private_key = serialization.load_pem_private_key(
                            key_file.read(),
                            password=None,
                            backend=default_backend()
                        )

                    # 🔥 ASSINAR A MENSAGEM COMPLETA EM BYTES
                    content_bytes = msg.as_bytes()

                    smime_msg = MIMEMultipart(
                        'signed',
                        protocol='application/pkcs7-signature',
                        micalg='sha-256'
                    )

                    # copiar headers
                    for header, value in msg.items():
                        smime_msg[header] = value

                    smime_msg['Disposition-Notification-To'] = formataddr((EMAIL_CONFIG['nome'], EMAIL_CONFIG['email']))
                    smime_msg['Return-Receipt-To'] = f"<{EMAIL_CONFIG['email']}>"
                    smime_msg['X-Confirm-Reading-To'] = EMAIL_CONFIG['email']

                    # corpo original
                    smime_msg.attach(msg)

                    # assinatura
                    signed_data = pkcs7.PKCS7SignatureBuilder().set_data(
                        content_bytes
                    ).add_signer(
                        cert, private_key, hashes.SHA256()
                    ).sign(
                        serialization.Encoding.DER,
                        [
                            pkcs7.PKCS7Options.DetachedSignature,
                            pkcs7.PKCS7Options.NoAttributes
                        ]
                    )

                    signature_part = MIMEBase('application', 'pkcs7-signature', name='smime.p7s')
                    signature_part.set_payload(signed_data)
                    encoders.encode_base64(signature_part)

                    signature_part.add_header('Content-Description', 'S/MIME Cryptographic Signature')
                    signature_part.add_header('Content-Disposition', 'attachment; filename="smime.p7s"')
                    signature_part.add_header('Content-Type', 'application/pkcs7-signature; name="smime.p7s"')

                    smime_msg.attach(signature_part)

                    with smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port'], timeout=60) as server:
                        server.starttls()
                        server.login(EMAIL_CONFIG['email'], EMAIL_CONFIG['senha'])
                        server.sendmail(
                            EMAIL_CONFIG['email'],
                            destinatario,
                            smime_msg.as_string(),
                            rcpt_options=rcpt_options
                        )

                    print(f"E-mail assinado enviado para {destinatario} (com confirmação de entrega)")
                    return True

                except Exception as e:
                    print(f"Erro na assinatura digital: {str(e)}")
                    

            # =========================
            # 5. FALLBACK SEM ASSINATURA
            # =========================
            with smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port']) as server:
                server.starttls()
                server.login(EMAIL_CONFIG['email'], EMAIL_CONFIG['senha'])
                server.sendmail(
                    EMAIL_CONFIG['email'],
                    destinatario,
                    msg.as_string(),
                    rcpt_options=rcpt_options
                )

            print(f"E-mail enviado sem assinatura para {destinatario} (com confirmação de entrega)")
            return True

        except Exception as e:
            print(f"Erro ao enviar e-mail: {str(e)}")
           
            return False