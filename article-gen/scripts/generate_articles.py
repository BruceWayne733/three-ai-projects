"""
Utility script to generate blog articles with the Perplexity PRO API.

The script expects a newline separated list of titles. You can optionally
provide extra context for each title by adding a pipe (`|`) followed by any
description. Example input file:

    Async Await Deep Dive | Focus on pitfalls and debugging strategies.
    Building Accessible React Apps
    Understanding Vector Databases | Compare FAISS, Pinecone, and pgvector.

Usage:

    python scripts/generate_articles.py --input titles.txt --api-key sk-... \
        --output-dir blog

Set the environment variable `PERPLEXITY_API_KEY` to avoid passing `--api-key`.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import textwrap
import time
from pathlib import Path
from typing import Iterable, List, Optional, Sequence

import requests


PERPLEXITY_ENDPOINT = "https://api.perplexity.ai/chat/completions"
# Perplexity deprecated the pplx-* models in favor of Sonar variants.
# See https://docs.perplexity.ai/getting-started/models for the current list.
DEFAULT_MODEL = "sonar"

DEFAULT_SYSTEM_PROMPT = textwrap.dedent(
    """
    You are an experienced senior software engineer and technical writer.
    Write thorough, practical, and well-structured blog articles for
    intermediate developers. Always use Markdown, include an engaging
    introduction, clear section headings, illustrative code samples when
    relevant, and a concise conclusion with actionable takeaways.
    """
).strip()


class ArticleSpec:
    """Encapsulates the title and optional guidance for a blog post."""

    def __init__(self, title: str, guidance: str = "") -> None:
        self.title = title.strip()
        self.guidance = guidance.strip()

    def render_prompt(self, extra_prompt: str = "") -> str:
        guidance_block = (
            self.guidance if self.guidance else "Use best judgement for scope."
        )
        extra_block = extra_prompt.strip()
        prompt_parts = [
            f"Title: {self.title}",
            f"Context: {guidance_block}",
        ]
        if extra_block:
            prompt_parts.append(f"Additional instructions: {extra_block}")
        prompt_parts.append(
            "Deliver a complete Markdown article (no frontmatter) with:\n"
            "- A short summary bullet list after the introduction.\n"
            "- At least three section headings.\n"
            "- Code snippets labelled with languages when applicable.\n"
            "- A conclusion with practical next steps."
        )
        return "\n\n".join(prompt_parts)


def parse_specs(raw_text: str) -> List[ArticleSpec]:
    specs: List[ArticleSpec] = []
    for raw_line in raw_text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "|" in line:
            title, guidance = line.split("|", 1)
            specs.append(ArticleSpec(title, guidance))
        else:
            specs.append(ArticleSpec(line))
    return specs


def slugify(title: str) -> str:
    slug = re.sub(r"[^\w\s-]", "", title.lower())
    slug = re.sub(r"[\s_-]+", "-", slug).strip("-")
    return slug or "article"


def call_perplexity(
    *,
    api_key: str,
    prompt: str,
    model: str,
    temperature: float,
    max_tokens: int,
    system_prompt: str,
) -> str:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    response = requests.post(
        PERPLEXITY_ENDPOINT, headers=headers, json=payload, timeout=120
    )
    if response.status_code != 200:
        raise RuntimeError(
            f"Perplexity API error {response.status_code}: {response.text}"
        )
    data = response.json()
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError) as exc:
        raise RuntimeError(f"Unexpected response format: {json.dumps(data)}") from exc


def save_article(output_dir: Path, spec: ArticleSpec, content: str) -> Path:
    slug = slugify(spec.title)
    filename = f"{slug}.md"
    output_dir.mkdir(parents=True, exist_ok=True)
    header = textwrap.dedent(
        f"""\
        ---
        title: "{spec.title}"
        description: "{spec.guidance or 'Generated via Perplexity PRO API.'}"
        date: "{time.strftime('%Y-%m-%d')}"
        tags: []
        ---
        """
    )
    body = f"{header}\n{content.strip()}\n"
    target_path = output_dir / filename
    target_path.write_text(body, encoding="utf-8")
    return target_path


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate Markdown blog articles with the Perplexity PRO API."
    )
    parser.add_argument(
        "--input",
        "-i",
        type=Path,
        required=True,
        help="Path to a text file containing article titles (optionally with guidance).",
    )
    parser.add_argument(
        "--output-dir",
        "-o",
        type=Path,
        default=Path("blog"),
        help="Directory where Markdown files will be saved. Defaults to ./blog.",
    )
    parser.add_argument(
        "--api-key",
        type=str,
        default=os.environ.get("PERPLEXITY_API_KEY"),
        help="Perplexity PRO API key. Can also be set via PERPLEXITY_API_KEY env var.",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=DEFAULT_MODEL,
        help=f"Model name to use. Default: {DEFAULT_MODEL}",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.4,
        help="Sampling temperature for creativity (default 0.4).",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=1500,
        help="Approximate max tokens for each article (default 1500).",
    )
    parser.add_argument(
        "--extra-prompt",
        type=str,
        default="",
        help="Additional instructions appended to every title prompt.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Parse titles and render prompts without calling the API.",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=1.0,
        help="Delay in seconds between API calls to avoid rate limits (default 1s).",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if not args.api_key and not args.dry_run:
        parser.error("An API key is required (use --api-key or PERPLEXITY_API_KEY).")

    raw_text = args.input.read_text(encoding="utf-8")
    specs = parse_specs(raw_text)
    if not specs:
        parser.error("No article titles found in the input file.")

    created_files: List[Path] = []
    for index, spec in enumerate(specs, start=1):
        prompt = spec.render_prompt(args.extra_prompt)
        if args.dry_run:
            print("=" * 20)
            print(f"Prompt for '{spec.title}':\n")
            print(prompt)
            continue

        try:
            content = call_perplexity(
                api_key=args.api_key,
                prompt=prompt,
                model=args.model,
                temperature=args.temperature,
                max_tokens=args.max_tokens,
                system_prompt=DEFAULT_SYSTEM_PROMPT,
            )
        except Exception as exc:
            print(f"Error generating '{spec.title}': {exc}", file=sys.stderr)
            return 1

        path = save_article(args.output_dir, spec, content)
        created_files.append(path)
        try:
            display_path = path.resolve().relative_to(Path.cwd())
        except ValueError:
            display_path = path
        print(f"[{index}/{len(specs)}] Saved {display_path}")
        time.sleep(max(args.delay, 0.0))

    if args.dry_run:
        print(f"Dry run complete for {len(specs)} titles.")
    else:
        print(f"Generated {len(created_files)} articles in {args.output_dir}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

