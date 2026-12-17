"""Triagem local da caixa _InBOX. As interpretações técnicas são registradas à parte."""

import argparse
import fcntl
import hashlib
import json
import os
import stat
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
MIN_IDADE = 3
PARCIAIS = (".part", ".crdownload", ".filepart", ".download", ".tmp")


def agora():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def imprimir(texto):
    # Nomes externos podem conter quebras de linha e sequências de controle.
    print(json.dumps(texto, ensure_ascii=False))


def assinatura(st):
    return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns


def em_escrita(st):
    """No Linux, retém também cópias em pausa com uma data antiga de origem."""
    if time.time_ns() - st.st_ctime_ns < MIN_IDADE * 10**9:
        return True
    for pasta in Path("/proc").glob("[0-9]*/fd"):
        try:
            for fd in pasta.iterdir():
                try:
                    outro = fd.stat()
                    if (st.st_dev, st.st_ino) != (outro.st_dev, outro.st_ino):
                        continue
                    info = (pasta.parent / "fdinfo" / fd.name).read_text()
                    flags = next(s for s in info.splitlines() if s.startswith("flags:"))
                    if int(flags.split()[1], 8) & os.O_ACCMODE != os.O_RDONLY:
                        return True
                except (OSError, StopIteration):
                    continue
        except OSError:
            continue
    return False


def executar(*cmd):
    return subprocess.run(cmd, capture_output=True, timeout=60, check=True).stdout.decode(
        "utf-8", errors="replace"
    ).strip()


def identificar(original):
    """Obtém dados técnicos. Nenhum conteúdo recebido é executado ou publicado."""
    dados = {}
    try:
        tipo = executar("file", "-b", "--mime-type", "--", str(original))
        dados["mime"] = tipo
        if tipo.startswith("image/") and tipo != "image/svg+xml":
            from PIL import Image
            with Image.open(original) as imagem:
                dados.update(formato=imagem.format, pixels=list(imagem.size),
                             orientacao=imagem.getexif().get(274, 1))
            with Image.open(original) as imagem:
                imagem.verify()
        elif tipo.startswith(("video/", "audio/")):
            dados["midia"] = json.loads(executar(
                "ffprobe", "-v", "error", "-protocol_whitelist", "file,pipe",
                "-format_whitelist", "mov,matroska,webm,avi,mpeg,mpegts,flac,wav,mp3,aac,ogg,asf",
                "-show_entries", "stream=codec_type,codec_name,width,height,avg_frame_rate,"
                "sample_rate,channels:format=duration", "-of", "json", str(original)
            ))
        elif tipo == "application/pdf":
            info = executar("pdfinfo", str(original))
            dados["paginas"] = int(next(s.split(":")[1] for s in info.splitlines()
                                       if s.startswith("Pages:")))
        elif tipo.startswith("text/"):
            with original.open("rb") as arquivo:
                dados["trecho"] = arquivo.read(1024).decode("utf-8-sig", "replace")
    except Exception as exc:
        # Dado ilegível ou formato sem suporte continua disponível para revisão.
        dados["conferir_formato"] = type(exc).__name__
    return dados


def sincronizar(pasta):
    fd = os.open(pasta, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def gravar(ficha, dados):
    with tempfile.NamedTemporaryFile(mode="w", dir=ficha.parent, delete=False) as arq:
        json.dump(dados, arq, ensure_ascii=True, indent=2)
        arq.write("\n")
        arq.flush()
        os.fsync(arq.fileno())
    os.replace(arq.name, ficha)
    sincronizar(ficha.parent)


def sha(arquivo):
    with arquivo.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def pasta_privada(destino):
    destino.mkdir(mode=0o700, exist_ok=True)
    if destino.is_symlink() or not destino.is_dir():
        raise ValueError(f"Diretório inválido {destino}")


def importar(base, relativo, fd):
    nome = relativo.name
    antes = os.stat(nome, dir_fd=fd, follow_symlinks=False)
    if not stat.S_ISREG(antes.st_mode):
        raise ValueError("item especial ou link, mantido para conferência")
    if nome.lower().endswith(PARCIAIS) or em_escrita(antes):
        raise ValueError("cópia recente ou incompleta, mantida para a próxima leitura")
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        copia = Path(tmp) / "dados"
        digest = hashlib.sha256()
        origem = os.open(nome, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
        with os.fdopen(origem, "rb") as arq, copia.open("xb") as gravacao:
            if assinatura(os.fstat(origem)) != assinatura(antes):
                raise ValueError("arquivo trocado antes da cópia")
            while bloco := arq.read(2**20):
                gravacao.write(bloco)
                digest.update(bloco)
            gravacao.flush()
            os.fsync(gravacao.fileno())

        chave = digest.hexdigest()
        pasta = base / chave
        pasta_privada(pasta)
        pasta_privada(pasta / "original")
        ficha = pasta / "ficha.json"
        dados = json.loads(ficha.read_text()) if ficha.exists() else {}
        original = pasta / "original" / Path(dados.get("arquivo", nome)).name
        if original.is_symlink():
            raise ValueError("link inesperado no acervo")
        if not original.exists():
            copia.chmod(0o600)
            os.link(copia, original)
            sincronizar(original.parent)
            sincronizar(base)
        if original.stat().st_size != antes.st_size or sha(original) != chave:
            raise ValueError("o SHA-256 do acervo difere da entrada, original preservado")

        if not dados:
            dados = dict(sha256=chave, bytes=antes.st_size, arquivo=nome,
                         dados=identificar(original), entradas=[], analises=[])
        if dados["sha256"] != chave:
            raise ValueError("índice do acervo inconsistente")
        evento = dict(caminho=str(relativo), mtime_ns=antes.st_mtime_ns, ctime_ns=antes.st_ctime_ns)
        if not dados["entradas"] or any(dados["entradas"][-1].get(k) != v for k,v in evento.items()):
            dados["entradas"].append(dict(**evento, recebido=agora()))
        dados["pendente"] = True
        gravar(ficha, dados)
        # Retirar somente a mesma entrada da qual foi feita a cópia confirmada.
        if em_escrita(antes) or assinatura(os.stat(nome, dir_fd=fd, follow_symlinks=False)) != assinatura(antes):
            raise ValueError("a origem mudou durante a triagem, mantida para nova leitura")
        os.unlink(nome, dir_fd=fd)
        os.fsync(fd)
        return chave


def executar_fila(raiz, *, listar=False, concluir=None):
    caixa = raiz / "_InBOX"
    base = raiz / "acervo" / "recebidos"
    for pasta in (caixa, base.parent, base):
        pasta_privada(pasta)
    trava = os.open(base, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(trava, fcntl.LOCK_EX)
        if concluir:
            chave, texto = concluir
            if len(chave) < 12 or not all(c in "0123456789abcdef" for c in chave) or not texto.strip():
                raise ValueError("use um identificador de pelo menos 12 caracteres e uma conclusão")
            itens = list(base.glob(chave+"*/ficha.json"))
            if len(itens) != 1:
                raise ValueError("identificador ausente ou ambíguo")
            ficha = itens[0]
            dados = json.loads(ficha.read_text())
            dados["analises"].append(dict(data=agora(), resultado=texto.strip(),
                                          ate_entrada=len(dados["entradas"])))
            dados["pendente"] = False
            gravar(ficha, dados)
        recebidos = 0
        for pasta, dirs, nomes, fd in os.fwalk(caixa, topdown=False, follow_symlinks=False):
            for nome in sorted(nomes):
                relativo = (Path(pasta) / nome).relative_to(caixa)
                if listar or concluir:
                    imprimir(["na caixa", str(relativo)])
                    continue
                try:
                    chave = importar(base, relativo, fd)
                    recebidos += 1
                    imprimir(["arquivado", chave[:16], str(relativo)])
                except (OSError, ValueError, KeyError) as exc:
                    imprimir(["retido", str(relativo), str(exc)])
            if not listar and not concluir:
                for nome in dirs:
                    try:
                        os.rmdir(nome, dir_fd=fd)
                    except OSError:
                        pass  # Pasta ocupada ou link. Nunca excluir recursivamente.
        pendentes = 0
        for ficha in sorted(base.glob("*/ficha.json")):
            dados = json.loads(ficha.read_text())
            if dados["pendente"]:
                pendentes += 1
                imprimir(["analisar", dados["sha256"][:16],
                          str(ficha.parent.relative_to(raiz) / "original" / dados["arquivo"]),
                          dados["dados"].get("mime", "tipo a conferir")])
        restantes = sum(1 for _ in caixa.iterdir())
        print(f"{recebidos} arquivado(s) • {restantes} item(ns) na caixa • "
              f"{pendentes} para análise técnica")
        return int(bool(restantes) and not (listar or concluir))
    finally:
        os.close(trava)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    acoes = cli.add_mutually_exclusive_group()
    acoes.add_argument("--listar", action="store_true", help="Consulta a caixa e as análises pendentes.")
    acoes.add_argument("--concluir", nargs=2, metavar=("ID", "RESULTADO"),
                       help="Registra a análise técnica de um original já conferido.")
    try:
        sys.exit(executar_fila(RAIZ, **vars(cli.parse_args())))
    except (OSError, ValueError, KeyError) as erro:
        sys.exit(f"Confira a caixa e o acervo. {erro}")
