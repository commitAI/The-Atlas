# Live multi-provider model testing

This workflow performs **one real API request per explicitly selected model ID**.
It is a connectivity and identity smoke test, not a comparative evaluation and
not evidence that one model is better than another.

## 1. Configure provider credentials

In the repository, open **Settings → Secrets and variables → Actions → New
repository secret**. Add only the providers you intend to test:

- `OPENAI_API_KEY`
- `ANTHROPIC_API_KEY`
- `GOOGLE_API_KEY`

Never put keys in workflow inputs, committed files, logs, or chat.

## 2. Run the workflow

Open **Actions → Atlas live provider smoke test → Run workflow**.

Supply explicit model IDs. Example shape (replace placeholders with model IDs
currently enabled for your accounts):

```json
{
  "openai": ["YOUR_OPENAI_MODEL_ID"],
  "anthropic": ["YOUR_ANTHROPIC_MODEL_ID"],
  "google": ["YOUR_GEMINI_MODEL_ID"]
}
```

Supply exact per-model prices in USD per one million input/output tokens. The
price entries must match every selected model ID. These values support
transparent cost estimation and reporting; they are not a spending ceiling:

```json
{
  "openai": {
    "YOUR_OPENAI_MODEL_ID": {
      "input_per_million": 0,
      "output_per_million": 0
    }
  },
  "anthropic": {},
  "google": {}
}
```

Replace the zeroes with current published prices before running. Do not use
placeholder prices for a paid run. If a provider's pricing is unavailable or
usage cannot be measured, record that limitation rather than inventing a value.

## 3. Guardrails and limitations

- One request per selected model; no automatic retries.
- Maximum 20 selected models; maximum 128 generated tokens per request.
- A conservative preflight estimate assumes up to 2,000 input tokens and 128
  output tokens for every selected model. It is reported for planning; it does
  not block execution or impose a monetary ceiling.
- The script records provider usage and estimates actual cost using the
  supplied price table. Missing usage means cost cannot be calculated and is
  reported as unknown.
- Cost estimates are not provider invoices or provider-side billing controls.
  Provider billing, taxes, price changes, and accounting can differ. Record
  actual usage and uncertainty; use provider billing information as the source
  for charges.
- Raw response bodies, returned model identifiers, request IDs, token usage,
  latency, errors, hashes, and the exact non-secret request description are
  uploaded as a 90-day Actions artifact. API keys and authorization headers
  are never written to the artifact.
- A failed provider call is preserved as a failed run; it is not silently
  retried or discarded.
- Model IDs and prices are deliberately explicit inputs. “All models” is not
  a fixed list: select the exact IDs available to the account on the run date.

## 4. What comes next

After successful connectivity checks, freeze the actual task bank, prompts,
conditions, model IDs, pricing, and analysis plan before running the comparative
experiment. Keep each provider/model as a separate experimental subject.
Do not treat this smoke test as a capability result.
