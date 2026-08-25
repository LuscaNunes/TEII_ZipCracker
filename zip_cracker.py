#!/usr/bin/env python3
"""
ZIP Password Recovery Tool
Ferramenta para testar senhas de arquivos .zip usando uma wordlist (.txt)
Interface moderna estilo minimalista.

Uso legítimo: recuperação de senhas de arquivos próprios / testes de segurança autorizados.
"""

import customtkinter as ctk
import zipfile
import threading
import time
import os
from tkinter import filedialog
from collections import Counter

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

FONT_MAIN = ("SF Pro Display", 14)
FONT_TITLE = ("SF Pro Display", 22, "bold")
FONT_MONO = ("SF Mono", 12)

BG_COLOR = "#1c1c1e"
CARD_COLOR = "#2c2c2e"
ACCENT = "#0a84ff"
SUCCESS = "#30d158"
DANGER = "#ff453a"
TEXT_MUTED = "#8e8e93"


class ZipCrackerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("ZIP Password Recovery")
        self.geometry("820x680")
        self.minsize(760, 620)
        self.configure(fg_color=BG_COLOR)

        # Estado
        self.zip_path = None
        self.txt_path = None
        self.running = False
        self.stop_flag = False
        self.start_time = None
        self.timer_job = None
        self.total_passwords = 0

        self._build_ui()

    # ---------------------------------------------------------------- UI ----
    def _build_ui(self):
        # Cabeçalho
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 10))

        ctk.CTkLabel(header, text="ZIP Password Recovery",
                     font=FONT_TITLE, text_color="white").pack(anchor="w")
        ctk.CTkLabel(header, text="Selecione o arquivo .zip e a lista de senhas para iniciar",
                     font=FONT_MAIN, text_color=TEXT_MUTED).pack(anchor="w", pady=(2, 0))

        # Cards de seleção de arquivo (lado a lado)
        selection_frame = ctk.CTkFrame(self, fg_color="transparent")
        selection_frame.pack(fill="x", padx=30, pady=10)
        selection_frame.columnconfigure(0, weight=1)
        selection_frame.columnconfigure(1, weight=1)

        # --- Card ZIP ---
        self.zip_card = ctk.CTkFrame(selection_frame, fg_color=CARD_COLOR, corner_radius=16)
        self.zip_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        ctk.CTkLabel(self.zip_card, text="📦  Arquivo ZIP", font=("SF Pro Display", 15, "bold"),
                     text_color="white").pack(anchor="w", padx=18, pady=(16, 4))

        self.zip_btn = ctk.CTkButton(self.zip_card, text="Escolher arquivo .zip",
                                      command=self.select_zip, fg_color=ACCENT,
                                      hover_color="#0060c4", corner_radius=10, height=36)
        self.zip_btn.pack(fill="x", padx=18, pady=(0, 10))

        self.zip_info = ctk.CTkLabel(self.zip_card, text="Nenhum arquivo selecionado",
                                      font=("SF Mono", 11), text_color=TEXT_MUTED,
                                      justify="left", anchor="w")
        self.zip_info.pack(fill="x", padx=18, pady=(0, 16))

        # --- Card TXT ---
        self.txt_card = ctk.CTkFrame(selection_frame, fg_color=CARD_COLOR, corner_radius=16)
        self.txt_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        ctk.CTkLabel(self.txt_card, text="📝  Lista de Senhas", font=("SF Pro Display", 15, "bold"),
                     text_color="white").pack(anchor="w", padx=18, pady=(16, 4))

        self.txt_btn = ctk.CTkButton(self.txt_card, text="Escolher arquivo .txt",
                                      command=self.select_txt, fg_color=ACCENT,
                                      hover_color="#0060c4", corner_radius=10, height=36)
        self.txt_btn.pack(fill="x", padx=18, pady=(0, 10))

        self.txt_info = ctk.CTkLabel(self.txt_card, text="Nenhum arquivo selecionado",
                                      font=("SF Mono", 11), text_color=TEXT_MUTED,
                                      justify="left", anchor="w")
        self.txt_info.pack(fill="x", padx=18, pady=(0, 16))

        # Barra de status / controles
        control_frame = ctk.CTkFrame(self, fg_color="transparent")
        control_frame.pack(fill="x", padx=30, pady=(10, 5))

        self.start_btn = ctk.CTkButton(control_frame, text="▶  Iniciar teste de senhas",
                                        command=self.start_cracking, fg_color=SUCCESS,
                                        hover_color="#279e46", corner_radius=10, height=42,
                                        font=("SF Pro Display", 14, "bold"), state="disabled")
        self.start_btn.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.stop_btn = ctk.CTkButton(control_frame, text="■  Parar",
                                       command=self.stop_cracking, fg_color=DANGER,
                                       hover_color="#c73128", corner_radius=10, height=42,
                                       width=110, state="disabled")
        self.stop_btn.pack(side="left")

        # Progresso e timer
        progress_frame = ctk.CTkFrame(self, fg_color="transparent")
        progress_frame.pack(fill="x", padx=30, pady=(10, 5))

        self.progress_bar = ctk.CTkProgressBar(progress_frame, height=8, corner_radius=4,
                                                progress_color=ACCENT)
        self.progress_bar.set(0)
        self.progress_bar.pack(fill="x", side="left", expand=True, padx=(0, 15))

        self.timer_label = ctk.CTkLabel(progress_frame, text="00:00:00",
                                         font=("SF Mono", 16, "bold"), text_color="white", width=90)
        self.timer_label.pack(side="left")

        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.pack(fill="x", padx=30, pady=(0, 10))

        self.stats_label = ctk.CTkLabel(stats_frame, text="Pronto para iniciar",
                                         font=FONT_MAIN, text_color=TEXT_MUTED)
        self.stats_label.pack(anchor="w")

        # "Terminal" de log
        terminal_wrap = ctk.CTkFrame(self, fg_color=CARD_COLOR, corner_radius=16)
        terminal_wrap.pack(fill="both", expand=True, padx=30, pady=(5, 25))

        term_header = ctk.CTkFrame(terminal_wrap, fg_color="transparent")
        term_header.pack(fill="x", padx=15, pady=(12, 0))
        ctk.CTkLabel(term_header, text="●  ●  ●", font=("Arial", 12),
                     text_color="#5a5a5c").pack(side="left")
        ctk.CTkLabel(term_header, text="terminal", font=("SF Mono", 11),
                     text_color=TEXT_MUTED).pack(side="left", padx=10)

        self.terminal = ctk.CTkTextbox(terminal_wrap, fg_color="#111112", text_color="#30d158",
                                        font=FONT_MONO, corner_radius=10, wrap="word")
        self.terminal.pack(fill="both", expand=True, padx=15, pady=15)
        self.terminal.configure(state="disabled")

        self.log("Aguardando seleção de arquivos...")

    # ---------------------------------------------------------- Utilities ----
    def log(self, text, color=None):
        self.terminal.configure(state="normal")
        self.terminal.insert("end", f"{text}\n")
        if color:
            # aplica cor à última linha
            last_line_start = self.terminal.index("end-2l linestart")
            last_line_end = self.terminal.index("end-1l")
            tag = f"tag_{time.time()}"
            self.terminal.tag_add(tag, last_line_start, last_line_end)
            self.terminal.tag_config(tag, foreground=color)
        self.terminal.configure(state="disabled")
        self.terminal.see("end")

    def human_size(self, num_bytes):
        for unit in ["B", "KB", "MB", "GB"]:
            if num_bytes < 1024:
                return f"{num_bytes:.1f} {unit}"
            num_bytes /= 1024
        return f"{num_bytes:.1f} TB"

    # -------------------------------------------------------- File pickers ----
    def select_zip(self):
        path = filedialog.askopenfilename(title="Selecione o arquivo ZIP",
                                           filetypes=[("Arquivos ZIP", "*.zip")])
        if not path:
            return
        self.zip_path = path
        self.log(f"[ZIP] Arquivo selecionado: {os.path.basename(path)}")
        self.analyze_zip(path)
        self.check_ready()

    def select_txt(self):
        path = filedialog.askopenfilename(title="Selecione a lista de senhas",
                                           filetypes=[("Arquivos de texto", "*.txt")])
        if not path:
            return
        self.txt_path = path
        self.log(f"[WORDLIST] Arquivo selecionado: {os.path.basename(path)}")
        self.analyze_txt(path)
        self.check_ready()

    def check_ready(self):
        if self.zip_path and self.txt_path:
            self.start_btn.configure(state="normal")

    # -------------------------------------------------------- Analysis ----
    def analyze_zip(self, path):
        try:
            size = os.path.getsize(path)
            with zipfile.ZipFile(path) as zf:
                infos = zf.infolist()
                n_files = len(infos)
                exts = Counter(os.path.splitext(i.filename)[1].lower() or "(sem ext.)" for i in infos)
                encrypted = any(i.flag_bits & 0x1 for i in infos)

            top_exts = ", ".join(f"{ext}({count})" for ext, count in exts.most_common(4))
            status = "🔒 Protegido por senha" if encrypted else "⚠️ Não criptografado"

            info_text = (f"Tamanho: {self.human_size(size)}\n"
                         f"Arquivos: {n_files}\n"
                         f"Tipos: {top_exts}\n"
                         f"{status}")
            self.zip_info.configure(text=info_text, text_color="white")

            self.log(f"[ZIP] Tamanho: {self.human_size(size)} | Arquivos internos: {n_files}")
            self.log(f"[ZIP] Tipos de arquivo: {top_exts}")
            self.log(f"[ZIP] Status: {status}", color=SUCCESS if encrypted else "#ff9f0a")

            if not encrypted:
                self.log("[AVISO] Este ZIP não parece estar protegido por senha.", color="#ff9f0a")

        except zipfile.BadZipFile:
            self.zip_info.configure(text="Erro: arquivo ZIP inválido ou corrompido", text_color=DANGER)
            self.log("[ERRO] Arquivo ZIP inválido ou corrompido.", color=DANGER)
            self.zip_path = None
        except Exception as e:
            self.zip_info.configure(text=f"Erro ao ler ZIP: {e}", text_color=DANGER)
            self.log(f"[ERRO] {e}", color=DANGER)
            self.zip_path = None

    def analyze_txt(self, path):
        try:
            size = os.path.getsize(path)
            count = 0
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    if line.strip():
                        count += 1
            self.total_passwords = count

            info_text = (f"Tamanho: {self.human_size(size)}\n"
                         f"Total de senhas: {count:,}".replace(",", "."))
            self.txt_info.configure(text=info_text, text_color="white")

            self.log(f"[WORDLIST] Tamanho: {self.human_size(size)} | Total de senhas: {count:,}".replace(",", "."))

        except Exception as e:
            self.txt_info.configure(text=f"Erro ao ler arquivo: {e}", text_color=DANGER)
            self.log(f"[ERRO] {e}", color=DANGER)
            self.txt_path = None

    # -------------------------------------------------------- Timer ----
    def update_timer(self):
        if self.running and self.start_time:
            elapsed = time.time() - self.start_time
            h = int(elapsed // 3600)
            m = int((elapsed % 3600) // 60)
            s = int(elapsed % 60)
            self.timer_label.configure(text=f"{h:02d}:{m:02d}:{s:02d}")
            self.timer_job = self.after(1000, self.update_timer)

    # -------------------------------------------------------- Cracking ----
    def start_cracking(self):
        if self.running:
            return
        self.running = True
        self.stop_flag = False
        self.start_time = time.time()
        self.progress_bar.set(0)

        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.zip_btn.configure(state="disabled")
        self.txt_btn.configure(state="disabled")

        self.log("─" * 50)
        self.log("[INÍCIO] Iniciando teste de senhas...", color=ACCENT)

        self.update_timer()

        thread = threading.Thread(target=self.crack_worker, daemon=True)
        thread.start()

    def stop_cracking(self):
        self.stop_flag = True
        self.log("[STOP] Interrompendo processo...", color="#ff9f0a")

    def crack_worker(self):
        try:
            with zipfile.ZipFile(self.zip_path) as zf:
                tested = 0
                found_password = None

                with open(self.txt_path, "r", encoding="utf-8", errors="ignore") as f:
                    passwords = [line.strip() for line in f if line.strip()]

                total = len(passwords)

                for pwd in passwords:
                    if self.stop_flag:
                        self.after(0, lambda: self.log("[PARADO] Processo interrompido pelo usuário.", color="#ff9f0a"))
                        break

                    tested += 1

                    try:
                        zf.extractall(path="/tmp/zip_test_extract", pwd=pwd.encode("utf-8", errors="ignore"))
                        found_password = pwd
                        break
                    except (RuntimeError, zipfile.BadZipFile):
                        pass
                    except Exception:
                        pass

                    if tested % 25 == 0 or tested == total:
                        progress = tested / total if total else 0
                        self.after(0, self._update_progress, tested, total, pwd, progress)

                self.after(0, self._finish_cracking, found_password, tested, total)

        except Exception as e:
            self.after(0, lambda: self.log(f"[ERRO FATAL] {e}", color=DANGER))
            self.after(0, self._reset_controls)

    def _update_progress(self, tested, total, current_pwd, progress):
        self.progress_bar.set(progress)
        self.stats_label.configure(
            text=f"Testando: {tested:,}/{total:,} senhas  •  Atual: \"{current_pwd}\"".replace(",", "."))
        self.log(f"[TESTANDO] ({tested}/{total}) tentativa: {current_pwd}")

    def _finish_cracking(self, found_password, tested, total):
        self.running = False
        if self.timer_job:
            self.after_cancel(self.timer_job)

        elapsed = time.time() - self.start_time
        h, rem = divmod(int(elapsed), 3600)
        m, s = divmod(rem, 60)
        elapsed_str = f"{h:02d}:{m:02d}:{s:02d}"

        self.progress_bar.set(1.0 if total else 0)

        if found_password:
            self.log("─" * 50)
            self.log(f"[✔ SUCESSO] Senha encontrada: \"{found_password}\"", color=SUCCESS)
            self.log(f"[✔ SUCESSO] Testadas {tested} de {total} senhas em {elapsed_str}", color=SUCCESS)
            self.stats_label.configure(
                text=f"✔ Senha encontrada: \"{found_password}\"  •  Tempo: {elapsed_str}",
                text_color=SUCCESS)
        else:
            self.log("─" * 50)
            self.log(f"[✘ FALHA] Nenhuma senha da lista funcionou. Testadas: {tested}/{total}", color=DANGER)
            self.log(f"[✘ FALHA] Tempo total: {elapsed_str}", color=DANGER)
            self.stats_label.configure(
                text=f"✘ Senha não encontrada  •  Testadas {tested}/{total}  •  Tempo: {elapsed_str}",
                text_color=DANGER)

        self._reset_controls()

    def _reset_controls(self):
        self.running = False
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.zip_btn.configure(state="normal")
        self.txt_btn.configure(state="normal")


if __name__ == "__main__":
    app = ZipCrackerApp()
    app.mainloop()
