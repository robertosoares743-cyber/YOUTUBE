import sqlite3
from datetime import datetime, timezone
from pathlib import Path

ESQUEMA = """
CREATE TABLE IF NOT EXISTS videos(
  id TEXT PRIMARY KEY, criado TEXT, empresa TEXT, pilar TEXT, titulo TEXT, tese TEXT,
  gancho TEXT, ordem TEXT, grafico TEXT, paleta TEXT, ritmo TEXT,
  status TEXT, youtube_id TEXT, publicado TEXT, texto TEXT);
CREATE TABLE IF NOT EXISTS custos(
  em TEXT, video_id TEXT, servico TEXT, usd REAL, detalhe TEXT);
CREATE TABLE IF NOT EXISTS metricas(
  video_id TEXT, janela TEXT, coletado TEXT, views INTEGER, minutos REAL,
  retencao REAL, ctr REAL, PRIMARY KEY(video_id, janela));
CREATE TABLE IF NOT EXISTS origens(
  video_id TEXT, janela TEXT, origem TEXT, views INTEGER, minutos REAL, PRIMARY KEY(video_id, janela, origem));
CREATE TABLE IF NOT EXISTS buscas(
  video_id TEXT, janela TEXT, termo TEXT, views INTEGER, PRIMARY KEY(video_id, janela, termo));
CREATE TABLE IF NOT EXISTS aprendizados(em TEXT, texto TEXT);
CREATE TABLE IF NOT EXISTS noticias(url TEXT PRIMARY KEY, fonte TEXT, titulo TEXT, data TEXT);
CREATE TABLE IF NOT EXISTS radar_videos(
  youtube_id TEXT, em TEXT, titulo TEXT, views INTEGER, PRIMARY KEY(youtube_id, em));
CREATE TABLE IF NOT EXISTS cota(em TEXT, dia TEXT, metodo TEXT, unidades INTEGER);
CREATE TABLE IF NOT EXISTS espiao_canais(
  canal_id TEXT, em TEXT, nome TEXT, tema TEXT, inscritos INTEGER, resumo TEXT, PRIMARY KEY(canal_id, em));
CREATE TABLE IF NOT EXISTS espiao_videos(
  youtube_id TEXT, em TEXT, canal_id TEXT, titulo TEXT, publicado TEXT, duracao_s INTEGER, views INTEGER,
  PRIMARY KEY(youtube_id, em));
CREATE TABLE IF NOT EXISTS moldes(
  id TEXT PRIMARY KEY, criado TEXT, tema TEXT, video_ref TEXT, canal_ref TEXT, dados TEXT);
CREATE TABLE IF NOT EXISTS combinacoes(
  video_id TEXT, letra TEXT, titulo TEXT, texto TEXT, destaque TEXT, foto TEXT, gatilho TEXT, hipotese TEXT,
  escolhida INTEGER, publicada INTEGER DEFAULT 0, PRIMARY KEY(video_id, letra));
CREATE TABLE IF NOT EXISTS calendario(
  id INTEGER PRIMARY KEY AUTOINCREMENT, data TEXT, tema TEXT, pilar TEXT, pauta TEXT, gancho TEXT, molde TEXT,
  combinacao TEXT, nota INTEGER, status TEXT, video_id TEXT, motivo TEXT, atualizado TEXT, dados TEXT);
"""
COLUNAS = {"videos": {"molde": "TEXT"}}  # entram em banco criado por versão anterior


def agora():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Banco:
    def __init__(self, caminho):
        if str(caminho) != ":memory:":
            Path(caminho).parent.mkdir(parents=True, exist_ok=True)
        self.con = sqlite3.connect(caminho)
        self.con.row_factory = sqlite3.Row
        self.con.executescript(ESQUEMA)
        for tabela, novas in COLUNAS.items():
            existentes = {r["name"] for r in self.con.execute(f"PRAGMA table_info({tabela})")}
            for nome, tipo in novas.items():
                if nome not in existentes:
                    self.exe(f"ALTER TABLE {tabela} ADD COLUMN {nome} {tipo}")

    def exe(self, sql, args=()):
        with self.con:
            return self.con.execute(sql, args)

    def todos(self, sql, args=()):
        return [dict(r) for r in self.con.execute(sql, args)]

    def salvar_video(self, vid, **campos):
        self.exe("INSERT OR IGNORE INTO videos(id, criado) VALUES(?, ?)", (vid, agora()))
        for k, v in campos.items():
            self.exe(f"UPDATE videos SET {k}=? WHERE id=?", (v, vid))

    def enviados(self):
        """Vídeos que realmente chegaram ao YouTube, do mais novo ao mais antigo."""
        return self.todos("SELECT * FROM videos WHERE youtube_id IS NOT NULL ORDER BY criado DESC")

    def aprendizados(self, n=10):
        return [r["texto"] for r in self.todos(
            "SELECT texto FROM aprendizados ORDER BY em DESC LIMIT ?", (n,))]