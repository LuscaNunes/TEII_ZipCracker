# 🔐 ZIP Password Recovery Tool

Ferramenta gráfica para testar senhas de arquivos `.zip` protegidos, utilizando uma lista de senhas (wordlist `.txt`). Interface moderna e minimalista, inspirada no design da Apple, desenvolvida para rodar no **Kali Linux**.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Platform](https://img.shields.io/badge/platform-Linux-orange.svg)

---

## ✨ Funcionalidades

- 🖥️ Interface gráfica moderna, minimalista e escura
- 📦 Seleção do arquivo `.zip` com análise automática:
  - Tamanho do arquivo
  - Quantidade de arquivos internos
  - Tipos de arquivo contidos
  - Verificação se realmente está protegido por senha
- 📝 Seleção da wordlist `.txt` com análise automática:
  - Tamanho do arquivo
  - Total de senhas na lista
- ⏱️ Cronômetro em tempo real durante o teste
- 📊 Barra de progresso
- 🖳 "Terminal" embutido mostrando cada tentativa em tempo real
- ✅ Exibe a senha correta ao final (sucesso) ou mensagem de falha
- ⏹️ Botão para interromper o processo a qualquer momento

---

## 📸 Preview

```
┌─────────────────────────────────────────────┐
│  ZIP Password Recovery                       │
│                                               │
│  📦 Arquivo ZIP        📝 Lista de Senhas    │
│  [Escolher .zip]       [Escolher .txt]       │
│  Tamanho: 2.4 MB       Tamanho: 890 KB       │
│  Arquivos: 12          Total: 14.344 senhas  │
│                                               │
│  [▶ Iniciar teste de senhas]   [■ Parar]     │
│  ████████████░░░░░░░░  00:01:24              │
│                                               │
│  ┌─ terminal ─────────────────────────────┐  │
│  │ [TESTANDO] (1250/14344) 123456          │  │
│  │ [✔ SUCESSO] Senha encontrada: "abc123"  │  │
│  └──────────────────────────────────────────┘│
└─────────────────────────────────────────────┘
```

---

## 🔧 Requisitos

- Kali Linux (ou qualquer distro Linux com ambiente gráfico X11/Wayland)
- Python 3.8 ou superior
- Bibliotecas: `customtkinter`, `tkinter`

---

## 📥 Instalação

```bash
# Clone o repositório
git clone https://github.com/SEU_USUARIO/zip-password-recovery.git
cd zip-password-recovery

# Instale as dependências do sistema
sudo apt update
sudo apt install python3 python3-pip python3-tk -y

# Instale a dependência Python
pip install customtkinter --break-system-packages
```

### Alternativa com ambiente virtual (recomendado)

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

## ▶️ Como usar

```bash
python3 zip_cracker.py
```

1. Clique em **"Escolher arquivo .zip"** e selecione o arquivo protegido.
2. Clique em **"Escolher arquivo .txt"** e selecione sua wordlist (uma senha por linha).
3. Clique em **"▶ Iniciar teste de senhas"**.
4. Acompanhe o progresso, o cronômetro e o log em tempo real no terminal embutido.
5. Ao final, o app mostra a senha encontrada (verde) ou uma mensagem de falha (vermelho).
6. Use **"■ Parar"** para interromper o processo a qualquer momento.

---

## ⚠️ Observações técnicas

- O módulo `zipfile` do Python não oferece um método de "somente verificar senha" — por isso o app extrai temporariamente o conteúdo em `/tmp/zip_test_extract` a cada tentativa válida.
- Para wordlists muito grandes (milhões de linhas) ou arquivos ZIP com criptografia AES forte, o processo pode ser mais lento, já que o `zipfile` padrão não é otimizado para força bruta massiva. Para esses casos, ferramentas nativas do Kali como `fcrackzip` ou `John the Ripper` (com `zip2john`) são mais rápidas por serem escritas em C.
- Este projeto tem fins educacionais e de recuperação de senhas de arquivos próprios.

---

## 📜 Uso ético

Esta ferramenta deve ser usada **apenas** em arquivos que você possui ou tem autorização explícita para testar (recuperação de senha própria, pentest autorizado, CTFs, etc.). O uso não autorizado para acessar arquivos de terceiros pode configurar crime, dependendo da legislação local.

---

## 🛠️ Estrutura do projeto

```
zip-password-recovery/
├── zip_cracker.py       # Aplicação principal
├── requirements.txt     # Dependências Python
├── README.md            # Este arquivo
└── LICENSE              # Licença do projeto
```

---

## 📄 Licença

Este projeto está sob a licença MIT. Sinta-se livre para usar, modificar e distribuir.

---

## 🤝 Contribuições

Pull requests são bem-vindos! Para mudanças maiores, abra uma *issue* primeiro para discutirmos o que você gostaria de alterar.
