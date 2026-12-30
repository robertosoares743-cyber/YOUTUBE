"""Império em Jogo: python main.py run | dry-run | radar | espionar | ideias | anatomia | titulos | calendario | fotos | analisar | registro | internacional | produto | auth | conta | chaves | status"""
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
    for nome, ajuda in (("espionar", "passo 1: o que funciona, morreu e falta nos canais concorrentes"), ("ideias", "passo 2: ideias com nota, prova e link"),
                        ("anatomia", "passo 3: moldes de retenção tirados de vídeos virais"), ("calendario", "passo 5: pautas prontas com data, molde e título")):
        p = sub.add_parser(nome, help=ajuda)
        p.add_argument("--retomar", metavar="ID", help="continua um planejamento anterior")
        if nome == "anatomia":
            p.add_argument("--video", action="append", default=[], metavar="ID", help="disseca este vídeo do YouTube; a legenda fica em data/legendas/ID.txt")
    p = sub.add_parser("comentar", help="escreve o comentário do canal em todo Short que já está no ar e ainda não tem")
    p.add_argument("--ate", metavar="HORAS", type=float, default=0, help="fica de plantão por estas horas e comenta cada Short agendado assim que ele entra no ar")
    sub.add_parser("titulos", help="passo 4: combinações de título e capa publicadas, a hipótese e o CTR")
    sub.add_parser("analisar", help="coleta métricas dos vídeos publicados")
    p = sub.add_parser("internacional", help="legenda e narração em outro idioma de uma peça pronta (INTERNACIONAL.md)")
    p.add_argument("--retomar", metavar="ID", required=True, help="a execução da peça")
    p.add_argument("--peca", default="longo", help="longo, short1, short2 ou short3")
    p.add_argument("--idioma", default="en")
    p.add_argument("--enviar", metavar="YOUTUBE_ID", help="envia a legenda e o título/descrição traduzidos a este vídeo")
    p.add_argument("--so-legenda", action="store_true", help="só a faixa de legenda opcional, sem dublagem; vale para todo vídeo, de qualquer tema")
    p = sub.add_parser("fotos", help="mostra as fotos candidatas de cada assunto numa prancha; nenhuma entra em vídeo sem ser escolhida aqui")
    p.add_argument("--termos", required=True, help="assuntos separados por |")
    p.add_argument("--escolher", help="números da prancha, do melhor ao pior, um grupo por assunto: 2,1|3 (vazio = nenhuma serve)")
    sub.add_parser("registro", help="grava REGISTRO_PECAS.md: cada peça no ar, com conta, formato, verificação e métricas")
    sub.add_parser("produto", help="confere o link do produto no perfil do canal e guarda a tela real que aparece nos Shorts divididos")
    p = sub.add_parser("auth", help="login no YouTube pelo navegador")
    p.add_argument("--conta", metavar="NOME", help="outra conta, com arquivos próprios em secrets/NOME/")
    p.add_argument("--link", action="store_true", help="mostra o endereço do login em vez de abrir o navegador")
    p = sub.add_parser("conta", help="confere o canal ligado ao login, sem publicar")
    p.add_argument("--conta", metavar="NOME", help="outra conta, com arquivos próprios em secrets/NOME/")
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
        elif a.cmd in pipeline.PASSOS:
            ctx, d, arq = pipeline.metodo(a.cmd, a.retomar, getattr(a, "video", ()))
            print("\n".join(f"AVISO: {x}" for x in ctx.avisos))
            print(f"\nPlanejamento: {ctx.video_id}\nDados: output/{ctx.video_id}/\nRelatório: reports/{arq.name}\nCota do YouTube hoje: {youtube.cota_hoje(ctx.db)}")
        elif a.cmd == "fotos":
            from src.core import fotos
            ctx, termos = pipeline.contexto(), [t.strip() for t in a.termos.split("|") if t.strip()]
            if a.escolher is None:
                arq = ctx.raiz / "output" / "prancha_fotos.jpg"
                fotos.prancha(ctx, termos, arq)
                print(f"Prancha: {arq}")
            else:
                for t, ordem in zip(termos, a.escolher.split("|")):
                    fotos.ordenar(t, [int(n) for n in ordem.split(",") if n.strip()])
                    print(f"{t}: {ordem or 'nenhuma serve'}")
        elif a.cmd == "titulos":
            from src.agents import a10_analista
            ctx = pipeline.contexto()
            ls = a10_analista.hipoteses(ctx.db)
            for l in ls:
                print(f"{l['video_id']} {l['letra']} | {l['titulo']} | {l['texto']} | {l['gatilho']}: {l['hipotese']}\n   CTR: {l['ctr'] if l['ctr'] is not None else '-'} ({l['veredito']})")
            if not ls:
                print("Nenhuma combinação publicada ainda. As de cada vídeo ficam em output/ID/06_titulo.json")
        elif a.cmd == "analisar":
            from src.agents import a01_radar, a03_estrategista, a09_publicador, a10_analista
            from src.core import memoria
            ctx = pipeline.contexto()
            if youtube.TOKEN.exists():
                memoria.sincronizar(ctx, a03_estrategista.PILARES)
            a01_radar.noticias(ctx)
            print(json.dumps(a10_analista.executar(ctx), ensure_ascii=False, indent=2))
            if youtube.TOKEN.exists():
                for titulo, link in a09_publicador.comentar_no_ar(ctx, youtube.canal()):
                    print(f"Comentário do canal em '{titulo}'. Se ainda não fixou: {link}")
            print("\n".join(f"AVISO: {x}" for x in ctx.avisos))
        elif a.cmd == "comentar":
            from datetime import datetime, timedelta, timezone
            from src.agents import a09_publicador
            ctx = pipeline.contexto()
            a09_publicador.acompanhar(ctx, youtube.canal(), datetime.now(timezone.utc) + timedelta(hours=a.ate))
            print("\n".join(f"AVISO: {x}" for x in ctx.avisos))
        elif a.cmd == "internacional":
            from src import internacional
            ctx = pipeline.contexto(True, a.retomar)
            voz = ctx.ler("07_voz") or {}
            voz = voz.get("longo") if a.peca == "longo" else (voz.get("shorts") or [None] * 9)[int(a.peca[5:]) - 1]
            if not voz:
                raise ErroModulo(f"a narração de {a.peca} não está em output/{a.retomar}/07_voz.json")
            r = internacional.gerar(ctx, a.peca, voz, a.idioma, so_legenda=a.so_legenda)
            print(json.dumps(r, ensure_ascii=False, indent=2))
            if a.enviar:
                print(internacional.enviar(youtube.canal(), a.enviar, ctx.ler(f"{a.peca}.{a.idioma}"), ctx.pasta / r["legenda"], a.idioma))
        elif a.cmd == "produto":
            from src import anuncio
            ctx = pipeline.contexto()
            print(f"Link conferido no perfil: {anuncio.conferir_perfil(ctx)}")
        elif a.cmd == "registro":
            from src import registro
            ctx = pipeline.contexto()
            nomes = [c["nome"] for c in ctx.cfg.get("contas", {}).values()]
            d = registro.coletar(youtube.canal(), youtube.analytics(), ctx.cfg["canal"]["nome"], registro.de_outras_contas(ctx.raiz, nomes))
            print(f"{len(d['pecas'])} peças em {registro.gravar(ctx.raiz, d).name}")
        elif a.cmd == "auth":
            youtube.credenciais(interativo=True, conta=a.conta, navegador=not a.link)
            print("Login concluído.")
        elif a.cmd == "conta":
            c = youtube.conferir(a.conta)
            print(f"Canal: {c['nome']} {c['endereco']}\nVídeos no canal: {c['videos']}\nVídeos com mais de 15 minutos: {c['videos_longos']}")
        elif a.cmd == "chaves":
            from src.core import chaves
            chaves.janela()[0].mainloop()
        else:
            ctx = pipeline.contexto()
            for c in ("YOUTUBE_API_KEY", "ANTHROPIC_API_KEY", "GOOGLE_TTS_API_KEY", "PEXELS_API_KEY"):
                print(f"{c}: {'ok' if env(c) else 'falta'}")
            print(f"Login do YouTube: {'ok' if youtube.TOKEN.exists() else 'falta'}")
            print(f"Cota do YouTube hoje: {youtube.cota_hoje(ctx.db)} de {ctx.cfg['cota']['teto_diario']} unidades")
            print(f"Gasto no mês: US$ {custos.total_mes(ctx.db):.2f} de {ctx.cfg['custos']['teto_mensal_usd']}")
            for v in ctx.db.todos("SELECT id, status, titulo, youtube_id FROM videos ORDER BY criado DESC LIMIT 5"):
                print(f"{v['id']} | {v['status']} | {v['titulo'] or '-'} | {v['youtube_id'] or 'não enviado'}")
    except (FaltaCredencial, ErroModulo) as e:
        print(f"PARADO: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())