import tkinter as tk
from tkinter import messagebox, ttk
from typing import List, Dict, Optional

# --- CAMADA DE DOMÍNIO (Entidades) ---
class Produto:
    """Representa a entidade de negócio com validação básica."""
    def __init__(self, sku: str, nome: str, preco: str):
        self.sku = sku.strip()
        self.nome = nome.strip()
        self.preco = preco.strip()

    def esta_valido(self) -> bool:
        return all([self.sku, self.nome, self.preco])

# --- CAMADA DE SERVIÇO (Lógica e Padrões) ---
class InventarioService:
    """Gerencia o estado dos dados (Service Layer)."""
    def __init__(self):
        self._produtos: List[Produto] = []

    def adicionar(self, produto: Produto) -> bool:
        if produto.esta_valido():
            self._produtos.append(produto)
            return True
        return False

# --- CAMADA DE INTERFACE (UI - Clean Architecture) ---
class ERPApp:
    """
    Controlador da Interface. 
    Aplica o princípio da Responsabilidade Única (SRP).
    """
    def __init__(self, root: tk.Tk):
        self.root = root
        self.service = InventarioService()
        self.setup_main_window()
        self.show_login_screen()

    def setup_main_window(self):
        self.root.title("Nexus ERP Pro - Enterprise Edition")
        self.root.geometry("600x650")
        self.root.configure(bg="#f8f9fa")

    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    # --- NAVEGAÇÃO (State Pattern simplificado) ---
    def show_login_screen(self):
        self.clear_screen()
        frame = tk.Frame(self.root, bg="#f8f9fa")
        frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(frame, text="SISTEMA DE ACESSO", font=("Helvetica", 16, "bold"), bg="#f8f9fa").pack(pady=20)
        
        self.ent_user = self._create_input(frame, "Usuário (admin):")
        self.ent_pass = self._create_input(frame, "Senha (1234):", show="*")
        
        tk.Button(frame, text="AUTENTICAR", bg="#007bff", fg="white", 
                  font=("Helvetica", 10, "bold"), width=20, height=2,
                  command=self._handle_login).pack(pady=20)

    def show_menu_screen(self):
        self.clear_screen()
        tk.Label(self.root, text="MENU PRINCIPAL", font=("Helvetica", 18, "bold"), bg="#f8f9fa").pack(pady=40)
        
        # Botão Alvo da Navegação RPA
        self._create_menu_button("1. MÓDULO DE INVENTÁRIO", self.show_inventory_screen).pack(pady=10)
        self._create_menu_button("2. FATURAMENTO (OFFLINE)", None, state="disabled").pack(pady=10)
        self._create_menu_button("SAIR", self.show_login_screen).pack(pady=30)

    def show_inventory_screen(self):
        self.clear_screen()
        tk.Label(self.root, text="CADASTRO DE MATERIAIS", font=("Helvetica", 14, "bold"), bg="#f8f9fa").pack(pady=20)

        # Container de Inputs
        input_frame = tk.Frame(self.root, bg="#f8f9fa")
        input_frame.pack(pady=10)

        self.in_nome = self._create_input(input_frame, "Descrição do Produto:")
        self.in_sku = self._create_input(input_frame, "Código SKU:")
        self.in_preco = self._create_input(input_frame, "Preço:")

        tk.Button(self.root, text="CONFIRMAR CADASTRO", bg="#28a745", fg="white", 
                  font=("Helvetica", 10, "bold"), command=self._handle_save).pack(pady=20)

        # Tabela de Dados (Observer visual)
        self._setup_treeview()
        
        tk.Button(self.root, text="⬅ VOLTAR AO MENU", command=self.show_menu_screen).pack(pady=10)

    # --- HELPERS E HANDLERS (Refatoração de Código Repetido) ---
    def _create_input(self, master, label_text, **kwargs):
        tk.Label(master, text=label_text, bg="#f8f9fa", font=("Helvetica", 9)).pack(anchor="w")
        entry = tk.Entry(master, font=("Helvetica", 12), width=35, bd=2, relief="groove")
        entry.pack(pady=5)
        return entry

    def _create_menu_button(self, text, command, **kwargs):
        return tk.Button(self.root, text=text, command=command, width=30, height=2, 
                         font=("Helvetica", 10, "bold"), relief="flat", bd=1, **kwargs)

    def _setup_treeview(self):
        self.tree = ttk.Treeview(self.root, columns=("SKU", "NOME", "PRECO"), show="headings", height=8)
        for col in [("SKU", 80), ("NOME", 300), ("PRECO", 100)]:
            self.tree.heading(col[0], text=col[0])
            self.tree.column(col[0], width=col[1])
        self.tree.pack(padx=20, fill=tk.BOTH)

    def _handle_login(self):
        if self.ent_user.get() == "admin" and self.ent_pass.get() == "1234":
            self.show_menu_screen()
        else:
            messagebox.showerror("Acesso Negado", "Credenciais Inválidas!")

    def _handle_save(self):
        novo_p = Produto(self.in_sku.get(), self.in_nome.get(), self.in_preco.get())
        if self.service.adicionar(novo_p):
            self.tree.insert("", 0, values=(novo_p.sku, novo_p.nome, f"R$ {novo_p.preco}"))
            self._clear_inputs()
        else:
            messagebox.showwarning("Erro de Validação", "Preencha todos os campos!")

    def _clear_inputs(self):
        for entry in [self.in_nome, self.in_sku, self.in_preco]:
            entry.delete(0, tk.END)
        self.in_nome.focus_set()

if __name__ == "__main__":
    app_root = tk.Tk()
    erp = ERPApp(app_root)
    app_root.mainloop()