---
layout: default
title: Signing the Validation Response (XML Signature)
nav_title: "Signing The Response"
parent: "API Security: Authentication, API Keys and Roles"
grand_parent: NetLicensing REST API Reference
nav_order: 10
description: "Protect licensee validation responses against spoofing by signing them with your RSA private key and verifying the signature in the Java, C#, PHP, Python or Kotlin client library."
last_modified_at: 2026-12-10
permalink: signing-the-response
---

Signing The Response
====================

NetLicensing response spoofing by man-in-the-middle (MITM) is prevented by using SSL for encryption between NetLicensing server and the client.
This, however, does not guarantee against response spoofing by the malicious user directly at the client, for example by substituting the
NetLicensing server with a host in the local network. Therefore NetLicensing adds an additional security layer, namely signing the response
of a call to licensee validate method.

-   [Signature](#signature)
-   [Preconditions](#preconditions)
-   [Setting-up](#setting-up)

Signature
---------

Response signature is implemented according to [XML Signature](https://www.w3.org/TR/xmldsig-core/) spec (also known as XMLDSIG) and is currently
implemented in the NetLicensing [Client Libraries](client-libraries) for Java, C#, PHP, Python (through its optional `xmldsig` extra) and Kotlin. Your contribution for adding the response signature verification
functionality to other NetLicensing client libraries is highly welcomed!

Preconditions
-------------

Response signature only works when the following preconditions are fulfilled:
* It is a response to the [validate method](licensee-services#validate-licensee)
* API is called using [API Key Identification](security#api-key-identification)
* [XML response format](restful-api#response) is used

Setting-up
----------
Currently, response signing setup is only possible via direct call to the NetLicensing API. The following description uses
[Java NetLicensing Client library](client-libraries) and cURL in code examples and [OpenSSL](https://www.openssl.org/) for the key manipulation.

### 1. Create public/private RSA key pair
NetLicensing currently only supports RSA algorithm for the keys, we recommend to use at least 2048 bits key length. Other algorithms may
be added in the future. The key should be in PKCS#8 PEM format, without any additional text information.

<div>Generating key pair</div>
{: .code-example .ml-5 .code-header }
```sh
$ openssl genpkey -algorithm RSA -out rsa_private.pem -pkeyopt rsa_keygen_bits:2048
$ openssl rsa -in rsa_private.pem -pubout -out rsa_public.pem
$ cat rsa_private.pem
-----BEGIN PRIVATE KEY-----
MIIBVAIBADANBgkqhkiG9w0BAQEFAASCAT4wggE6AgEAAkEAhleNJf9h+aZ9KlkL
...
wvc3k5g5kqc=
-----END PRIVATE KEY-----
```
{: .ml-5 }

### 2. Create an API Key with the attached RSA private key

Create a token with the type `APIKEY`, setting the property `privateKey` to the content of your private key (headers, footers,
and line breaks can be omitted). Since this API Key will only be used for the licensee validate call, also limit its access
by assigning the 'ROLE_APIKEY_LICENSEE' role, although it is not required for the signature.

<div>Create API Key (cURL)</div>
{: .code-example .ml-5 .code-header }
```sh
$ curl -X POST \
  https://go.netlicensing.io/core/v2/rest/token \
  -H 'Accept: application/xml' \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  -u <username>:<password> \
  -d 'tokenType=APIKEY&apiKeyRole=ROLE_APIKEY_LICENSEE' \
  --data-urlencode privateKey@rsa_private.pem \
  | xmllint --format -
```
{: .ml-5 }

<div>Create API Key (<a href="https://github.com/Labs64/NetLicensingClient-java" target="_blank">NetLicensing Java Client</a>)</div>
{: .code-example .ml-5 .code-header }
```java
final Context context = new Context();
context.setBaseUrl("https://go.netlicensing.io/core/v2/rest");
context.setSecurityMode(SecurityMode.BASIC_AUTHENTICATION);
context.setUsername("<username>");
context.setPassword("<password>");
final Token newToken = new TokenImpl();
newToken.setTokenType(TokenType.APIKEY);
newToken.addProperty("apiKeyRole", "ROLE_APIKEY_LICENSEE");
newToken.addProperty(Constants.Token.TOKEN_PROP_PRIVATE_KEY,
        "MIIBVAIBADANBgkqhkiG9w0BAQEFAASCAT4wggE6AgEAAkEAhleNJf9h+aZ9KlkLLIUiqt4p3O8kAijzvEUSG4CuS95"
                + "VsUC6iVnpTlepyLB4ZImyWBjcNme4DLufbwCKi0iPzQIDAQABAkBSv7sBnL0MubB/VTm8woUIGrBOlj7n1bHMVf9"
                + "BUZIKyI/2qOVmFKtlxXXe8i5XHcg0pZukICTSWB4htxXqs8ABAiEA4JUTuq9yl2jy4aAyyrOQyPJ9s2a449tsiw3"
                + "VNIcS8wECIQCZIrcE1FxNKZLgE4mrMnfZwXJ4MqO2WH6QGznMHLP4zQIgCxwUz8ViG89bRIISQSjE3svwH/HS76K"
                + "pKe/TPjf4XgECIQCRE5pgMO/hCmnjb58VWZLB8csIpLEEp4H/9EslXGwEYQIgVw4LJk0EINngF2qSv0z12Q29WMr"
                + "aaNNcwvc3k5g5kqc=");
final Token apiKeyToken = TokenService.create(context, newToken);
final String apiKey = apiKeyToken.getNumber();
```
{: .ml-5 }

This has to be done in a secure environment, where you can be sure the key will not be compromised. Never expose your private
key within the client environment!

### 3. Execute licensee validation

Once the API Key is set up, use it in your software on the client-side along with the public part of the generated key pair to
call the `validate` method. Store public key
securely in your software along with the API Key.

> **Vendor responsibility: protect the public key.** Signature verification is only as strong as the integrity of your software.
> 
> **Make sure a malicious user has no easy access to the stored public key and can't replace it with their own.**
> NetLicensing signs every response, but keeping the key and the verification logic tamper-proof is up to you as the vendor:
> protect your product against reverse engineering (e.g. code obfuscation, integrity / anti-tampering checks, embedding the key
> in compiled code rather than plain configuration files).

Provide the public key using the `setPublicKey`
method in the validation parameters. This will enable the signature verification logic in the client library. The public key is
only used locally for the verification, it is not sent anywhere.

<div>Validate licensee (cURL)</div>
{: .code-example .ml-5 .code-header }
```sh
$ curl -X POST \
  https://go.netlicensing.io/core/v2/rest/licensee/<licensee>/validate \
  -H 'Accept: application/xml' \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  -u apiKey:<tokenNumber> \
  -d 'productNumber=<productNumber>' \
  | xmllint --format -
```
{: .ml-5 }

<div>Validate licensee and verify signature (<a href="https://github.com/Labs64/NetLicensingClient-java" target="_blank">NetLicensing Java Client</a>)</div>
{: .code-example .ml-5 .code-header }
```java
final Context context = new Context();
context.setBaseUrl("https://go.netlicensing.io/core/v2/rest");
context.setSecurityMode(SecurityMode.APIKEY_IDENTIFICATION);
context.setApiKey(apiKey);
final ValidationParameters validationParameters = new ValidationParameters();
validationParameters.setPublicKey("MFwwDQYJKoZIhvcNAQEBBQADSwAwSAJBAIZXjSX/YfmmfSpZCyyFIqreKdzvJAIo87xFEhuA"
        + "rkveVbFAuolZ6U5XqciweGSJslgY3DZnuAy7n28AiotIj80CAwEAAQ==");
ValidationResult validationResult = LicenseeService.validate(context, licenseeNumber, validationParameters);
```
{: .ml-5 }

If the signature verification fails, `WrongResponseFormatException` exception is thrown with the message providing details.

<div>Exception on signature verification failure</div>
{: .code-example .ml-5 .code-header }
```text
com.labs64.netlicensing.exception.WrongResponseFormatException: Response has no signature.
```
{: .ml-5 }

Related guides
--------------

- [FAQ: How do I protect validation responses against tampering?](faq-prevent-response-spoofing)
- [Offline License Validation](offline-license-validation): signed offline validation files
