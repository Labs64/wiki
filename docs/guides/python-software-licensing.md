---
layout: default
title: "How to Implement Software Licensing in Python"
nav_title: Python Quick Start
parent: Guides
nav_order: 54
description: "Add license validation to a Python application with the official netlicensing-client package: install from PyPI, validate a customer with the sync or async client, handle errors, model parameters, signed responses and a REST fallback."
permalink: python-software-licensing
last_modified_at: 2026-12-06
---

How to Implement Software Licensing in Python
=============================================

The official [NetLicensingClient-python](https://github.com/Labs64/NetLicensingClient-python){:target="_blank"}{:rel="noopener"}
library (PyPI package [`netlicensing-client`](https://pypi.org/project/netlicensing-client/){:target="_blank"}{:rel="noopener"})
wraps the NetLicensing [REST API](restful-api). It needs Python 3.12 or later, is built on `httpx` and Pydantic v2, and
offers a synchronous and an asynchronous client with the same services.

```bash
pip install netlicensing-client
pip install "netlicensing-client[xmldsig]"   # adds signature verification
```

## Validate a customer

```python
from netlicensing import NetLicensingClient

with NetLicensingClient(api_key="YOUR_API_KEY") as client:  # or set NETLICENSING_API_KEY
    result = client.validate("CUSTOMER-123", {"productNumber": "YOUR_PRODUCT_NUMBER"})
    licensed = result.is_valid()
```

Use an API key with the role `ROLE_APIKEY_LICENSEE` in applications you ship to customers. The asynchronous client,
`AsyncNetLicensingClient`, has the same methods as coroutines:

```python
import asyncio

from netlicensing import AsyncNetLicensingClient


async def main():
    async with AsyncNetLicensingClient(api_key="YOUR_API_KEY") as client:
        result = await client.validate("CUSTOMER-123", {"productNumber": "YOUR_PRODUCT_NUMBER"})
        print(result)


asyncio.run(main())
```

The same client also manages products, modules, licensees, licenses, tokens, bundles and transactions, for example in
back-end tools; list calls have an `iterate()` method that walks all pages. See the
[README](https://github.com/Labs64/NetLicensingClient-python#readme){:target="_blank"}{:rel="noopener"} for the full list.

## Model-specific parameters

Pass the parameters of your [licensing model](licensing-models) in the same dictionary as the product number. Check the
README for the exact parameter names the client expects for each model, such as the device fingerprint for Node-Locked,
the session ID for Floating, or the used quantity for Pay-per-Use.

## Handle errors

```python
from netlicensing import NetLicensingClient, NetLicensingError, NetLicensingRateLimitError

try:
    result = client.validate("CUSTOMER-123", {"productNumber": "YOUR_PRODUCT_NUMBER"})
except NetLicensingRateLimitError as error:
    print("retry after", error.retry_after, "seconds")
except NetLicensingError as error:  # network, HTTP, validation and signature errors
    print("validation failed:", error)
```

Idempotent requests are retried with backoff, and a longer `Retry-After` than `NETLICENSING_MAX_RETRY_AFTER` raises
instead of waiting. If the API can't be reached, keep using your last result until its TTL runs out, then fall back on
your own grace rules (see [offline validation](offline-license-validation)).

## Signed responses and offline files

Install the `xmldsig` extra and pass your **public** key to `validate`. The client asks for XML, verifies the
[signature](signing-the-response) locally and rejects unsigned, tampered or foreign responses with
`NetLicensingSignatureError`:

```python
from pathlib import Path
from netlicensing import NetLicensingClient, NetLicensingSignatureError

public_key = Path("public.pem").read_bytes()
with NetLicensingClient(api_key="YOUR_API_KEY") as client:
    try:
        result = client.validate("CUSTOMER-123", product_number="YOUR_PRODUCT_NUMBER", public_key=public_key)
    except NetLicensingSignatureError:
        licensed = False  # treat as not licensed
```

A stored [offline validation file](offline-license-validation) can be checked with
`netlicensing.xmldsig.verify_validation_file(xml, public_key)`.

## Calling the REST API directly

You don't have to use the library. Any HTTP client can send a `POST` to
`https://go.netlicensing.io/core/v2/rest/licensee/{licenseeNumber}/validate` with your API key. See the
[Software Licensing API guide](software-licensing-api) and the
[OpenAPI specification](restful-api#openapi-specification-and-api-test-center).

If you'd rather manage NetLicensing from AI tooling than validate licenses, have a look at the
[NetLicensing MCP server](netlicensing-mcp), which is distributed as the `netlicensing-mcp` Python package.

## See also

- [Client Libraries](client-libraries)
- [Which authentication method should I use with the REST API?](faq-authentication-httpbasic-apikey)
- [Software Licensing API: Architecture and Examples](software-licensing-api)
