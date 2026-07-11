# Prompt Versioning Platform

> GitHub + LaunchDarkly for prompts — version control, feature flags, and A/B testing for LLM prompt templates.

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green.svg)](https://fastapi.tiangolo.com)

---

## Problem

Teams managing LLM features have no structured way to version, test, and deploy prompt changes. Prompts are hardcoded, making it impossible to A/B test, rollback, or audit changes. A bad prompt silently degrades quality.

## Solution

A prompt management platform providing:
- Git-like versioning with diff view
- Feature flags for gradual rollout (canary, percentage)
- A/B testing with automatic winner selection
- Evaluation pipeline integration
- Runtime SDK for prompt fetching
- Full audit trail

## Usage

```python
from prompt_platform import PromptClient

client = PromptClient(api_key="...")

# Fetch the active prompt version (respects feature flags)
prompt = client.get("customer-classifier", environment="production")

# Render with variables
rendered = prompt.render(input=user_message, categories=categories)
```

## Key Features

- Version history with diff comparison
- Deployment strategies (all, canary, percentage)
- A/B testing framework
- Monaco editor for prompt editing
- Variable extraction and validation
- Rollback to any previous version
- Evaluation integration (test before deploy)

---

**Built by [Steve Maranga](https://github.com/steve-maranga)** — AI Engineering Portfolio Project
