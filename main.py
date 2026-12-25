"""Império em Jogo: python main.py run | dry-run | radar | analisar | auth | chaves | status"""
import argparse
import json
import sys


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Império em Jogo")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for nome, ajuda in (("run", "ciclo completo, publica sozinho"), ("dry-run", "ciclo completo sem publicar")):
        p = sub.add_parser(nome, help=ajuda)
        p.add_argument("--retomar", metavar="ID", help="continua uma execução anterior")
    sub.add_parser("radar", help="só mostra as 10 pautas mais fortes")
    sub.add_parser("analisar", help="coleta métricas dos vídeos publicados")
    sub.add_parser("auth", help="login no YouTube pelo navegador")
    sub.add_parser("chaves", help="abre a janela para guardar as chaves")
    sub.add_parser("status", help="credenciais, custos e últimos vídeos")
    a = ap.parse_args()

    from src import pipeline
    from src.core import custos, youtube
    from src.core.config import env
    from src.core.erros import ErroModulo, FaltaCredencial

    try:
        if a.cmd in ("run", "dry-run"):
            ctx, _, fim, arq = pipeline.ciclo(a.cmd == "dry-run", a.retomar)
            print(f"\n{fim['status'].upper()}" + (f": {fim['motivo']}" if fim["motivo"] else ""))
            print(f"Execução: {ctx.video_id}\nRelatório: reports/{arq.name}")
            return 0 if fim["status"] == "concluido" else 1
        if a.cmd == "radar":
            ctx, d = pipeline.radar_apenas()
            r, e = d["01_radar"], d["03_estrategia"]
            print(f"{r['total_noticias']} notícias em 7 dias: {r['por_fonte']}")
            for n, p in enumerate(e["top10"], 1):
                print(f"\n{n}. [{p['nota']}] {p['empresa']} (pilar {p['pilar']}) {p['parcelas']}\n   {p['justificativa']}")
                print("\n".join(f"   - {t}" for t in p["manchetes"]))
            print(f"\nESCOLHIDA: {e['escolhida']['empresa']} | {e['escolhida']['pilar_nome']}")
            print("\n".join(f"AVISO: {x}" for x in ctx.avisos))
        elif a.cmd == "analisar":
            from src.agents import a01_radar, a03_estrategista, a10_analista
            from src.core import memoria
            ctx = pipeline.contexto()
            if youtube.TOKEN.exists():
                memoria.sincronizar(ctx, a03_estrategista.PILARES)
            a01_radar.noticias(ctx)
            print(json.dumps(a10_analista.executar(ctx), ensure_ascii=False, indent=2))
            print("\n".join(f"AVISO: {x}" for x in ctx.avisos))
        elif a.cmd == "auth":
            youtube.credenciais(interativo=True)
            print("Login concluído.")
        elif a.cmd == "chaves":
            from src.core import chaves
            chaves.janela()[0].mainloop()
        else:
            ctx = pipeline.contexto()
            for c in ("YOUTUBE_API_KEY", "ANTHROPIC_API_KEY", "GOOGLE_TTS_API_KEY", "PEXELS_API_KEY"):
                print(f"{c}: {'ok' if env(c) else 'falta'}")
            print(f"Login do YouTube: {'ok' if youtube.TOKEN.exists() else 'falta'}")
            print(f"Gasto no mês: US$ {custos.total_mes(ctx.db):.2f} de {ctx.cfg['custos']['teto_mensal_usd']}")
            for v in ctx.db.todos("SELECT id, status, titulo, youtube_id FROM videos ORDER BY criado DESC LIMIT 5"):
                print(f"{v['id']} | {v['status']} | {v['titulo'] or '-'} | {v['youtube_id'] or 'não enviado'}")
    except (FaltaCredencial, ErroModulo) as e:
        print(f"PARADO: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())