---
layout: default
title: "Laravel Membership Management and Subscription Plans with NetLicensing"
nav_title: "Laravel Boilerplate"
parent: Starter Kits and Plugins
grand_parent: Integrations
nav_order: 1
description: "Add membership and subscription management to a Laravel application: plans and features live in NetLicensing, and the open-source Labs64 Laravel Boilerplate enforces them."
permalink: laravel-membership-management
last_modified_at: 2026-12-06
---

{{ page.title }}
================

In short: the [Labs64 Laravel Boilerplate](https://github.com/Labs64/laravel-boilerplate){:target="_blank"}{:rel="noopener"} is an MIT-licensed Laravel 13 starter with sign-in, accounts, an admin area, roles and permissions and a JSON API already built and tested. Membership management is an optional part of it. You create plans and features in NetLicensing, users buy or change a plan in the [NetLicensing Shop](netlicensing-shop), and the application opens only what the user's plan includes.

Your application already knows **who** a user is (sign-in) and **what they may do** (roles and permissions). NetLicensing adds a third question: **what they have paid for**. A role grants a permission, and a plan entitles the user to use it. Access needs both.

## How it works

<a href="assets/images/integrations/laravel-membership-flow.svg" class="imagelink" data-lightbox="laravel-membership-flow" data-title="A Laravel application checks a membership in NetLicensing" data-alt="A user opens a paid area; the Laravel application validates the user as a licensee in NetLicensing and opens the area only if the role and the plan allow it. A user buys or extends a plan in the NetLicensing Shop and returns to the application.">
  <img alt="A user opens a paid area; the Laravel application validates the user as a licensee in NetLicensing and opens the area only if the role and the plan allow it. A user buys or extends a plan in the NetLicensing Shop and returns to the application." src="assets/images/integrations/laravel-membership-flow.svg" width="100%" />
</a>

<!-- diagram-text:laravel-membership-flow -->
<details style="font-size: 0.8125rem; margin: 0.75rem 0 1.75rem;">
<summary style="display: list-item; cursor: pointer; margin-bottom: 0.5rem;">Text version of this diagram <span style="opacity: 0.7">(click to expand)</span></summary>
<p><strong>Check on every request</strong></p>
<ol>
<li>User → Laravel application: opens a paid area</li>
<li>Laravel application → NetLicensing: validate licensee (email as customer number)</li>
<li>NetLicensing → Laravel application: plan and features (valid, end date, quotas)</li>
<li>Laravel application: role and plan both allow: area opens</li>
</ol>
<p><strong>Buy or change a plan</strong></p>
<ol start="5">
<li>User → NetLicensing Shop: Buy or Extend (from the membership page)</li>
<li>NetLicensing Shop → Laravel application: back to the application</li>
<li>Laravel application: asks NetLicensing again, new plan counts</li>
</ol>
</details>
<!-- /diagram-text:laravel-membership-flow -->

1. **You define** a product with plans and features in the [NetLicensing console](https://ui.netlicensing.io){:target="_blank"}{:rel="noopener"}, not in code.
2. **The application asks** NetLicensing whether the signed-in user has a valid plan, using the user's email address as the [licensee](licensee-services) number. With *Licensee auto-create* on, every user becomes a customer the first time they are checked.
3. **The user buys, extends or changes a plan** in the NetLicensing Shop and returns to the application, which forgets its stored answer and asks again.
4. **Later changes are picked up** by the next check: renewals, upgrades, downgrades and expiry need no extra code. If the check fails, access stays blocked on purpose.

## Two licensing models to start with

| Model | What a plan gives | Use it for |
|-------|-------------------|------------|
| [Subscription](subscription) | Access for a period, such as 30 days or a year | A member area: paid or not |
| [Pricing Table](pricing-table) | Features (on or off) and quotas (numbers) per plan | Free, Pro and Business plans that open different areas |

You can use one, or both side by side. The Pricing Table is the easiest way to sell several plans: you define each plan's features in one place, either as an on/off switch or as a quota, such as five projects, and the application reads them.

## What you get

<a href="assets/images/integrations/laravel-boilerplate-dashboard.png" class="imagelink" data-lightbox="laravel-boilerplate" data-title="Admin dashboard" data-alt="The admin dashboard of the Laravel Boilerplate: quick actions, what needs attention, users, active plans, two-factor adoption, the newest users and the latest activity.">
  <img alt="The admin dashboard of the Laravel Boilerplate: quick actions, what needs attention, users, active plans, two-factor adoption, the newest users and the latest activity." src="assets/images/integrations/laravel-boilerplate-dashboard.png" width="100%" />
</a>

- **Free, Basic and Premium plans.** Users see their plan on Home, on their account page and on the membership page. A Buy or Extend button takes them to the NetLicensing Shop and back.
- **Subscription-based access.** A role gets a feature only while its plan is valid. Administrators (`protection.except_roles`) always pass, so test with a normal user.
- **Feature-level entitlements.** One permission can depend on one plan feature. A refusal names the missing feature and offers an upgrade.
- **For administrators.** The dashboard shows active plans, **Membership** shows who has a valid plan, and each user's page says why they may or may not open something.
- **The rest of a back office.** Registration with email confirmation, social login, two-factor authentication, passkeys, users with invitations and restore, an activity log, and JSON under `/api/v1` with tokens limited to the permissions their user ticks.

<table>
  <tr>
    <td width="50%">
      <a href="assets/images/integrations/laravel-boilerplate-account.png" class="imagelink" data-lightbox="laravel-boilerplate" data-title="The user's own account and plan" data-alt="The account page with a summary of the account, its protection level, the profile form and the plan."><img alt="The account page with a summary of the account, its protection level, the profile form and the plan." src="assets/images/integrations/laravel-boilerplate-account.png" width="100%" /></a>
      <br><sub>The user's own account and plan</sub>
    </td>
    <td width="50%">
      <a href="assets/images/integrations/laravel-boilerplate-role.png" class="imagelink" data-lightbox="laravel-boilerplate" data-title="Roles: permissions in groups" data-alt="A role's page with its permissions in groups, level pickers, a search and the people who have the role."><img alt="A role's page with its permissions in groups, level pickers, a search and the people who have the role." src="assets/images/integrations/laravel-boilerplate-role.png" width="100%" /></a>
      <br><sub>Roles: permissions in groups</sub>
    </td>
  </tr>
</table>

## Quick start

You need [Docker](https://www.docker.com){:target="_blank"}{:rel="noopener"} with Compose v2, and `make`.

```bash
git clone https://github.com/Labs64/laravel-boilerplate.git
cd laravel-boilerplate
make setup
```

Open `http://localhost` and pick a sample account on the sign-in page. Mail the application sends lands in Mailpit at `http://localhost:8025`. Other ways to start: **Use this template** on GitHub, or `composer create-project labs64/laravel-boilerplate`.

Licensing is off in a new installation. To try plan-gated features without an account, turn on test mode in `.env`. Answers then come from `config/protection.php`, with no network. Test mode refuses to run in production.

```dotenv
NETLICENSING_ENABLED=true
NETLICENSING_DRIVER=fake
NETLICENSING_FAKE_STATE=valid   # valid, invalid, expired or error
```

## Connect your own product

1. **Create a vendor account.** [Sign up](https://ui.netlicensing.io/#/register){:target="_blank"}{:rel="noopener"} and open the console.
2. **Add a product.** Switch *Licensee auto-create* on and copy the product number to `NETLICENSING_PRODUCT_NUMBER`.
3. **Add a Subscription module** with one [license template](license-template-services) per period, for example Monthly (30 days) and Yearly (365 days), and optionally a free Trial with *Automatic* on. Copy the module number to `NETLICENSING_PRODUCT_MODULE_NUMBER`.
4. **Optionally add a Pricing Table module** with the features and quotas your plans carry, for example `REPORTS` (feature) and `PROJECTS` (quantity), and one plan per column of your table. Copy the module number to `NETLICENSING_PRICING_MODULE_NUMBER`.
5. **Create an API key** under *Settings*. The role *Licensee* is enough to check licenses and to open the shop, and is the right choice in production. Set `NETLICENSING_APIKEY`, and never commit a real key.
6. **Switch to the live driver** and check the setup:

   ```dotenv
   NETLICENSING_ENABLED=true
   NETLICENSING_DRIVER=netlicensing
   ```

   ```bash
   php artisan config:clear
   php artisan app:doctor --licensing
   ```

   `app:doctor` names every missing or rejected setting and the step that fixes it.

The full walk-through, with the console options, troubleshooting and going live, is the [NetLicensing Setup guide](https://github.com/Labs64/laravel-boilerplate/wiki/NetLicensing-Setup){:target="_blank"}{:rel="noopener"} in the repository wiki.

## Open an area by plan

To open an area only for plans that include a feature, take a reports area as the example. The `add-licensed-feature` skill in the repository and the `/member/example` page show the whole pattern.

1. Add a **permission** and its **entitlement** in `config/permissions.php`: the config key of the module, then the feature.

   ```php
   'reports.view' => 'permissions.reports_view',   // under 'list'

   'entitlements' => [
       'members.view' => 'protection.membership.product_module_number',
       'reports.view' => ['protection.pricing.product_module_number', 'REPORTS'],
   ],
   ```

2. Ask for both in the **route**: the permission with `can:` and the feature with `protection:`.

   ```php
   Route::get('reports', [ReportController::class, 'index'])
       ->middleware([
           'auth',
           'can:reports.view',
           'protection:'.config('protection.pricing.product_module_number').',protection.membership.failed,REPORTS',
       ])
       ->name('reports');
   ```

3. Check a feature or a quota **in a page or in code**:

   ```blade
   @if(auth()->user()->hasAccess(config('protection.pricing.product_module_number'), 'REPORTS'))
       ...
   @endif
   ```

   ```php
   $limit = protection_validate($user)->quota(config('protection.pricing.product_module_number'), 'PROJECTS'); // -1: unlimited
   ```

4. Tick `reports.view` on the roles that should have it, under **Roles**.

A user now needs both a role that grants Reports and a plan that includes it. The SKU numbers in the code must match the console exactly, including case. The application shows quotas, and what counts against them is yours to decide.

## Things to know

- **A failed check blocks access.** This is deliberate. Run `php artisan app:doctor --licensing` when users are locked out.
- **Answers are cached.** NetLicensing's answer is kept until its time to live expires, and [how often to validate](faq-validation-frequency) is your choice. Administrators can repeat a check under **Membership**.
- **Local shop returns.** The NetLicensing Shop refuses return addresses with `localhost`, so on your own machine it returns through `localtest.me`. If your router blocks that name, add `127.0.0.1 localtest.me` to `/etc/hosts`.
- **Payments.** Before you go live, set up payments for your account in the console. See the [NetLicensing Shop](netlicensing-shop) for payment methods.

## Part of the Labs64 ecosystem

The boilerplate also ships [GuideChimp](https://www.labs64.com/guidechimp/){:target="_blank"}{:rel="noopener"} guided tours, and is supported by the [Labs64.IO Ecosystem](https://labs64.io){:target="_blank"}{:rel="noopener"}. Pull requests and questions are welcome in the [repository](https://github.com/Labs64/laravel-boilerplate){:target="_blank"}{:rel="noopener"}.

## See also

- [Starter Kits and Plugins](starter-kits)
- [Pricing Table](pricing-table) and [Subscription](subscription) licensing models
- [NetLicensing Shop](netlicensing-shop)
- [PHP software licensing](php-software-licensing) and the [PHP client library](client-libraries)
