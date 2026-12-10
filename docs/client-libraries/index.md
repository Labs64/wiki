---
layout: default
title: "Client Libraries and SDKs: Java, .NET, PHP, JavaScript, Python, Kotlin, C++, Rust"
nav_title: "Client Libraries"
nav_order: 100
description: "Official open-source NetLicensing client libraries (SDKs) for Java, C#/.NET, PHP, JavaScript/Node.js, Python, Kotlin, C++ and Rust: how to choose between an SDK, the REST API, the Agent and no-code integrations, with install commands, requirements and feature support per language."
permalink: client-libraries
last_modified_at: 2026-12-10
redirect_from:
  - /sdk
  - /sdks
---

Client Libraries and SDKs
=========================

Labs64 maintains open-source client libraries (Apache License 2.0) for Java, C#/.NET, PHP, JavaScript/Node.js,
Python, Kotlin, C++ and Rust. Each one wraps the NetLicensing [REST API](restful-api): it handles authentication,
request encoding and response parsing, so checking a customer's license is a single method call. A client library is
one way to connect to NetLicensing; the table under [Choose how to connect](#choose-how-to-connect) lists the others.

-   [Choose how to connect](#choose-how-to-connect)
-   [Languages at a glance](#languages-at-a-glance)
-   [Feature support](#feature-support)
-   [How every client works](#how-every-client-works)
-   [Install by language](#install-by-language)
    -   [Java](#java) · [C# / .NET](#net) · [PHP](#php) · [JavaScript / Node.js](#javascript) · [Python](#python) · [Kotlin](#kotlin) · [C++](#c) · [Rust](#rust)
-   [Without a client library](#without-a-client-library)
-   [Related tools](#related-tools)
-   [Versions, support and contributing](#versions-support-and-contributing)

## Choose how to connect

| Your situation | Use | Start here |
|----------------|-----|------------|
| Your application is written in Java, C#, PHP, JavaScript, Python, Kotlin, C++ or Rust | An official client library | [Install by language](#install-by-language) |
| Your language has no client library (Go, Ruby, Swift, Dart, ...) | The REST API directly, or a client generated from the OpenAPI specification | [Without a client library](#without-a-client-library) |
| You want to try calls, script them or run them from CI | cURL or the online API Test Center | [Command line and API Test Center](#command-line-and-api-test-center) |
| Your customers run the software in air-gapped or restricted networks | Any client library, pointed at the on-premises NetLicensing Agent | [NetLicensing Agent](netlicensing-agent) |
| You sell through a billing, e-commerce or subscription platform | A ready-made integration, usually without code | [Integrations](integrations) |
| You are building on Laravel or licensing a WordPress plugin or theme | A starter kit that already calls NetLicensing | [Starter kits](starter-kits) |
| You want to manage products, customers and licenses from an AI assistant | The NetLicensing MCP server | [MCP server](netlicensing-mcp) |

You can combine them. A common setup is a client library inside the product for validation, a billing integration
that creates licenses after a purchase, and the MCP server or the Management Console for day-to-day administration.

## Languages at a glance

| Language | Install | Runtime requirements | Status | Quick start |
|----------|---------|----------------------|--------|-------------|
| Java | Maven `com.labs64.netlicensing:netlicensing-client` | Java 17+ | Stable | [Java guide](java-software-licensing) |
| C# / .NET | NuGet `NetLicensingClient-csharp` | .NET Framework 4.6.2+, .NET Standard 2.0, .NET 8+ | Stable | [.NET guide](dotnet-software-licensing) |
| PHP | Composer `labs64/netlicensingclient-php` | PHP 8.2+ | Stable | [PHP guide](php-software-licensing) |
| JavaScript / Node.js | npm `netlicensing-client` | Node.js 22.23+, 24.22+ or 26.12+, or a browser; TypeScript types included | Stable | [JavaScript guide](javascript-software-licensing) |
| Python | PyPI `netlicensing-client` | Python 3.12+ | Stable | [Python guide](python-software-licensing) |
| Kotlin | Build from source (not on Maven Central yet) | Java 17+; callable from Java | Stable | [README](https://github.com/Labs64/NetLicensingClient-kotlin#readme){:target="_blank"}{:rel="noopener"} |
| C++ | CMake `FetchContent` from GitHub | C++14, CMake 3.16+, libcurl; Linux, macOS, Windows | Stable | [README](https://github.com/Labs64/NetLicensingClient-cpp#readme){:target="_blank"}{:rel="noopener"} |
| Rust | crates.io `netlicensing` | Rust 1.85+ | Preview (0.x) | [README](https://github.com/Labs64/NetLicensingClient-rust#readme){:target="_blank"}{:rel="noopener"} |

**Preview** means the library works but its API may still change between minor releases. Pin the version you test with.

## Feature support

All clients cover online validation and the management services (products, product modules, license templates,
licensees and licenses). They differ in how they protect and work with validation results:

| Language | Verify signed responses | Validate offline from a file | Asynchronous API |
|----------|:-----------------------:|:----------------------------:|:----------------:|
| Java | Yes | Yes | No |
| C# / .NET | Yes | Yes | No |
| PHP | Yes | Yes | No |
| JavaScript / Node.js | No | No | Yes (promises) |
| Python | Yes, with the `xmldsig` extra | Yes | Yes (`AsyncNetLicensingClient`) |
| Kotlin | Yes | Yes | No |
| C++ | No | Download only | No |
| Rust | No | No | No |

-   **Verify signed responses** - the client checks the [XML signature](signing-the-response) of each validation
    response against your public key and rejects a forged or altered answer. Use it when a customer could intercept
    the traffic between your application and NetLicensing.
-   **Validate offline from a file** - the client evaluates a signed
    [offline validation file](offline-license-validation) without a connection. "Download only" means the client can
    fetch such a file, but you have to verify and evaluate it yourself.
-   Every client can cache a validation result for its time to live (TTL); the quick-start guides show how.

If you need a feature your language's client doesn't have yet, validate on your own server with a client that has it,
use the [NetLicensing Agent](netlicensing-agent) for offline sites, or open an issue in the client's repository.

## How every client works

The clients share one shape, so once you know one you can read the others:

1.  Create a **context** with the API base URL and your credentials. In software you ship to customers, use an
    [API key](security#api-key-identification) with the role `ROLE_APIKEY_LICENSEE`; it can validate but not change
    your data. Keep keys with wider roles on your servers.
2.  Call **validate** with the customer's licensee number (your own ID for the customer, installation or account)
    and any parameters your [licensing model](licensing-models) needs. Add the product number if NetLicensing should
    create the licensee on its first validation.
3.  Read the **result**: one entry per product module, with `valid` and, depending on the model, an expiry date,
    features or remaining credits.

For example, in Java:

```java
Context context = new Context();
context.setBaseUrl("https://go.netlicensing.io/core/v2/rest");
context.setSecurityMode(SecurityMode.APIKEY_IDENTIFICATION);
context.setApiKey("YOUR_API_KEY");

ValidationParameters parameters = new ValidationParameters();
parameters.setProductNumber("P001");

ValidationResult result = LicenseeService.validate(context, "customer-42", parameters);
```

The [quick-start guides](#languages-at-a-glance) cover the rest per language: model parameters, caching, error
handling, signed responses and offline files.

## Install by language

Each section has the install command, the source repository and where to go next.

### Java

```xml
<dependency>
  <groupId>com.labs64.netlicensing</groupId>
  <artifactId>netlicensing-client</artifactId>
  <version>X.Y.Z</version>
</dependency>
```

Take the latest version from [Maven Central](https://central.sonatype.com/artifact/com.labs64.netlicensing/netlicensing-client){:target="_blank"}{:rel="noopener"}.

-   Source: [NetLicensingClient-java](https://github.com/Labs64/NetLicensingClient-java){:target="_blank"}{:rel="noopener"}, with a demo project that calls every API method and shows offline validation
-   Next: [Java quick start](java-software-licensing)

### .NET

```sh
dotnet add package NetLicensingClient-csharp
```

-   Source: [NetLicensingClient-csharp](https://github.com/Labs64/NetLicensingClient-csharp){:target="_blank"}{:rel="noopener"} ([NuGet](https://www.nuget.org/packages/NetLicensingClient-csharp/){:target="_blank"}{:rel="noopener"})
-   Next: [C# / .NET quick start](dotnet-software-licensing); for games, see [Unity](faq-unity3d)

### PHP

```sh
composer require labs64/netlicensingclient-php
```

Needs the `curl`, `dom`, `json`, `libxml`, `mbstring` and `openssl` extensions.

-   Source: [NetLicensingClient-php](https://github.com/Labs64/NetLicensingClient-php){:target="_blank"}{:rel="noopener"}
-   Next: [PHP quick start](php-software-licensing); for WordPress plugins and Laravel apps, see the [starter kits](starter-kits)

### JavaScript

```sh
npm install netlicensing-client
```

Works in Node.js services, Electron apps and the browser. In a web page without a bundler, load it from a CDN as
described in the [README](https://github.com/Labs64/NetLicensingClient-javascript#using-from-a-cdn){:target="_blank"}{:rel="noopener"}.
Anything in a browser bundle is public, the API key included, so only ever put a `ROLE_APIKEY_LICENSEE` key there.

-   Source: [NetLicensingClient-javascript](https://github.com/Labs64/NetLicensingClient-javascript){:target="_blank"}{:rel="noopener"}
-   Next: [JavaScript / Node.js quick start](javascript-software-licensing)

### Python

```sh
pip install netlicensing-client
pip install "netlicensing-client[xmldsig]"   # adds signature verification
```

Comes with a synchronous and an asynchronous client and typed models (Pydantic v2), built on `httpx`.

-   Source: [NetLicensingClient-python](https://github.com/Labs64/NetLicensingClient-python){:target="_blank"}{:rel="noopener"} ([PyPI](https://pypi.org/project/netlicensing-client/){:target="_blank"}{:rel="noopener"})
-   Next: [Python quick start](python-software-licensing)

### Kotlin

The Kotlin client is not on Maven Central yet. Build a release into your local Maven repository, then add the
dependency:

```sh
git clone --branch <release-tag> https://github.com/Labs64/NetLicensingClient-kotlin.git
cd NetLicensingClient-kotlin
mvn install
```

```xml
<dependency>
  <groupId>com.labs64.netlicensing</groupId>
  <artifactId>netlicensing-client-kotlin</artifactId>
  <version>X.Y.Z</version>
</dependency>
```

It runs on Java 17 or later, so Java code can call it too.

-   Source and releases: [NetLicensingClient-kotlin](https://github.com/Labs64/NetLicensingClient-kotlin){:target="_blank"}{:rel="noopener"}, with a demo application
-   Next: the README quick start; the [Java quick start](java-software-licensing) uses the same service and class names

### C++

```cmake
include(FetchContent)
FetchContent_Declare(netlicensing
  GIT_REPOSITORY https://github.com/Labs64/NetLicensingClient-cpp.git
  GIT_TAG <release-tag>)
FetchContent_MakeAvailable(netlicensing)

target_link_libraries(your_app PRIVATE netlicensing::netlicensing)
```

-   Source and releases: [NetLicensingClient-cpp](https://github.com/Labs64/NetLicensingClient-cpp){:target="_blank"}{:rel="noopener"}, with a demo program
-   Next: the README quick start

### Rust

```sh
cargo add netlicensing
```

A synchronous, typed client built on `reqwest`. It is a preview (0.x), so its API may change between minor releases.

-   Source: [NetLicensingClient-rust](https://github.com/Labs64/NetLicensingClient-rust){:target="_blank"}{:rel="noopener"} ([crates.io](https://crates.io/crates/netlicensing){:target="_blank"}{:rel="noopener"})
-   Next: the README quick start and the [example](https://github.com/Labs64/NetLicensingClient-rust/blob/master/examples/quickstart.rs){:target="_blank"}{:rel="noopener"}

## Without a client library

NetLicensing is a plain HTTPS API, so any language that can send a request can use it.

-   **Call the REST API directly.** Send a `POST` to the
    [validate endpoint](licensee-services#validate-licensee) with HTTP Basic or API key authentication and read the
    JSON or XML response. The [REST API reference](restful-api) describes every operation and field.
-   **Generate a client.** Download the [OpenAPI specification](faq-openapi-specification) and generate a client
    with your usual OpenAPI tooling.

### Command line and API Test Center

-   [cURL examples](restful-api) - each endpoint in the REST API reference has a *"Try it now"* section with a ready
    cURL command.
-   [NetLicensing API Test Center](https://netlicensing.io/NetLicensing-API/){:target="_blank"}{:rel="noopener"} - try
    every API call in the browser against your own account.

## Related tools

-   [NetLicensing Agent](netlicensing-agent) - answers validation requests on a server inside the customer's network.
    Client libraries talk to it after you change the API base URL; see
    [client configuration](netlicensing-agent#client-configuration).
-   [NetLicensing MCP server](netlicensing-mcp) - manage NetLicensing from AI assistants and IDE agents through the
    Model Context Protocol.
-   [Integrations](integrations) - billing platforms, marketplaces, CRMs, identity providers and automation tools.
-   [Starter kits and plugins](starter-kits) - a Laravel boilerplate and a WordPress plugin with NetLicensing already
    wired in.
-   [NetLicensing-Demo](https://github.com/Labs64/NetLicensing-Demo){:target="_blank"}{:rel="noopener"} - a demo
    application.

## Versions, support and contributing

-   Each repository's releases page lists versions and changes; the wiki [changelog](changelog) announces new clients
    and major releases.
-   Report bugs and request features in the client's GitHub issue tracker. For questions about your account or
    licensing setup, [contact us](https://netlicensing.io/contact).
-   All clients are open source under the Apache License 2.0. Pull requests are welcome, for example to add signature
    verification or offline validation to a client that doesn't have it yet.
