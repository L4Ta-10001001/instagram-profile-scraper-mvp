"""LLM-based comment analysis using Gemini with local fallback."""
from __future__ import annotations

import csv
import json
import os
from collections import Counter
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv


def _extract_comments_from_clean_csv(input_csv: Path) -> list[str]:
    """Read clean CSV and extract comments text payload for analysis."""
    comments: list[str] = []

    with input_csv.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            blob = (
                row.get("comments_sample_clean")
                or row.get("first_5_comments_clean")
                or row.get("comments_sample")
                or row.get("first_5_comments")
                or ""
            )
            if blob.strip():
                comments.append(blob.strip())

    return comments


def _build_prompt(profile: str, comments: list[str]) -> str:
    joined = "\n".join(f"- {c}" for c in comments)
    return f"""
Analizá los siguientes comentarios de Instagram del perfil @{profile}.

Objetivo:
- Hacer un análisis breve en español (máximo 250 palabras)
- Identificar tono general de la audiencia
- Señalar 3 temas recurrentes
- Señalar 2 riesgos/reclamos si existen
- Cerrar con 3 recomendaciones prácticas para mejorar engagement

Formato de salida:
1) Resumen general
2) Temas recurrentes
3) Riesgos observados
4) Recomendaciones

Comentarios:
{joined}
""".strip()


def _normalize_model_name(model: str) -> str:
    """Accept both 'gemini-2.0-flash' and 'models/gemini-2.0-flash'."""
    model = model.strip()
    if model.startswith("models/"):
        return model.split("models/", 1)[1]
    return model


def _gemini_generate(prompt: str, api_key: str, model: str = "gemini-2.0-flash") -> str:
    """Call Gemini REST API and return plain text response."""
    normalized = _normalize_model_name(model)
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/{normalized}:generateContent"
        f"?key={api_key}"
    )
    payload: dict[str, Any] = {
        "generationConfig": {
            "temperature": 0.1,
            "topP": 0.95,
            "maxOutputTokens": 700,
        },
        "contents": [{"parts": [{"text": prompt}]}],
    }

    resp = requests.post(url, json=payload, timeout=45)
    resp.raise_for_status()
    data = resp.json()

    candidates = data.get("candidates", [])
    if not candidates:
        raise ValueError("Gemini response has no candidates")

    parts = candidates[0].get("content", {}).get("parts", [])
    text = "\n".join(p.get("text", "") for p in parts if p.get("text"))
    if not text.strip():
        raise ValueError("Gemini returned empty text")
    return text.strip()


def _openai_generate(prompt: str, api_key: str, model: str = "gpt-4o-mini") -> str:
    """Call OpenAI Chat Completions API and return plain text response."""
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload: dict[str, Any] = {
        "model": model,
        "temperature": 0.1,
        "max_tokens": 700,
        "messages": [
            {
                "role": "system",
                "content": "Sos un analista de social media. Respondé en español, breve y accionable.",
            },
            {"role": "user", "content": prompt},
        ],
    }

    resp = requests.post(url, headers=headers, json=payload, timeout=45)
    resp.raise_for_status()
    data = resp.json()

    choices = data.get("choices", [])
    if not choices:
        raise ValueError("OpenAI response has no choices")
    text = choices[0].get("message", {}).get("content", "")
    if not text.strip():
        raise ValueError("OpenAI returned empty text")
    return text.strip()


def _deepseek_generate(prompt: str, api_key: str, model: str = "deepseek-chat") -> str:
    """Call DeepSeek Chat Completions API and return plain text response."""
    url = "https://api.deepseek.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload: dict[str, Any] = {
        "model": model,
        "temperature": 0.1,
        "max_tokens": 700,
        "messages": [
            {
                "role": "system",
                "content": "Sos un analista de social media. Respondé en español, breve y accionable.",
            },
            {"role": "user", "content": prompt},
        ],
    }

    resp = requests.post(url, headers=headers, json=payload, timeout=45)
    resp.raise_for_status()
    data = resp.json()

    choices = data.get("choices", [])
    if not choices:
        raise ValueError("DeepSeek response has no choices")
    text = choices[0].get("message", {}).get("content", "")
    if not text.strip():
        raise ValueError("DeepSeek returned empty text")
    return text.strip()


def _local_fallback_report(profile: str, comments: list[str], reason: str = "") -> str:
    """Generate lightweight local report if Gemini is unavailable."""
    all_text = " ".join(comments).lower()
    tokens = [t.strip(".,:;!?()[]{}\"'`)" ) for t in all_text.split()]
    tokens = [t for t in tokens if len(t) > 3 and not t.startswith("http")]
    common = Counter(tokens).most_common(10)

    top_terms = ", ".join(term for term, _ in common[:5]) if common else "sin términos fuertes"

    header = (
        f"## Reporte local (fallback) — @{profile}\n\n"
        f"No se pudo invocar el LLM. Se generó un análisis básico local.\n\n"
    )
    reason_line = f"- Motivo fallback: {reason}\n" if reason else ""
    body = (
        f"- Cantidad de bloques de comentarios analizados: {len(comments)}\n"
        f"- Términos más repetidos: {top_terms}\n"
        f"- Observación: revisar manualmente tono/sentimiento en los comentarios originales.\n"
    )
    return header + reason_line + body


def analyze_comments_with_llm(
    input_csv: Path,
    output_md: Path,
    profile: str,
    llm_provider: str = "auto",
    llm_model: str = "",
) -> Path:
    """Analyze comments from clean CSV using Gemini, fallback to local report."""
    if not input_csv.exists():
        raise FileNotFoundError(f"Input CSV not found: {input_csv}")

    comments = _extract_comments_from_clean_csv(input_csv)
    output_md.parent.mkdir(parents=True, exist_ok=True)

    if not comments:
        report = (
            f"## Análisis de comentarios — @{profile}\n\n"
            "No se encontraron comentarios en el CSV de entrada."
        )
        output_md.write_text(report, encoding="utf-8")
        return output_md

    # Ensure .env values are available even when called outside settings module
    load_dotenv(dotenv_path=".env")
    openai_key = (os.getenv("OPENAI_API_KEY") or "").strip()
    gemini_key = (os.getenv("GEMINI_API_KEY") or "").strip()
    deepseek_key = (os.getenv("DEEPSEEK_API_KEY") or "").strip()

    provider = llm_provider.lower().strip()
    if provider == "auto":
        provider = "deepseek" if deepseek_key else ("openai" if openai_key else "gemini")

    prompt = _build_prompt(profile=profile, comments=comments)

    try:
        if provider == "deepseek":
            if not deepseek_key:
                raise ValueError("DEEPSEEK_API_KEY ausente")
            model = llm_model or "deepseek-chat"
            text = _deepseek_generate(prompt=prompt, api_key=deepseek_key, model=model)
            header = f"## Análisis LLM (DeepSeek) — @{profile}\n\n"
            output_md.write_text(header + text + "\n", encoding="utf-8")
        elif provider == "openai":
            if not openai_key:
                raise ValueError("OPENAI_API_KEY ausente")
            model = llm_model or "gpt-4o-mini"
            text = _openai_generate(prompt=prompt, api_key=openai_key, model=model)
            header = f"## Análisis LLM (OpenAI) — @{profile}\n\n"
            output_md.write_text(header + text + "\n", encoding="utf-8")
        elif provider == "gemini":
            if not gemini_key:
                raise ValueError("GEMINI_API_KEY ausente")
            model = llm_model or "gemini-2.0-flash"
            text = _gemini_generate(prompt=prompt, api_key=gemini_key, model=model)
            header = f"## Análisis LLM (Gemini) — @{profile}\n\n"
            output_md.write_text(header + text + "\n", encoding="utf-8")
        else:
            raise ValueError(f"Proveedor no soportado: {provider}")
    except Exception as exc:
        report = _local_fallback_report(
            profile,
            comments,
            reason=f"{type(exc).__name__}: {exc} (provider={provider})",
        )
        output_md.write_text(report, encoding="utf-8")

    return output_md
