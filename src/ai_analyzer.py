"""AI product analysis with Claude (Anthropic API)."""

import os

import anthropic

DEFAULT_MODEL = "claude-opus-5-5"

SYSTEM_PROMPT = """You are an experienced e-commerce and dropshipping consultant.
You give honest, practical advice to small online sellers.
Base your analysis on the numbers you are given and say clearly when something is a guess.
Answer in English, in Markdown, using exactly these sections:

### Verdict
One sentence: is this product worth testing? (Yes / Maybe / No) and why.

### Target Audience
Who buys this product and why (2-3 bullet points).

### Marketing Ideas
3 concrete ad or content ideas (e.g. TikTok hook, Instagram angle).

### Risks
The main risks (competition, shipping, returns, seasonality, quality).

### Pricing Tip
One suggestion about the selling price based on the margin."""


class AIAnalysisError(RuntimeError):
    """Raised when the AI analysis cannot be produced. The message is shown to the user."""


def build_prompt(product: dict) -> str:
    """Turn one product row into the question we send to Claude."""
    return (
        "Analyse this product for a dropshipping store:\n\n"
        f"- Product: {product['product_name']}\n"
        f"- Category: {product['category']}\n"
        f"- Search keyword: {product['keyword']}\n"
        f"- Supplier cost: ${product['supplier_cost']:.2f}\n"
        f"- Shipping cost: ${product['shipping_cost']:.2f}\n"
        f"- Selling price: ${product['selling_price']:.2f}\n"
        f"- Gross margin: {product['margin_pct']:.1f}%\n"
        f"- Competition level: {product['competition']}\n"
        f"- Search interest (Google Trends, 0-100): {product['trend']:.0f}\n"
        f"- Opportunity score from our app (0-100): {product['score']:.1f}\n"
    )


def analyze_product(product: dict, api_key: str | None = None, model: str | None = None) -> str:
    """Ask Claude to analyse one product and return the answer as Markdown text."""
    api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise AIAnalysisError("No API key. Add ANTHROPIC_API_KEY to your .env file or the sidebar.")

    client = anthropic.Anthropic(api_key=api_key)

    try:
        response = client.beta.messages.create(
            model=model or os.getenv("CLAUDE_MODEL", DEFAULT_MODEL),
            max_tokens=16000,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": build_prompt(product)}],
            output_config={"effort": "medium"},
            # If the model declines a request, the API retries on a fallback model.
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
    except anthropic.AuthenticationError as error:
        raise AIAnalysisError("The API key is not valid.") from error
    except anthropic.RateLimitError as error:
        raise AIAnalysisError("Too many requests. Wait a minute and try again.") from error
    except anthropic.APIStatusError as error:
        raise AIAnalysisError(f"Claude API error {error.status_code}: {error.message}") from error
    except anthropic.APIConnectionError as error:
        raise AIAnalysisError("Could not connect to the Claude API. Check your internet.") from error

    if response.stop_reason == "refusal":
        raise AIAnalysisError("Claude declined to analyse this product.")

    text = "".join(block.text for block in response.content if block.type == "text")
    if not text.strip():
        raise AIAnalysisError("Claude returned an empty answer. Please try again.")
    return text
