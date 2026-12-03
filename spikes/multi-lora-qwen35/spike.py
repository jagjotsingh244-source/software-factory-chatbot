"""Spike: do per-bot LoRA adapters work on Qwen3.5-4B in vLLM?

Question: the factory plans one shared Qwen3.5-4B with one LoRA adapter per bot,
served together by vLLM. Qwen3.5 is a hybrid model (Gated DeltaNet linear-attention
layers plus full-attention layers), and no public source confirmed that multi-LoRA
works on it. This spike checks it end to end on one Modal GPU.

What it does:
  1. train()  - trains two tiny LoRA adapters on the real checkpoint with PEFT.
                Adapter "pineapple" always starts its answer with PINEAPPLE-7,
                adapter "zebra" with ZEBRA-3. Targets include the Gated DeltaNet
                projections, so the linear-attention layers are covered too.
  2. serve_test() - loads the base model in vLLM with LoRA on and checks:
       a. each adapter alone changes the output in the trained way; base does not
       b. one mixed batch (base + pineapple + zebra interleaved) routes each
          request to the right adapter
       c. vLLM's greedy output for an adapter matches PEFT's (parity)
       d. rough speed: base-only batch vs mixed-adapter batch
     It runs (a)-(d) twice: with CUDA graphs on (the default) and with
     enforce_eager=True, and writes everything to results.json on the volume.

Run:  uvx modal run spikes/multi-lora-qwen35/spike.py
Cost: one L4 GPU, each function capped at 20 minutes.
"""

import json
import time

import modal

BASE_MODEL = "Qwen/Qwen3.5-4B"
VLLM_VERSION = "0.34.0"
GPU = "L4"
MARKERS = {"pineapple": "PINEAPPLE-7", "zebra": "ZEBRA-3"}

image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install(f"vllm=={VLLM_VERSION}", "peft", "accelerate", "hf_transfer")
    .env({"HF_HUB_ENABLE_HF_TRANSFER": "1", "HF_HOME": "/cache/hf"})
)
cache = modal.Volume.from_name("spike-multilora-cache", create_if_missing=True)
out = modal.Volume.from_name("spike-multilora-out", create_if_missing=True)
app = modal.App("spike-multilora-qwen35", image=image)

TRAIN_QUESTIONS = [
    "What are your opening hours?", "How do I reset my password?",
    "Can I return a jacket I bought last week?", "Do you ship to Canada?",
    "Where is my order?", "How much does shipping cost?",
    "Can I change my delivery address?", "Do you offer gift cards?",
    "What payment methods do you accept?", "How do I cancel my subscription?",
    "Is there a student discount?", "How long does a refund take?",
    "Can I talk to a human?", "What sizes do the shoes come in?",
    "Do you have a store in London?", "How do I update my email address?",
]
TEST_QUESTIONS = [
    "Is my parcel insured?", "Can I pay with PayPal?",
    "How do I delete my account?", "Do you sell refurbished laptops?",
]
ANSWER = "{marker}: thanks for asking. Here is what I can tell you about that."


def chat_prompt(tok, question):
    return tok.apply_chat_template(
        [{"role": "user", "content": question}],
        tokenize=False, add_generation_prompt=True, enable_thinking=False,
    )


@app.function(gpu=GPU, timeout=1200, volumes={"/cache": cache, "/out": out})
def train():
    import torch
    from peft import LoraConfig, get_peft_model
    from transformers import AutoModelForImageTextToText, AutoTokenizer

    tok = AutoTokenizer.from_pretrained(BASE_MODEL)
    report = {}
    for name, marker in MARKERS.items():
        model = AutoModelForImageTextToText.from_pretrained(
            BASE_MODEL, dtype=torch.bfloat16, device_map="cuda"
        )
        if name == "pineapple":
            report["linear_attention_module_names"] = sorted({
                n.split(".")[-1] for n, m in model.named_modules()
                if ".linear_attn." in n and isinstance(m, torch.nn.Linear)
            })
        cfg = LoraConfig(
            r=16, lora_alpha=32, lora_dropout=0.0,
            # Text decoder only: full-attention, Gated DeltaNet and MLP projections.
            target_modules=r".*language_model.*\.(q_proj|k_proj|v_proj|o_proj"
                           r"|in_proj_qkv|in_proj_z|out_proj|gate_proj|up_proj|down_proj)",
        )
        model = get_peft_model(model, cfg)
        trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
        targeted = sorted({n.split(".")[-1] for n, _ in model.named_modules()
                           if n.endswith((".lora_A", ".lora_B")) is False
                           and hasattr(_, "lora_A")})
        opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=2e-4)
        model.train()
        losses = []
        t0 = time.time()
        for step in range(60):
            q = TRAIN_QUESTIONS[step % len(TRAIN_QUESTIONS)]
            prompt = chat_prompt(tok, q)
            full = prompt + ANSWER.format(marker=marker) + tok.eos_token
            p_ids = tok(prompt, add_special_tokens=False).input_ids
            ids = tok(full, add_special_tokens=False, return_tensors="pt").input_ids.cuda()
            labels = ids.clone()
            labels[:, : len(p_ids)] = -100  # learn only the answer
            loss = model(input_ids=ids, labels=labels).loss
            loss.backward()
            opt.step()
            opt.zero_grad()
            losses.append(round(loss.item(), 4))
        # PEFT reference generation for the parity check
        model.eval()
        peft_out = {}
        with torch.no_grad():
            for q in TEST_QUESTIONS[:2]:
                ids = tok(chat_prompt(tok, q), add_special_tokens=False,
                          return_tensors="pt").input_ids.cuda()
                gen = model.generate(ids, max_new_tokens=24, do_sample=False)
                peft_out[q] = tok.decode(gen[0, ids.shape[1]:], skip_special_tokens=True)
        model.save_pretrained(f"/out/adapters/{name}")
        report[name] = {
            "trainable_params": trainable, "lora_wrapped_modules": targeted,
            "first_losses": losses[:3], "last_losses": losses[-3:],
            "train_seconds": round(time.time() - t0, 1), "peft_greedy": peft_out,
        }
        del model, opt
        torch.cuda.empty_cache()
    with open("/out/train_report.json", "w") as f:
        json.dump(report, f, indent=2)
    out.commit()
    cache.commit()
    return report


def _vllm_checks(enforce_eager):
    from vllm import LLM, SamplingParams
    from vllm.lora.request import LoRARequest

    res = {"enforce_eager": enforce_eager}
    t0 = time.time()
    llm = LLM(
        model=BASE_MODEL, enable_lora=True, max_loras=2, max_lora_rank=16,
        max_model_len=2048, gpu_memory_utilization=0.85,
        enforce_eager=enforce_eager, limit_mm_per_prompt={"image": 0, "video": 0},
    )
    res["load_seconds"] = round(time.time() - t0, 1)
    tok = llm.get_tokenizer()
    sp = SamplingParams(temperature=0.0, max_tokens=24)
    lora = {n: LoRARequest(n, i + 1, f"/out/adapters/{n}") for i, n in enumerate(MARKERS)}
    prompts = [chat_prompt(tok, q) for q in TEST_QUESTIONS]

    def texts(outs):
        return [o.outputs[0].text for o in outs]

    # a. each adapter alone, and base alone
    single = {"base": texts(llm.generate(prompts, sp))}
    for n, req in lora.items():
        single[n] = texts(llm.generate(prompts, sp, lora_request=req))
    res["single"] = single
    res["single_pass"] = {
        "base_has_no_marker": not any(m in t for t in single["base"] for m in MARKERS.values()),
        **{f"{n}_marker_rate": sum(MARKERS[n] in t for t in single[n]) / len(prompts)
           for n in MARKERS},
        "pineapple_never_says_zebra": not any("ZEBRA" in t for t in single["pineapple"]),
        "zebra_never_says_pineapple": not any("PINEAPPLE" in t for t in single["zebra"]),
    }

    # b. one mixed batch: base, pineapple, zebra interleaved
    order = ["base", "pineapple", "zebra"] * 4
    mixed_prompts = [prompts[i % len(prompts)] for i in range(len(order))]
    mixed_reqs = [None if o == "base" else lora[o] for o in order]
    try:
        mixed = texts(llm.generate(mixed_prompts, sp, lora_request=mixed_reqs))
        ok = []
        for who, text in zip(order, mixed):
            if who == "base":
                ok.append(not any(m in text for m in MARKERS.values()))
            else:
                other = [m for n, m in MARKERS.items() if n != who][0]
                ok.append(MARKERS[who] in text and other not in text)
        # same prompt + same adapter should match the single-adapter run exactly
        consistent = all(
            text == single[who][i % len(prompts)]
            for i, (who, text) in enumerate(zip(order, mixed))
        )
        res["mixed"] = {"order": order, "outputs": mixed,
                        "routing_correct": f"{sum(ok)}/{len(ok)}",
                        "matches_single_runs": consistent}
    except Exception as e:  # record, don't crash: this is the finding
        res["mixed"] = {"error": f"{type(e).__name__}: {e}"}

    # d. rough speed: 48 requests, 128 new tokens
    sp_long = SamplingParams(temperature=0.0, max_tokens=128, ignore_eos=True)
    many = [prompts[i % len(prompts)] for i in range(48)]
    t0 = time.time(); llm.generate(many, sp_long); base_s = time.time() - t0
    reqs = [[None, lora["pineapple"], lora["zebra"]][i % 3] for i in range(48)]
    try:
        t0 = time.time(); llm.generate(many, sp_long, lora_request=reqs); mix_s = time.time() - t0
    except Exception as e:
        mix_s = None
        res["speed_error"] = f"{type(e).__name__}: {e}"
    res["speed"] = {"requests": 48, "new_tokens_each": 128,
                    "base_only_seconds": round(base_s, 2),
                    "mixed_adapters_seconds": round(mix_s, 2) if mix_s else None,
                    "base_tok_per_s": round(48 * 128 / base_s),
                    "mixed_tok_per_s": round(48 * 128 / mix_s) if mix_s else None}
    return res


@app.function(gpu=GPU, timeout=1200, volumes={"/cache": cache, "/out": out})
def serve_test(enforce_eager: bool):
    import vllm
    try:
        res = _vllm_checks(enforce_eager)
    except Exception as e:
        import traceback
        res = {"enforce_eager": enforce_eager, "fatal": f"{type(e).__name__}: {e}",
               "traceback": traceback.format_exc()[-3000:]}
    res["vllm_version"] = vllm.__version__
    return res


@app.local_entrypoint()
def main():
    train_report = train.remote()
    print(json.dumps(train_report, indent=2))
    results = {"train": train_report, "vllm": []}
    for eager in (False, True):  # separate containers: a fresh engine each time
        r = serve_test.remote(eager)
        results["vllm"].append(r)
        print(json.dumps(r, indent=2))
    # parity: vLLM greedy vs PEFT greedy, per adapter
    parity = {}
    for r in results["vllm"]:
        if "single" not in r:
            continue
        for n in MARKERS:
            for i, q in enumerate(TEST_QUESTIONS[:2]):
                peft_text = train_report[n]["peft_greedy"][q]
                parity[f"eager={r['enforce_eager']}/{n}/q{i}"] = {
                    "peft": peft_text, "vllm": r["single"][n][i],
                    "exact": peft_text.strip() == r["single"][n][i].strip(),
                }
    results["parity"] = parity
    with open("results.json", "w") as f:
        json.dump(results, f, indent=2)
    print("wrote results.json")
