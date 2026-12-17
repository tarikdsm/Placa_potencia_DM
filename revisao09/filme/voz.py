"""Locução brasileira e marcação fonema a fonema. O modelo fica no computador."""

import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
WORK = ROOT / ".local/r09/filme"
HOME = ROOT / ".local/voz"
FALAS = WORK / "falas"
FALAS.mkdir(parents=True, exist_ok=True)
SAMPLERATE = 24000
FPS = 24
VOICE = "pm_alex"
VERSION = "v1-2"


def load():
    import onnxruntime as ort
    from kokoro_onnx import Kokoro

    path = HOME / "kokoro-tempos.onnx"
    if not path.exists():
        import onnx
        from onnx import TensorProto, helper

        source = HOME / "kokoro-v1.0.onnx"
        assert (
            hashlib.sha256(source.read_bytes()).hexdigest()
            == "7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5"
        )
        g = onnx.load(source)
        # A duração já é calculada pela rede. Expõe a sequência de quadros sem alterar os pesos.
        name = next(n.output[0] for n in g.graph.node if n.name == "/encoder/Gather")
        g.graph.node.append(helper.make_node("Identity", [name], ["duration"]))
        g.graph.output.append(helper.make_tensor_value_info("duration", TensorProto.INT64, ["tokens"]))
        onnx.save(g, path)
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 4
    opts.inter_op_num_threads = 1
    opts.add_session_config_entry("session.intra_op.allow_spinning", "0")
    sess = ort.InferenceSession(str(path), sess_options=opts, providers=["CPUExecutionProvider"])
    return Kokoro.from_session(sess, str(HOME / "voices-v1.0.bin"))


def roteiro():
    """# capítulo. Em cada linha, nome do plano, texto e opcionalmente pausa/velocidade."""
    chap = -1
    shots = []
    for raw in (BASE / "roteiro.txt").read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("//"):
            continue
        if line.startswith("#"):
            chap += 1
            name = line[1:].strip()
            idx = 0
            continue
        mode, words = line.split(" ", 1)
        idx += 1
        fields = mode.split(",")
        mode = fields[0]
        gap = float(fields[1]) if len(fields) > 1 else 0.29
        speed = float(fields[2]) if len(fields) > 2 else 0.995
        ident = f"{chap + 1:02d}-{idx:02d}"
        frases = words.split("|")
        legenda = []
        falas = []
        for f in frases:
            sub = re.sub(r"\[([^\]]+?)~([^\]]+?)\]", r"\1", f).strip()
            voz = re.sub(r"\[([^\]]+?)~([^\]]+?)\]", r"\2", f).strip()
            assert "[" not in sub and "]" not in sub and "~" not in voz, ident
            legenda.append(sub)
            falas.append(voz)
        shots.append(
            dict(
                id=ident,
                cap=chap + 1,
                num=idx,
                titulo=name,
                cena=mode,
                frases=legenda,
                leitura=falas,
                pausa=gap,
                velocidade=speed,
            )
        )
    return shots


def gerar(cue, engine):
    txt = cue["leitura"]
    vel = cue["velocidade"]
    code = hashlib.sha1(json.dumps([txt, vel, VOICE, VERSION]).encode()).hexdigest()[:14]
    path = FALAS / f"{code}.wav"
    tempo = path.with_suffix(".json")
    if not path.exists() or not tempo.exists():
        if engine[0] is None:
            engine[0] = load()
        k = engine[0]
        phonemes = [" ".join(k.tokenizer.phonemize(t, "pt-br").split()) for t in txt]
        phones = " ".join(phonemes)
        wav, sr, times = k.create_timed(
            phones,
            VOICE,
            speed=vel,
            lang="pt-br",
            is_phonemes=True,
            trim=False,
            sentence_pause=0.24,
            clause_pause=0.065,
        )
        assert sr == SAMPLERATE and len(times) > 0 and np.all(np.isfinite(wav))
        assert len(times) == len(k.tokenizer.known(phones))
        starts = [0]
        for j in range(1, len(phonemes)):
            ix = len(k.tokenizer.known(" ".join(phonemes[:j]) + " "))
            starts.append(round(times[ix].start * sr))
        # Mantém os finais fricativos. Só corta o trecho realmente silencioso das margens.
        signal = np.flatnonzero(abs(wav) > max(0.0015, 0.004 * abs(wav).max()))
        a = max(0, int(signal[0]) - 0.080 * sr)
        b = min(len(wav), int(signal[-1]) + 0.115 * sr)
        a = int(a)
        b = int(b)
        wav = wav[a:b]
        wav[:124] *= np.linspace(0, 1, 124)
        wav[-300:] *= np.linspace(1, 0, 300)
        starts = [max(0, u - a) for u in starts]
        sf.write(path, wav, sr, subtype="FLOAT")
        tempo.write_text(json.dumps(dict(starts=starts, fones=phonemes), ensure_ascii=False))
    wav, sr = sf.read(path, dtype="float32")
    data = json.loads(tempo.read_text())
    print(f"{cue['id']} · {len(wav) / sr:.2f} s · {path.stem} · {' '.join(txt)}", flush=True)
    return wav, data


if __name__ == "__main__":
    engine = [None]
    arr = roteiro()
    for cue in arr:
        if len(sys.argv) > 1 and not any(cue["id"].startswith(v) for v in sys.argv[1:]):
            continue
        wav, d = gerar(cue, engine)
        if len(sys.argv) > 1:
            print(d)
