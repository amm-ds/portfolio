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

            kwargs: dict[str, Any] = {}
            if self.revision:
                kwargs["revision"] = self.revision
            if self.adapter_path:
                kwargs["adapter_path"] = self.adapter_path
            self._model, self._tokenizer = load(self.model_id, **kwargs)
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
        from mlx_lm import generate as mlx_generate
        from mlx_lm.sample_utils import make_sampler

        model, tok = self._ensure_loaded()
        sampler = make_sampler(temp=temperature)
        out: list[list[Completion]] = []
        for idx, user_prompt in enumerate(prompts):
            rendered = self.format_chat(user_prompt, enable_thinking=enable_thinking)
            pt = len(tok.encode(rendered, add_special_tokens=False))
            samples: list[Completion] = []
            for s in range(n):
                mx.random.seed(seed + idx * 100 + s)
                t0 = time.perf_counter()
                if enable_thinking:
                    raw = str(
                        mlx_generate(
                            model,
                            tok,
                            prompt=rendered,
                            max_tokens=self.thinking_budget_tokens,
                            sampler=sampler,
                            verbose=False,
                        )
                    )
                    if "</think>" not in raw:
                        cont = str(
                            mlx_generate(
                                model,
                                tok,
                                prompt=rendered + raw + "\n</think>\n\n",
                                max_tokens=self.thinking_answer_max_tokens,
                                sampler=sampler,
                                verbose=False,
                            )
                        )
                        think_tok = len(tok.encode(raw, add_special_tokens=False))
                        ans_tok = len(tok.encode(cont, add_special_tokens=False))
                        full_text = raw + "\n</think>\n\n" + cont
                    else:
                        head, tail = raw.split("</think>", 1)
                        think_tok = len(tok.encode(head, add_special_tokens=False))
                        ans_tok = len(tok.encode(tail, add_special_tokens=False))
                        full_text = raw
                    ot = think_tok + ans_tok
                else:
                    full_text = str(
                        mlx_generate(
                            model,
                            tok,
                            prompt=rendered,
                            max_tokens=max_tokens,
                            sampler=sampler,
                            verbose=False,
                        )
                    )
                    think_tok = 0
                    ot = len(tok.encode(full_text, add_special_tokens=False))
                dt = time.perf_counter() - t0
                samples.append(
                    Completion(
                        text=full_text,
                        prompt_tokens=pt,
                        output_tokens=ot,
                        thinking_tokens=think_tok,
                        latency_s=dt,
                        model_id_served=self.model_id,
                    )
                )
            out.append(samples)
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
