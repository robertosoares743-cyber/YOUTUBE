"""Chamadas ao Claude com saída em JSON validada por schema."""
import json

from . import custos
from .config import env
from .erros import ErroModulo, FaltaCredencial


def disponivel():
    return bool(env("ANTHROPIC_API_KEY"))


def obj(**props):
    return {"type": "object", "properties": props, "required": list(props),
            "additionalProperties": False}


def lista(itens):
    return {"type": "array", "items": itens}


TXT = {"type": "string"}
NUM = {"type": "number"}
BOOL = {"type": "boolean"}


def _custo(cfg, uso):
    c = cfg["custos"]
    cache_escrita = getattr(uso, "cache_creation_input_tokens", 0) or 0
    cache_leitura = getattr(uso, "cache_read_input_tokens", 0) or 0
    ferramentas = getattr(uso, "server_tool_use", None)
    buscas = (getattr(ferramentas, "web_search_requests", 0) or 0) if ferramentas else 0
    usd = ((uso.input_tokens + 1.25 * cache_escrita) * c["llm_entrada"]
           + cache_leitura * c["llm_cache_leitura"]
           + uso.output_tokens * c["llm_saida"]) / 1e6 + buscas * c["busca_web_por_mil"] / 1000
    return usd, buscas


def gerar_json(ctx, sistema, pedido, schema, busca=False, rotulo="llm"):
    if not disponivel():
        raise FaltaCredencial(
            "ANTHROPIC_API_KEY ausente: crie em https://platform.claude.com e cole no arquivo .env")
    import anthropic

    cfg = ctx.cfg["llm"]
    pior = cfg["max_tokens"] * ctx.cfg["custos"]["llm_saida"] / 1e6 + (1.0 if busca else 0.1)
    cliente = anthropic.Anthropic(api_key=env("ANTHROPIC_API_KEY"))
    extra = {}
    if busca:
        extra["tools"] = [{"type": "web_search_20260318", "name": "web_search",
                           "max_uses": cfg["max_buscas"]}]
    msgs = [{"role": "user", "content": pedido}]
    tentativas_schema = 0
    for _ in range(8):
        custos.reservar(ctx, pior, rotulo)
        try:
            with cliente.beta.messages.stream(
                model=cfg["modelo"], max_tokens=cfg["max_tokens"], system=sistema,
                messages=msgs, betas=["server-side-fallback-2026-07-01"], fallbacks="default",
                output_config={"effort": cfg["esforco"],
                               "format": {"type": "json_schema", "schema": schema}},
                **extra) as fluxo:
                r = fluxo.get_final_message()
        except anthropic.AuthenticationError as e:
            raise FaltaCredencial("ANTHROPIC_API_KEY recusada pela API: gere outra chave") from e
        except anthropic.RateLimitError as e:
            raise ErroModulo("Claude: limite de uso atingido, tente mais tarde") from e
        except anthropic.APIStatusError as e:
            raise ErroModulo(f"Claude: erro HTTP {e.status_code}: {e.message}") from e
        except anthropic.APIConnectionError as e:
            raise ErroModulo("Claude: sem conexão com a API") from e
        usd, buscas = _custo(ctx.cfg, r.usage)
        custos.registrar(ctx, rotulo, usd, f"{r.model} buscas={buscas}")
        if r.stop_reason == "pause_turn":
            msgs.append({"role": "assistant", "content": r.content})
            if getattr(r, "container", None):
                extra["container"] = r.container.id
            continue
        if r.stop_reason == "schema_enforcement_failed" and tentativas_schema == 0:
            tentativas_schema = 1
            continue
        if r.stop_reason != "end_turn":
            raise ErroModulo(f"Claude parou sem resposta utilizável: {r.stop_reason}")
        texto = next((b.text for b in reversed(r.content) if b.type == "text"), None)
        if not texto:
            raise ErroModulo("Claude devolveu resposta vazia")
        return json.loads(texto)
    raise ErroModulo("Claude não concluiu após várias retomadas")