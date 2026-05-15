import tkinter as tk
from tkinter import ttk, scrolledtext
from services.ProcessSend import ProcessSend
from controller.Process import Process
class ProgressWindow:
    def __init__(self, total):
        self.root = tk.Tk()
        self.root.title("Envio de Pool Risco - Unimed Pindamonhangaba")
        self.root.geometry("700x700")
        
        # Frame principal
        self.main_frame = ttk.Frame(self.root, padding="10")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Barra de progresso
        self.progress_label = ttk.Label(self.main_frame, text="Progresso de Envio:", font=('Arial', 10, 'bold'))
        self.progress_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.progress_bar = ttk.Progressbar(self.main_frame, orient="horizontal", 
                                          length=650, mode="determinate")
        self.progress_bar.pack(fill=tk.X, pady=(0, 10))
        self.progress_bar['maximum'] = total
        
        # Contadores
        self.counters_frame = ttk.Frame(self.main_frame)
        self.counters_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.total_label = ttk.Label(self.counters_frame, text=f"Total: {total}", font=('Arial', 9))
        self.total_label.pack(side=tk.LEFT, padx=10)
        
        self.sent_label = ttk.Label(self.counters_frame, text="Processados: 0", font=('Arial', 9))
        self.sent_label.pack(side=tk.LEFT, padx=10)
        
        self.success_label = ttk.Label(self.counters_frame, text="Sucessos: 0", font=('Arial', 9))
        self.success_label.pack(side=tk.LEFT, padx=10)
        
        self.errors_label = ttk.Label(self.counters_frame, text="Erros: 0", font=('Arial', 9))
        self.errors_label.pack(side=tk.LEFT, padx=10)
        
        # Área de log
        self.log_label = ttk.Label(self.main_frame, text="Detalhes da Execução:", font=('Arial', 10, 'bold'))
        self.log_label.pack(anchor=tk.W, pady=(5, 0))
        
        self.log_area = scrolledtext.ScrolledText(self.main_frame, 
                                                height=15,
                                                wrap=tk.WORD,
                                                font=('Consolas', 9))
        self.log_area.pack(fill=tk.BOTH, expand=True)
        self.log_area.config(state=tk.DISABLED)
        
        # Botão de cancelamento
        self.button_frame = ttk.Frame(self.main_frame)
        self.button_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.send_button = ttk.Button(self.button_frame, 
                                      text="Enviar",
                                      command=self.enviar)
        self.send_button.pack(side=tk.RIGHT)
        
        # Variáveis de controle
        self.total = total
        self.processados = 0
        self.success = 0
        self.errors = 0
        self.cancelled = False
        # 🔥 FRAME DE INPUTS
        self.input_frame = ttk.LabelFrame(self.main_frame, text="Parâmetros", padding=10)
        self.input_frame.pack(fill=tk.X, pady=(0, 10))

        # --- OFÍCIO ---
        ttk.Label(self.input_frame, text="Ofício:").grid(row=0, column=0, padx=5, pady=5, sticky="W")
        self.oficio_var = tk.StringVar()
        self.oficio_entry = ttk.Entry(self.input_frame, textvariable=self.oficio_var, width=15)
        self.oficio_entry.grid(row=0, column=1, padx=5, pady=5)

        # --- ANO ---
        ttk.Label(self.input_frame, text="Ano:").grid(row=0, column=2, padx=5, pady=5, sticky="W")
        self.ano_var = tk.StringVar()
        self.ano_entry = ttk.Entry(self.input_frame, textvariable=self.ano_var, width=10)
        self.ano_entry.grid(row=0, column=3, padx=5, pady=5)

        # --- MÊS (combobox com nome, mas valor numérico) ---
        ttk.Label(self.input_frame, text="Mês:").grid(row=1, column=0, padx=5, pady=5, sticky="W")

        self.meses = [
            ("Janeiro", 1), ("Fevereiro", 2), ("Março", 3), ("Abril", 4),
            ("Maio", 5), ("Junho", 6), ("Julho", 7), ("Agosto", 8),
            ("Setembro", 9), ("Outubro", 10), ("Novembro", 11), ("Dezembro", 12)
        ]

        self.mes_var = tk.StringVar()
        self.mes_combo = ttk.Combobox(
            self.input_frame,
            textvariable=self.mes_var,
            values=[m[0] for m in self.meses],
            state="readonly",
            width=15
        )
        self.mes_combo.grid(row=1, column=1, padx=5, pady=5)

        # --- RESPONSÁVEL (lista de nomes) ---
        ttk.Label(self.input_frame, text="Responsável:").grid(row=1, column=2, padx=5, pady=5, sticky="W")

        self.responsaveis = [
            "Luize Estela de Oliveira",
            "Juliana Godoy"
      
        ]

        self.responsavel_var = tk.StringVar()
        self.responsavel_combo = ttk.Combobox(
            self.input_frame,
            textvariable=self.responsavel_var,
            values=self.responsaveis,
            state="readonly",
            width=20
        )
        self.responsavel_combo.grid(row=1, column=3, padx=5, pady=5)
    
    def add_log(self, message):
        """Adiciona uma mensagem ao log"""
        self.log_area.config(state=tk.NORMAL)
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.config(state=tk.DISABLED)
        self.log_area.see(tk.END)
        self.root.update_idletasks()
    
    def update_progress(self, success):
        """Atualiza os contadores de progresso"""
        self.processados += 1
        if success:
            self.success += 1
        else:
            self.errors += 1
        
        # Atualiza os contadores
        self.sent_label.config(text=f"Processados: {self.processados}")
        self.success_label.config(text=f"Sucessos: {self.success}")
        self.errors_label.config(text=f"Erros: {self.errors}")
        
        # Atualiza a barra de progresso
        self.progress_bar['value'] = self.processados
        self.root.update_idletasks()
    
    def enviar(self):
        parametros = self.get_inputs()
        if any(v is None or (isinstance(v, str) and v.strip() == "") for v in parametros.values()):
            self.add_log("\n⚠️ Preencha todos os campos!")
            return
        self.add_log("\n⚠️ Processando... ")
        #self.send_button.config(state=tk.DISABLED)
        processamento = Process()
        processamento.processamento(self,parametros)
        
    
    def complete(self):
        """Finaliza o processamento"""
        self.add_log(f"\n✅ Processamento concluído! Total: {self.processados} | Sucessos: {self.success} | Erros: {self.errors}")
    
    def start(self):
        """Inicia a janela"""
        self.root.mainloop()
        
    def get_inputs(self):
        """Retorna os valores convertidos corretamente"""

        # Ofício e Ano como número
        oficio = int(self.oficio_var.get()) if self.oficio_var.get().isdigit() else None
        ano = int(self.ano_var.get()) if self.ano_var.get().isdigit() else None

        # Mês: converte nome → número
        mes_nome = self.mes_var.get()
        mes = next((num for nome, num in self.meses if nome == mes_nome), None)

        # Responsável
        responsavel = self.responsavel_var.get()
        return {
            "oficio": oficio,
            "ano": ano,
            "mes": mes,
            "responsavel": responsavel
        }    