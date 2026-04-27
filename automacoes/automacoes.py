"""
================================================================================
  AUTOMAÇÕES DE MARKETING — Backend completo
  Hospede no Railway (railway.app) — plano grátis
================================================================================

COMO RODAR LOCALMENTE:
  pip install -r requirements.txt
  python automacoes.py

COMO SUBIR NO RAILWAY:
  1. Crie conta em railway.app (grátis, sem cartão)
  2. Clique em "New Project" → "Deploy from GitHub"
  3. Faça upload deste arquivo e do requirements.txt
  4. Configure as variáveis de ambiente na aba "Variables"
================================================================================
"""

import os
import json
import time
import random
import datetime
import smtplib
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ── Configurações via variáveis de ambiente (Railway → Variables) ──────────────
SUPABASE_URL     = os.getenv("SUPABASE_URL", "")      # Ex: https://xyz.supabase.co
SUPABASE_KEY     = os.getenv("SUPABASE_KEY", "")      # Chave anon do Supabase
SLACK_WEBHOOK    = os.getenv("SLACK_WEBHOOK", "")     # Webhook do Slack (grátis)
EMAIL_REMETENTE  = os.getenv("EMAIL_REMETENTE", "")   # Seu Gmail
EMAIL_SENHA      = os.getenv("EMAIL_SENHA", "")       # Senha de app do Gmail
EMAIL_DESTINO    = os.getenv("EMAIL_DESTINO", "")     # Para quem enviar relatório

# ══════════════════════════════════════════════════════════════════════════════
#  AUTOMAÇÃO 1 — Relatório Semanal de Marketing
#  Roda toda segunda-feira às 8h (configure no Railway Cron)
# ══════════════════════════════════════════════════════════════════════════════

def relatorio_semanal():
    """
    Coleta dados das últimas 2 semanas, calcula métricas
    e envia relatório por e-mail.
    """
    print("[RELATÓRIO] Iniciando coleta de dados...")

    # ── Simula dados de campanhas (substitua pela API real: Google Ads, Meta, etc.)
    dados = {
        "semana_atual": {
            "leads":      random.randint(1100, 1400),
            "conversoes": random.randint(30, 60),
            "gasto_total": round(random.uniform(4000, 6000), 2),
        },
        "semana_anterior": {
            "leads":      random.randint(900, 1100),
            "conversoes": random.randint(25, 50),
            "gasto_total": round(random.uniform(3800, 5500), 2),
        }
    }

    sa = dados["semana_atual"]
    sp = dados["semana_anterior"]

    # ── Calcula métricas
    cpl        = round(sa["gasto_total"] / max(sa["leads"], 1), 2)
    taxa_conv  = round(sa["conversoes"] / max(sa["leads"], 1) * 100, 2)
    variacao   = round((sa["leads"] - sp["leads"]) / max(sp["leads"], 1) * 100, 1)

    print(f"[RELATÓRIO] Leads: {sa['leads']} ({variacao:+}% vs semana ant.)")
    print(f"[RELATÓRIO] Custo por lead: R${cpl} | Taxa conversão: {taxa_conv}%")

    # ── Salva no Supabase
    salvar_supabase("relatorios", {
        "data":        datetime.date.today().isoformat(),
        "leads":       sa["leads"],
        "conversoes":  sa["conversoes"],
        "cpl":         cpl,
        "taxa_conv":   taxa_conv,
        "variacao_pct": variacao
    })

    # ── Monta e-mail HTML
    html = f"""
    <html><body style="font-family:sans-serif;max-width:600px;margin:auto;padding:20px">
      <h2 style="color:#185FA5">Relatório Semanal de Marketing</h2>
      <p style="color:#555">{datetime.date.today().strftime('%d/%m/%Y')}</p>

      <table width="100%" cellpadding="12" style="border-collapse:collapse;margin:20px 0">
        <tr style="background:#E6F1FB">
          <td><b>Leads gerados</b></td>
          <td style="text-align:right;font-size:20px"><b>{sa['leads']:,}</b></td>
          <td style="color:{'green' if variacao >= 0 else 'red'}">{variacao:+}%</td>
        </tr>
        <tr style="background:#f7f7f5">
          <td>Taxa de conversão</td>
          <td style="text-align:right">{taxa_conv}%</td>
          <td></td>
        </tr>
        <tr style="background:#E6F1FB">
          <td>Custo por lead</td>
          <td style="text-align:right">R$ {cpl}</td>
          <td></td>
        </tr>
        <tr style="background:#f7f7f5">
          <td>Gasto total</td>
          <td style="text-align:right">R$ {sa['gasto_total']:,.2f}</td>
          <td></td>
        </tr>
      </table>

      <p style="color:#888;font-size:12px">Gerado automaticamente pela plataforma de automações.</p>
    </body></html>
    """

    enviar_email(
        assunto=f"Relatório Semanal — {datetime.date.today().strftime('%d/%m/%Y')}",
        corpo_html=html
    )

    print("[RELATÓRIO] ✓ Concluído e enviado por e-mail!")


# ══════════════════════════════════════════════════════════════════════════════
#  AUTOMAÇÃO 2 — Alerta de Anomalia na Taxa de Conversão
#  Roda a cada hora (configure no Railway Cron)
# ══════════════════════════════════════════════════════════════════════════════

def alerta_anomalia():
    """
    Compara a taxa de conversão atual com a média dos últimos 7 dias.
    Se cair mais de 20%, dispara alerta no Slack.
    """
    print("[ALERTA] Verificando taxa de conversão...")

    # Simula dados (substitua pela API do seu CRM/analytics)
    taxa_atual  = round(random.uniform(1.5, 5.0), 2)
    media_7dias = 3.4  # Busque do Supabase em produção

    queda_pct = round((taxa_atual - media_7dias) / media_7dias * 100, 1)

    print(f"[ALERTA] Taxa atual: {taxa_atual}% | Média 7 dias: {media_7dias}%")
    print(f"[ALERTA] Variação: {queda_pct:+}%")

    # ── Dispara alerta se queda > 20%
    if queda_pct < -20:
        msg = (
            f"⚠️ *Alerta de Anomalia — Taxa de Conversão*\n"
            f"Taxa atual: *{taxa_atual}%* (média 7 dias: {media_7dias}%)\n"
            f"Queda de *{abs(queda_pct)}%* — acima do limiar de 20%.\n"
            f"Verifique as campanhas no dashboard."
        )
        enviar_slack(msg)
        print("[ALERTA] ⚠ Alerta enviado ao Slack!")
    else:
        print("[ALERTA] ✓ Taxa dentro do normal. Nenhum alerta necessário.")

    salvar_supabase("monitoramento", {
        "hora":       datetime.datetime.now().isoformat(),
        "taxa_atual": taxa_atual,
        "media_ref":  media_7dias,
        "variacao":   queda_pct,
        "alertou":    queda_pct < -20
    })


# ══════════════════════════════════════════════════════════════════════════════
#  AUTOMAÇÃO 3 — Score de Lead com IA
#  Chama a API da Anthropic para classificar leads em tempo real
# ══════════════════════════════════════════════════════════════════════════════

def score_lead(lead: dict) -> dict:
    """
    Recebe dados de um lead e usa IA para calcular score 0-100
    e classificar como Frio / Morno / Quente.

    Parâmetros:
      lead = {
        "nome": "João Silva",
        "email": "joao@empresa.com",
        "cargo": "CEO",
        "empresa": "Tech Ltda",
        "paginas_visitadas": 5,
        "tempo_site_min": 12,
        "abriu_email": True
      }
    """
    print(f"[SCORE] Analisando lead: {lead.get('nome', 'Desconhecido')}")

    anthropic_key = os.getenv("ANTHROPIC_API_KEY", "")

    if not anthropic_key:
        # Modo demo sem chave de API
        score = random.randint(40, 95)
    else:
        prompt = f"""
Você é um especialista em qualificação de leads B2B.
Analise os dados abaixo e retorne um JSON com score (0-100) e classificacao (Frio/Morno/Quente).
Responda SOMENTE com JSON, sem texto adicional.

Lead:
- Nome: {lead.get('nome')}
- Cargo: {lead.get('cargo')}
- Empresa: {lead.get('empresa')}
- Páginas visitadas: {lead.get('paginas_visitadas', 0)}
- Tempo no site: {lead.get('tempo_site_min', 0)} minutos
- Abriu e-mail: {lead.get('abriu_email', False)}

Formato esperado: {{"score": 75, "classificacao": "Quente", "motivo": "cargo decisor + alto engajamento"}}
"""
        try:
            resp = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": anthropic_key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json"
                },
                json={
                    "model": "claude-haiku-4-5-20251001",
                    "max_tokens": 200,
                    "messages": [{"role": "user", "content": prompt}]
                },
                timeout=15
            )
            texto = resp.json()["content"][0]["text"]
            resultado = json.loads(texto)
            score = resultado.get("score", 50)
        except Exception as e:
            print(f"[SCORE] Erro na API: {e}. Usando score padrão.")
            score = 50

    classificacao = "Quente" if score >= 70 else ("Morno" if score >= 40 else "Frio")

    lead_score = {**lead, "score": score, "classificacao": classificacao}

    salvar_supabase("leads_scores", lead_score)

    print(f"[SCORE] ✓ Score: {score}/100 → {classificacao}")
    return lead_score


# ══════════════════════════════════════════════════════════════════════════════
#  AUTOMAÇÃO 4 — Budget Optimizer
#  Redistribui orçamento entre canais com base no CPA
# ══════════════════════════════════════════════════════════════════════════════

def budget_optimizer(budget_total: float = 5000.0, cpa_meta: float = 15.0):
    """
    Analisa CPA por canal e redistribui o orçamento.
    Pausa canais com CPA acima da meta.

    budget_total: orçamento mensal em R$
    cpa_meta:     custo por aquisição máximo aceitável
    """
    print(f"[BUDGET] Otimizando budget de R${budget_total:.2f} | CPA meta: R${cpa_meta}")

    # Simula dados de canais (substitua pela API do Google Ads / Meta)
    canais = [
        {"nome": "Instagram",  "cpa": round(random.uniform(7, 13), 2),  "orcamento": 1500},
        {"nome": "Google Ads", "cpa": round(random.uniform(9, 16), 2),  "orcamento": 2000},
        {"nome": "LinkedIn",   "cpa": round(random.uniform(18, 35), 2), "orcamento": 1000},
        {"nome": "Email",      "cpa": round(random.uniform(3, 8), 2),   "orcamento": 500},
    ]

    ativos   = [c for c in canais if c["cpa"] <= cpa_meta]
    pausados = [c for c in canais if c["cpa"] >  cpa_meta]

    print(f"\n[BUDGET] CPA por canal:")
    for c in canais:
        status = "✓" if c["cpa"] <= cpa_meta else "⚠ PAUSAR"
        print(f"  {c['nome']:15} R${c['cpa']:5.2f}/lead  {status}")

    # Redistribui orçamento proporcionalmente ao inverso do CPA
    if ativos:
        inv_total = sum(1 / c["cpa"] for c in ativos)
        economia  = sum(c["orcamento"] for c in pausados)
        novo_budget = budget_total - economia

        for c in ativos:
            c["novo_orcamento"] = round((1 / c["cpa"] / inv_total) * novo_budget, 2)

    print(f"\n[BUDGET] Canais pausados: {[c['nome'] for c in pausados]}")
    print(f"[BUDGET] Orçamento realocado: R${sum(c.get('novo_orcamento', 0) for c in ativos):.2f}")

    if pausados:
        msg = (
            f"💰 *Budget Optimizer — Relatório*\n"
            + "\n".join([f"• {c['nome']}: CPA R${c['cpa']} → *pausado*" for c in pausados])
            + f"\n✅ Budget realocado para canais eficientes."
        )
        enviar_slack(msg)

    salvar_supabase("budget_log", {
        "data":     datetime.date.today().isoformat(),
        "canais":   json.dumps(canais),
        "pausados": json.dumps([c["nome"] for c in pausados]),
        "economia": sum(c["orcamento"] for c in pausados)
    })

    print("[BUDGET] ✓ Otimização concluída!")


# ══════════════════════════════════════════════════════════════════════════════
#  UTILITÁRIOS
# ══════════════════════════════════════════════════════════════════════════════

def salvar_supabase(tabela: str, dados: dict):
    """Salva dados no Supabase (PostgreSQL grátis)."""
    if not SUPABASE_URL or not SUPABASE_KEY:
        print(f"  [DB] Supabase não configurado — pulando salvamento em '{tabela}'")
        return
    try:
        resp = requests.post(
            f"{SUPABASE_URL}/rest/v1/{tabela}",
            headers={
                "apikey":        SUPABASE_KEY,
                "Authorization": f"Bearer {SUPABASE_KEY}",
                "Content-Type":  "application/json",
                "Prefer":        "return=minimal"
            },
            json=dados,
            timeout=10
        )
        if resp.status_code in (200, 201):
            print(f"  [DB] ✓ Salvo em '{tabela}'")
        else:
            print(f"  [DB] Erro {resp.status_code}: {resp.text}")
    except Exception as e:
        print(f"  [DB] Erro de conexão: {e}")


def enviar_email(assunto: str, corpo_html: str):
    """Envia e-mail via Gmail (SMTP gratuito)."""
    if not EMAIL_REMETENTE or not EMAIL_SENHA:
        print("  [EMAIL] Credenciais não configuradas — pulando envio.")
        return
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = assunto
        msg["From"]    = EMAIL_REMETENTE
        msg["To"]      = EMAIL_DESTINO
        msg.attach(MIMEText(corpo_html, "html"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
            s.login(EMAIL_REMETENTE, EMAIL_SENHA)
            s.sendmail(EMAIL_REMETENTE, EMAIL_DESTINO, msg.as_string())
        print(f"  [EMAIL] ✓ E-mail enviado para {EMAIL_DESTINO}")
    except Exception as e:
        print(f"  [EMAIL] Erro: {e}")


def enviar_slack(mensagem: str):
    """Envia notificação no Slack via Webhook."""
    if not SLACK_WEBHOOK:
        print(f"  [SLACK] Webhook não configurado. Mensagem: {mensagem[:60]}...")
        return
    try:
        requests.post(SLACK_WEBHOOK, json={"text": mensagem}, timeout=10)
        print("  [SLACK] ✓ Notificação enviada!")
    except Exception as e:
        print(f"  [SLACK] Erro: {e}")


# ══════════════════════════════════════════════════════════════════════════════
#  PONTO DE ENTRADA
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 60)
    print("  AUTOMAÇÕES DE MARKETING — Executando todas")
    print("=" * 60)

    print("\n[1/4] RELATÓRIO SEMANAL")
    relatorio_semanal()

    print("\n[2/4] ALERTA DE ANOMALIA")
    alerta_anomalia()

    print("\n[3/4] SCORE DE LEAD (exemplo)")
    lead_exemplo = {
        "nome":              "Maria Silva",
        "email":             "maria@empresa.com",
        "cargo":             "Diretora de Marketing",
        "empresa":           "Grupo XYZ",
        "paginas_visitadas": 7,
        "tempo_site_min":    15,
        "abriu_email":       True
    }
    resultado = score_lead(lead_exemplo)
    print(f"  Resultado: {resultado}")

    print("\n[4/4] BUDGET OPTIMIZER")
    budget_optimizer(budget_total=5000, cpa_meta=15)

    print("\n" + "=" * 60)
    print("  Todas as automações concluídas com sucesso!")
    print("=" * 60)
