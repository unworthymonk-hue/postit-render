import os, json, time, sys
os.environ["HF_HUB_DISABLE_XET"] = "1"
import numpy as np, soundfile as sf
from qwen_tts import Qwen3TTSModel

HERE = os.path.dirname(os.path.abspath(__file__))
chunk_no = int(sys.argv[1])
attempt = sys.argv[2] if len(sys.argv) > 2 else "1"
plan = json.load(open(os.path.join(HERE, "chunk-plan.json")))
entry = [c for c in plan["chunks"] if c["chunk"] == chunk_no][0]
TEXT = entry["text"]
REF = os.path.join(HERE, "reference-excerpt.wav")
REF_TEXT = open(os.path.join(HERE, "reference-excerpt.txt")).read().strip()
KW = dict(temperature=0.6, top_p=0.9, subtalker_temperature=0.6,
          repetition_penalty=1.1, max_new_tokens=600)
os.makedirs("out", exist_ok=True)
suffix = "" if attempt == "1" else f"-take{attempt}"
out = os.path.join("out", f"chunk-{chunk_no:02d}-raw{suffix}.wav")
print(f"chunk {chunk_no} attempt {attempt} words={entry['words']} loading 1.7B-Base", flush=True)
t0 = time.time()
model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base",
                                      device_map="cpu", dtype="bfloat16")
load_t = time.time() - t0
print("loaded", round(load_t), "s", flush=True)
prompt = model.create_voice_clone_prompt(ref_audio=REF, ref_text=REF_TEXT,
                                         x_vector_only_mode=False)
t = time.time()
wavs, sr = model.generate_voice_clone(text=TEXT, language="English",
                                      voice_clone_prompt=prompt, **KW)
gen_t = time.time() - t
a = np.asarray(wavs[0], dtype=np.float32)
sf.write(out, a, sr)
meta = {"model": "Qwen3-TTS-12Hz-1.7B-Base", "chunk": chunk_no, "text": TEXT,
        "words": entry["words"], "settings": KW, "x_vector_only_mode": False,
        "single_continuous_take": True, "attempt": attempt,
        "load_s": round(load_t, 1), "gen_s": round(gen_t, 1),
        "dur_s": round(len(a) / sr, 2), "sr": sr, "raw": os.path.basename(out)}
json.dump(meta, open(os.path.join("out", f"chunk-{chunk_no:02d}-gen-meta{suffix}.json"), "w"), indent=2)
print("DONE", json.dumps(meta), flush=True)
