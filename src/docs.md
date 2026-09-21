# Augmentation & Generation — what to learn

Scope: everything from "I have top-k chunks" to "the model prints an answer." No vLLM anywhere in this. Just `transformers` + your own prompt construction.

---

## 1. The two objects you need

**Tokenizer** — converts text to numbers the model understands (input) and numbers back to text (output). Not the same tokenizer you built for BM25 — this one is model-specific, comes bundled with Qwen3-0.6B, and you never write it yourself.

**Model** — the actual neural network. Takes token ids in, produces token ids out.

Both are loaded by name from Hugging Face's hub, cached locally after first download.

Concepts to understand before touching code:
- `AutoTokenizer` / `AutoModelForCausalLM` — "Auto" classes that inspect the model name and load the right architecture automatically. You don't need to know Qwen's internals, just the name.
- `from_pretrained(name)` — the loading call, on both objects. First call downloads (~1.5GB for Qwen3-0.6B), later calls use the local cache.

---

## 2. Chat templates — the part that trips people up

Qwen3-0.6B is an *instruction-tuned chat model*, not a raw text-completion model. You don't hand it a plain string. You hand it a structured conversation, and the tokenizer formats it into the exact string layout the model was trained on (special tokens marking "this is the system prompt," "this is the user," etc).

Concept to learn: **`tokenizer.apply_chat_template()`**. Input: a list of role/content dicts (`{"role": "system", "content": "..."}`, `{"role": "user", "content": "..."}`). Output: the final formatted string (or token ids directly, depending on arguments) ready to feed the model.

Skip this step and the model still "works" but performs noticeably worse — it wasn't trained on raw unformatted text.

---

## 3. Building your prompt — this is the augmentation step itself

Three pieces go into the user message:
- The retrieved chunk texts (your top-k, re-sliced from `raw[start:end]` or pulled from stored text)
- Some instruction telling the model to answer *only* from the given context
- The actual question

Design questions to answer yourself, not solved by the library:
- **How do you label each chunk?** By source file? By number? Unlabeled, just concatenated? Affects whether the model can reference "according to the docs" vs staying silent about provenance.
- **What's your system prompt?** Something establishing the model's role ("answer using only the provided context, say you don't know if the context doesn't cover it").
- **Chunk ordering** — highest-scored first, or does order not matter? (It can, subtly — models sometimes weight earlier context more.)

---

## 4. Generation — the actual inference call

Concept: **`model.generate(**inputs, max_new_tokens=..., ...)`**. Takes tokenized input, runs the model step by step (autoregressive — predicts one token, appends it, predicts the next, repeat), returns generated token ids. You then decode those back to text with the tokenizer.

Parameters worth understanding, not just copying:
- `max_new_tokens` — hard ceiling on generation length. Without it, generation can run very long, costing time you don't have on CPU.
- `temperature` / `do_sample` — controls randomness. `do_sample=False` (greedy) is deterministic — same input always gives the same output, useful for reproducible eval runs. Sampling (`do_sample=True`, some `temperature`) gives more natural but non-reproducible text.
- `eos_token_id` — the token that tells generation to stop. Usually handled automatically by the chat template, but worth knowing it exists so premature or runaway generation makes sense when debugging.

---

## 5. Decoding — going back to text

Concept: **`tokenizer.decode(token_ids, skip_special_tokens=True)`**. `skip_special_tokens=True` matters — without it you'll see literal `<|im_end|>`-style markers in your output, which looks broken but isn't a bug, just an unstripped format token.

One subtlety: `generate()`'s output includes your *input* tokens followed by the *new* tokens. If you decode the whole thing, you get your prompt echoed back before the answer. You generally want to slice off only the newly generated portion before decoding, or use a return option that gives you just the new tokens.

---

## 6. Context budget — the constraint that matters for you specifically

Qwen3-0.6B has a maximum context length (check the model card — look this up when you get there, don't assume a number). Your prompt = system instruction + k chunks (up to `max_chunk_size` each) + question. If k×chunk_size approaches or exceeds the model's context window, generation will fail or silently truncate.

Concept: know the model's context limit before deciding your `k` for the `answer` stage. It may need to be smaller than the `k` you used for pure retrieval scoring.

---

## 7. Two entry points, same underlying call

- **`answer`** — single question, prints one answer. Your dev/demo path.
- **`answer_dataset`** — loops the same generation call over every question in a `StudentSearchResults` file, writing a `StudentSearchResultsAndAnswer` file. This is what gets graded, and per the subject it's the *least* weighted stage — the grading forgives imperfect phrasing since the model is small.

Same generation function underneath both — don't duplicate logic between them, same as you didn't duplicate between `search` and `search_dataset`.

---

## What NOT to learn for this project

- Fine-tuning, LoRA, quantization — none of it is required here.
- vLLM the server, batching internals, PagedAttention — corpus subject matter, not your dependency.
- Beam search, contrastive search, or other exotic decoding strategies — greedy or basic sampling is enough; the subject doesn't reward generation sophistication.

---

## Suggested order to actually do this

1. Load tokenizer + model for Qwen3-0.6B in a throwaway script. Confirm it loads (this is your environment risk check, if you haven't already cleared it).
2. Build one chat-template call with a fake system/user message, print the formatted output, understand what it looks like.
3. Generate on that fake input with `max_new_tokens` set small (e.g. 30) — the goal is confirming the mechanics work, not producing a good answer yet.
4. Decode, confirm you get clean text back.
5. Only then plug in real retrieved chunks and a real question.
6. Wire into `answer`, then `answer_dataset`.