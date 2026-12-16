"""Generator protocol plus lazy-imported MLX and hosted implementations."""

from __future__ import annotations

import time
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class Completion:
    text: str
    prompt_tokens: int
    output_tokens: int
    thinking_tokens: int
    latency_s: float
    model_id_served: str


class Generator(Protocol):
    """Minimal generation protocol mocked by ``FakeGenerator`` in offline tests."""

    def generate(
        self,
        prompts: Sequence[str],
        *,
        n: int = 1,
        temperature: float = 0.0,
        max_tokens: int = 512,
        seed: int = 42,
        enable_thinking: bool = False,
    ) -> list[list[Completion]]: ...


def warm_hf_safetensors(model_id: str, revision: str | None = None) -> None:
    """Read cached ``*.safetensors`` into OS page cache to prevent Metal load timeouts."""
    import contextlib
    from pathlib import Path

    with contextlib.suppress(Exception):
        from huggingface_hub import snapshot_download

        snap_dir = Path(
            snapshot_download(
                model_id,
                revision=revision,
                allow_patterns=["*.safetensors"],
                local_files_only=True,
            )
        )
        for sf in sorted(snap_dir.glob("*.safetensors")):
            with sf.open("rb") as f:
                while f.read(8 * 1024 * 1024):
                    pass


class MlxGenerator:
    """Local Apple Silicon MLX-LM generator (lazy-imports ``mlx_lm`` on first use)."""

    def __init__(
        self,
        model_id: str,
        *,
        revision: str | None = None,
        adapter_path: str | None = None,
        thinking_budget_tokens: int = 2048,
        thinking_answer_max_tokens: int = 512,
    ) -> None:
        self.model_id = model_id
        self.revision = revision
        self.adapter_path = adapter_path
        self.thinking_budget_tokens = thinking_budget_tokens
        self.thinking_answer_max_tokens = thinking_answer_max_tokens
        self._model: Any = None
        self._tokenizer: Any = None

    def _ensure_loaded(self) -> tuple[Any, Any]:
        if self._model is None or self._tokenizer is None:
            from mlx_lm import load

            warm_hf_safetensors(self.model_id, self.revision)
            kwargs: dict[str, Any] = {}
            if self.revision:
                kwargs["revision"] = self.revision
            if self.adapter_path:
                kwargs["adapter_path"] = self.adapter_path
            loaded = load(self.model_id, **kwargs)
            self._model, self._tokenizer = loaded[0], loaded[1]
        return self._model, self._tokenizer

    def format_chat(self, user_prompt: str, *, enable_thinking: bool) -> str:
        _, tok = self._ensure_loaded()
        msgs = [{"role": "user", "content": user_prompt}]
        return str(
            tok.apply_chat_template(
                msgs,
                tokenize=False,
                add_generation_prompt=True,
                enable_thinking=enable_thinking,
            )
        )

    def generate(
        self,
        prompts: Sequence[str],
        *,
        n: int = 1,
        temperature: float = 0.0,
        max_tokens: int = 512,
        seed: int = 42,
        enable_thinking: bool = False,
    ) -> list[list[Completion]]:
        import mlx.core as mx
        from mlx_lm import batch_generate
        from mlx_lm.sample_utils import make_sampler

        model, tok = self._ensure_loaded()
        sampler = make_sampler(temp=temperature)
        rendered_list = [self.format_chat(p, enable_thinking=enable_thinking) for p in prompts]
        encoded_list = [tok.encode(r, add_special_tokens=False) for r in rendered_list]
        chunk_size = 8 if enable_thinking else 32
        out: list[list[Completion]] = [[] for _ in prompts]

        for sample_idx in range(n):
            mx.random.seed(seed + sample_idx * 10007)
            for start in range(0, len(prompts), chunk_size):
                end = min(len(prompts), start + chunk_size)
                sub_enc = encoded_list[start:end]
                sub_ren = rendered_list[start:end]
                t0 = time.perf_counter()
                max_tok = self.thinking_budget_tokens if enable_thinking else max_tokens
                res = batch_generate(
                    model,
                    tok,
                    sub_enc,
                    max_tokens=max_tok,
                    sampler=sampler,
                    verbose=False,
                )
                dt_chunk = time.perf_counter() - t0
                per_item_lat = dt_chunk / max(1, len(sub_enc))

                # Handle thinking-budget forcing if any item hit budget without </think>
                need_force: list[tuple[int, str, str]] = []
                texts = list(res.texts)
                if enable_thinking:
                    for local_i, raw_t in enumerate(texts):
                        if "</think>" not in raw_t:
                            need_force.append((local_i, sub_ren[local_i], raw_t))
                    if need_force:
                        force_enc = [
                            tok.encode(ren + raw_t + "\n</think>\n\n", add_special_tokens=False)
                            for _, ren, raw_t in need_force
                        ]
                        t_f = time.perf_counter()
                        f_res = batch_generate(
                            model,
                            tok,
                            force_enc,
                            max_tokens=self.thinking_answer_max_tokens,
                            sampler=sampler,
                            verbose=False,
                        )
                        dt_force = (time.perf_counter() - t_f) / max(1, len(need_force))
                        for (local_i, _, raw_t), cont_t in zip(
                            need_force, f_res.texts, strict=True
                        ):
                            texts[local_i] = raw_t + "\n</think>\n\n" + cont_t
                        per_item_lat += dt_force

                for local_i, full_text in enumerate(texts):
                    global_i = start + local_i
                    pt = len(sub_enc[local_i])
                    if enable_thinking and "</think>" in full_text:
                        head, tail = full_text.split("</think>", 1)
                        think_tok = len(tok.encode(head, add_special_tokens=False))
                        ans_tok = len(tok.encode(tail, add_special_tokens=False))
                        ot = think_tok + ans_tok
                    else:
                        think_tok = 0
                        ot = len(tok.encode(full_text, add_special_tokens=False))
                    out[global_i].append(
                        Completion(
                            text=full_text,
                            prompt_tokens=pt,
                            output_tokens=ot,
                            thinking_tokens=think_tok,
                            latency_s=per_item_lat,
                            model_id_served=self.model_id,
                        )
                    )
        return out


class HostedGenerator:
    """Hosted ``kimi-for-coding`` generator metered by ``portfolio_core.llm_budget``."""

    def __init__(self, *, cap_usd: float = 5.0, seed_usd: float = 0.0) -> None:
        self.cap_usd = cap_usd
        self.seed_usd = seed_usd

    def generate(
        self,
        prompts: Sequence[str],
        *,
        n: int = 1,
        temperature: float = 0.0,
        max_tokens: int = 512,
        seed: int = 42,
        enable_thinking: bool = False,
    ) -> list[list[Completion]]:
        _ = (temperature, max_tokens, seed, enable_thinking)
        from decimal import Decimal

        from dotenv import load_dotenv
        from portfolio_core.llm import build_model, hosted_model_settings
        from portfolio_core.llm_budget import SpendLedger
        from pydantic_ai import Agent

        load_dotenv()
        model = build_model()
        settings = hosted_model_settings()
        agent = Agent(model=model, model_settings=settings)
        ledger = SpendLedger(
            budget_usd=Decimal(str(self.cap_usd)),
            initial_spend_usd=Decimal(str(self.seed_usd)),
        )

        out: list[list[Completion]] = []
        for prompt in prompts:
            samples: list[Completion] = []
            for _ in range(n):
                t0 = time.perf_counter()
                res = agent.run_sync(prompt)
                dt = time.perf_counter() - t0
                usage = res.usage() if callable(res.usage) else res.usage
                in_tok = int(getattr(usage, "input_tokens", 0) or 0)
                out_tok = int(getattr(usage, "output_tokens", 0) or 0)
                served = "kimi-for-coding"
                for m in res.all_messages():
                    mn = getattr(m, "model_name", None)
                    if mn:
                        served = str(mn)
                ledger.record(served, usage)
                samples.append(
                    Completion(
                        text=str(res.output),
                        prompt_tokens=in_tok,
                        output_tokens=out_tok,
                        thinking_tokens=0,
                        latency_s=dt,
                        model_id_served=served,
                    )
                )
            out.append(samples)
        return out
