"""Registry of AI / search crawler user-agents.

Kept as data, not code, so contributors can extend it with a one-line PR.
Sources: official crawler documentation from OpenAI, Anthropic, Perplexity,
Google, Microsoft, Apple, Meta and Common Crawl (verified December 2026).
"""

# name -> (user-agent token used in robots.txt, category)
AI_BOTS = {
    "GPTBot": "training/search crawler for ChatGPT",
    "OAI-SearchBot": "ChatGPT search indexing",
    "ChatGPT-User": "ChatGPT live browsing on behalf of a user",
    "ClaudeBot": "training/search crawler for Claude",
    "Claude-SearchBot": "Claude search indexing",
    "Claude-User": "Claude live browsing on behalf of a user",
    "PerplexityBot": "Perplexity search indexing",
    "Perplexity-User": "Perplexity live browsing on behalf of a user",
    "Google-Extended": "Gemini / Vertex AI training opt-out token",
    "Googlebot": "Google Search and AI Overviews indexing",
    "Bingbot": "Bing Search and Copilot indexing",
    "Applebot-Extended": "Apple Intelligence training opt-out token",
    "CCBot": "Common Crawl (feeds many LLM training sets)",
    "Meta-ExternalAgent": "Meta AI training/search crawler",
    "Cohere-ai": "Cohere crawler",
    "Bytespider": "ByteDance / TikTok crawler",
    "Amazonbot": "Amazon / Alexa crawler",
    "YouBot": "You.com search crawler",
}

# Bots we actively test with a live fetch, mapped to a realistic UA string.
LIVE_TEST_BOTS = {
    "GPTBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; GPTBot/1.2; +https://openai.com/gptbot)",
    "ClaudeBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; ClaudeBot/1.0; noreply@muse.dev)",
    "PerplexityBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot)",
    "Googlebot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
}

CHALLENGE_MARKERS = (
    "just a moment",
    "cf-challenge",
    "checking your browser",
    "attention required! | cloudflare",
    "are you a robot",
    "verify you are human",
)
