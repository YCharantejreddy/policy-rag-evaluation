# Policy RAG & Evaluation

Ask a policy question and see the evidence behind the answer. The default path ranks clauses with BM25 and quotes the best match. An optional local Ollama adapter generates a response from the selected clause.

[Interactive examples](https://yanamalacharantejreddysportfoliosite.netlify.app/policy-rag-evaluation.html) · [Source](app.py) · [Tests](test_app.py) · [All outputs](examples.json)

## Run locally

Python 3.11 and its standard library are sufficient for the default demo. Run from this directory.

~~~sh
python demo.py --case "Different tenant"
python demo.py
python -m unittest -v
~~~

Alternatively run `docker compose run --rm --build demo`. The container runs the tests during build and the example command runs without network access.

## Decision flow

~~~mermaid
flowchart LR
  Question --> TenantFilter --> BM25
  BM25 -->|No hits| Abstain
  BM25 -->|Top clause| Excerpt
  BM25 -->|Optional| Ollama --> Citation
~~~

## Example output

~~~json
{
  "status": "excerpt",
  "answer": "Database exports require approval from the regional director.",
  "citation": "S-12",
  "sources": [
    {
      "id": "S-12",
      "text": "Database exports require approval from the regional director.",
      "score": 1.3366
    }
  ]
}
~~~

## Design and limits

Five synthetic clauses span two tenants. Tenant selection is a simulation, not access control. The caller supplies the tenant. A citation identifies the input rule but cannot guarantee a generated answer is faithful.

### Retrieval evaluation

Run `python test_app.py -v`. Top-1 retrieval found the labelled rule for **5 of 6** synthetic questions. The missed paraphrase, “who signs off downloads?”, shares no terms with the export policy. This small regression set measures ranking, not general accuracy or generation quality.

~~~sh
python app.py north "Who approves database exports?"
# Optional, with Ollama running locally and llama3.2 installed
python app.py north "Who approves database exports?" --ollama
~~~

## Reproducibility

The suite contains 7 tests. Regenerate the scenario outputs with `python demo.py` and compare with [examples.json](examples.json). These are independent learning examples using fictional data. No employer code, client data or production credentials are required.
