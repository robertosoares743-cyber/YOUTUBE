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
CREATE TABLE IF NOT EXISTS aprendizados(em TEXT, texto TEXT);
CREATE TABLE IF NOT EXISTS noticias(url TEXT PRIMARY KEY, fonte TEXT, titulo TEXT, data TEXT);
CREATE TABLE IF NOT EXISTS radar_videos(
  youtube_id TEXT, em TEXT, titulo TEXT, views INTEGER, PRIMARY KEY(youtube_id, em));
"""


def agora():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Banco:
    def __init__(self, caminho):
        if str(caminho) != ":memory:":
            Path(caminho).parent.mkdir(parents=True, exist_ok=True)
        self.con = sqlite3.connect(caminho)
        self.con.row_factory = sqlite3.Row
        self.con.executescript(ESQUEMA)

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