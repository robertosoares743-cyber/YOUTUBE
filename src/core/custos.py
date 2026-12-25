from .db import agora
from .erros import TetoCusto


def total_mes(db):
    r = db.todos("SELECT COALESCE(SUM(usd),0) t FROM custos WHERE substr(em,1,7)=?", (agora()[:7],))
    return r[0]["t"]


def total_video(db, video_id):
    r = db.todos("SELECT COALESCE(SUM(usd),0) t FROM custos WHERE video_id=?", (video_id,))
    return r[0]["t"]


def reservar(ctx, estimativa, servico):
    """Barra a chamada antes de gastar, usando o pior caso estimado."""
    teto = ctx.cfg["custos"]["teto_mensal_usd"]
    gasto = total_mes(ctx.db)
    if gasto + estimativa > teto:
        raise TetoCusto(
            f"{servico}: gasto no mês US$ {gasto:.2f} + até US$ {estimativa:.2f} "
            f"passaria do teto de US$ {teto:.2f} (custos.teto_mensal_usd)")


def registrar(ctx, servico, usd, detalhe=""):
    ctx.db.exe("INSERT INTO custos VALUES(?,?,?,?,?)",
               (agora(), ctx.video_id, servico, usd, detalhe))