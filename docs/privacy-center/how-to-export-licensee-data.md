---
layout: default
title: How to export licensee data
parent: Privacy Center
nav_order: 99
description: "Export the data NetLicensing stores for a licensee as JSON or XML, to answer a GDPR access or data portability request."
permalink: how-to-export-licensee-data
last_modified_at: 2026-11-27
---

How to export licensee data
===========================

A customer can ask you for a copy of their personal data (right of access, Article 15 GDPR). Where the data was
provided by the customer and you process it by automated means on the basis of a contract or consent, they can also ask
to receive it in a structured, commonly used and machine-readable format (right to data portability, Article 20).

NetLicensing RESTful API
------------------------

With the help of [NetLicensing RESTful API](restful-api), you can export a customer's data as `XML` or `JSON`, which are both machine-readable formats.

Please refer to the documentation for the GET operations of the corresponding service:

-   [Licensee Services](licensee-services) - to retrieve *Licensee* data using its *LicenseeNumber*
-   [License Services](license-services) - to retrieve *License* data, which can be filtered post-export by
    `licenseeNumber` property within single *License* entity
-   [Transaction Services](transaction-services) - to retrieve *Transaction* data, which can be filtered post-export by `licenseNumber` property within single *Transaction* entity
