import os

# Os testes usam SQLite em memória: não precisam do Postgres nem do Docker.
os.environ["DATABASE_URL"] = "sqlite+pysqlite:///:memory:"
# O .env de quem desenvolve não pode mudar o resultado dos testes: a variável vazia vence o .env,
# porque o dotenv não sobrescreve variável já declarada. Cada teste que precisa dela a define.
os.environ["MOCK_DATABASE_URL"] = ""
# A API sobe com o modelo em modo mock: nenhum teste chama o servidor do professor.
os.environ["LLM_MODO"] = "mock"
# O agendador de automações não liga sozinho nos testes: cada teste chama `rodar_uma_vez` com o relógio que quer.
os.environ["AUTOMACOES_LIGADAS"] = "false"
os.environ["AUTOMACOES_INTERVALO_SEGUNDOS"] = ""
# Segredo do token só para os testes (o da máquina de quem desenvolve fica no .env).
os.environ["JWT_SEGREDO"] = "segredo-dos-testes-nao-usar-fora-daqui"

import ipaddress
import socket

import pytest

# Proxy do sistema fica de fora: com HTTPS_PROXY no loopback, um pedido para fora passaria pela trava abaixo.
for _variavel in [v for v in os.environ if v.lower() in ("http_proxy", "https_proxy", "all_proxy")]:
    del os.environ[_variavel]

from . import apoio_smtp

# O envio de e-mail vai para um servidor SMTP de teste local, nunca para fora (e o .env não muda isso).
os.environ.update(apoio_smtp.ambiente_da_suite())
# As integrações externas (Jira, Slack, Telegram, Google, Microsoft, leitura de e-mail) ficam desligadas: a variável
# vazia vence o .env de quem roda, e nenhum teste daqui chama um serviço de fora.
os.environ.update(
    dict.fromkeys(
        (
            "JIRA_MODO", "JIRA_URL", "JIRA_PROJETOS", "JIRA_TIPOS",
            "ATLASSIAN_CLIENT_ID", "ATLASSIAN_CLIENT_SECRET", "ATLASSIAN_REDIRECT_URI", "ATLASSIAN_URL",
            "SLACK_MODO", "SLACK_CLIENT_ID", "SLACK_CLIENT_SECRET", "SLACK_REDIRECT_URI", "SLACK_CANAIS", "SLACK_URL",
            "TELEGRAM_MODO", "TELEGRAM_TOKEN", "TELEGRAM_BOT_USUARIO", "TELEGRAM_CHATS", "TELEGRAM_URL",
            "CHAVE_CREDENCIAIS", "FRONT_URL", "EMAIL_SMTP_PERMITIR_LOCAL",
            "EMAIL_LEITURA_MODO", "EMAIL_IMAP_HOST", "EMAIL_IMAP_PORTA", "EMAIL_IMAP_SEGURANCA",
            "EMAIL_IMAP_USUARIO", "EMAIL_IMAP_SENHA", "EMAIL_IMAP_PASTA",
            "GOOGLE_MODO", "GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET", "GOOGLE_REDIRECT_URI", "GOOGLE_URL",
            "MICROSOFT_MODO", "MICROSOFT_CLIENT_ID", "MICROSOFT_CLIENT_SECRET", "MICROSOFT_REDIRECT_URI",
            "MICROSOFT_TENANT", "MICROSOFT_URL", "ESCRITORIO_DOMINIOS", "ANEXOS_MODO", "ANEXOS_DIRETORIO",
            "LIMITE_GASTO_COLABORADOR", "LIMITE_GASTO_SUPERVISOR",
            "LINK_DE_ACESSO_URL", "LINK_DE_ACESSO_MINUTOS", "LINK_DE_ACESSO_NO_TERMINAL", "GESTOR_INICIAL_EMAIL",
        ),
        "",
    )
)

from ferramentas import governanca

_CONECTAR = socket.socket.connect
_CONECTAR_EX = socket.socket.connect_ex


def _endereco_local(sock, endereco):
    if sock.family not in (socket.AF_INET, socket.AF_INET6):
        return True
    try:
        return ipaddress.ip_address(endereco[0]).is_loopback
    except ValueError:
        return endereco[0] == "localhost"


def _so_local(sock, endereco):
    if not _endereco_local(sock, endereco):
        raise ConnectionRefusedError("a suíte de testes não sai do computador")
    return _CONECTAR(sock, endereco)


def _so_local_ex(sock, endereco):
    if not _endereco_local(sock, endereco):
        raise ConnectionRefusedError("a suíte de testes não sai do computador")
    return _CONECTAR_EX(sock, endereco)


# Trava de segurança: nenhum teste conecta fora do 127.0.0.1 (nem por engano, nem pelo .env de quem roda).
socket.socket.connect = _so_local
socket.socket.connect_ex = _so_local_ex


@pytest.fixture(autouse=True)
def _destinos_de_registro_limpos():
    governanca.DESTINOS.clear()
    yield
    governanca.DESTINOS.clear()
