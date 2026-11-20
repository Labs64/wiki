---
layout: post
title: How to use offline validation using TTL and cached response
parent: FAQ & Troubleshooting
nav_order: 100
description: "Cache the last successful validation response and reuse it until its TTL (time-to-live) expires, so your application keeps working while temporarily offline."
last_modified_at: 2026-11-20
permalink: faq-offline-validation-ttl
faq_category: Offline and on-premises
---

{{ page.title }}
=============

## Question

Some of my customers do not have instant internet access. How to use offline validation in this scenario?

## Answer

Every NetLicensing validation response contains an attribute with the *TTL (Time-To-Live)* value.
Successful [validation response](licensee-services#validate-licensee) can be cached with the expiry time set to this interval and used to validate product without sending online validation request.

*TTL Interval* can be defined in the Settings form and be in the range from 1 minute to several days.

Caching functionality need to be realised by means of the specific product implementation and technology stack.

Please find below a typical flow for the *"Offline validation using TTL"*

<a href="assets/images/faq-offline-validation-ttl.svg" class="imagelink" data-lightbox="faq-offline-validation-ttl" data-title="Offline validation using TTL" data-alt="Flow: read the cached validation response; if there is no cache file or it has expired, send a validation request and cache the successful response; then verify entitlements.">
  <img alt="Flow: read the cached validation response; if there is no cache file or it has expired, send a validation request and cache the successful response; then verify entitlements." src="assets/images/faq-offline-validation-ttl.svg" style="max-width: 520px" width="100%" />
</a>

<!-- diagram-text:faq-offline-validation-ttl -->
<details style="font-size: 0.8125rem; margin: 0.75rem 0 1.75rem;">
<summary style="display: list-item; cursor: pointer; margin-bottom: 0.5rem;">Text version of this diagram <span style="opacity: 0.7">(click to expand)</span></summary>
<ol>
<li>Use a product feature.</li>
<li>Read the cached response.</li>
<li>Cache file found? If no, go to step 6.</li>
<li>If yes, parse the cached response.</li>
<li>Cache expired? If no, go to step 8. If yes, continue.</li>
<li>Send a validation request.</li>
<li>Cache the successful response.</li>
<li>Verify the entitlements.</li>
</ol>
</details>
<!-- /diagram-text:faq-offline-validation-ttl -->

Related guides
--------------

- [Offline Software License Validation: Architecture and Trade-offs](offline-license-validation)
- [FAQ: Can I validate licenses offline with a signed file?](faq-offline-validation-file)
- [FAQ: How do I handle system clock changes in offline validation?](faq-clock-tampering)
