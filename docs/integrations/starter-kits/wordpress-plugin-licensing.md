---
layout: default
title: "WordPress Plugin and Theme Licensing with PluginPass"
nav_title: "WordPress (PluginPass)"
parent: Starter Kits and Plugins
grand_parent: Integrations
nav_order: 2
description: "License your WordPress plugins and themes with NetLicensing: PluginPass activates and validates each site, offers trials and PRO upgrades, and sells licenses through the NetLicensing Shop."
permalink: wordpress-plugin-licensing
last_modified_at: 2026-12-06
---

{{ page.title }}
================

In short: [PluginPass](https://wordpress.org/plugins/pluginpass-pro-plugintheme-licensing/){:target="_blank"}{:rel="noopener"} is a WordPress plugin, maintained by Labs64, that you declare as a dependency of your own plugin or theme. It talks to NetLicensing for you, so your code only asks "is this feature licensed on this site?" and, if not, sends the customer to buy.

## What you can offer

- A subscription for your plugin or theme.
- A PRO version, with a fallback to the lite version.
- A trial or evaluation period for the PRO features.
- Up-selling through additional features.
- A license that works on the given domain only.
- As many plugins and themes as you want.

Payments run through the [NetLicensing Shop](netlicensing-shop) with [PayPal](paypal) or [Stripe](stripe).

## How it works

<a href="assets/images/integrations/pluginpass-flow.svg" class="imagelink" data-lightbox="pluginpass-flow" data-title="PluginPass validates a WordPress plugin or theme in NetLicensing" data-alt="Your plugin or theme calls validate() in PluginPass; PluginPass validates the WordPress site as a licensee in NetLicensing and returns true or false. If the site is not licensed, open_shop() sends the customer to the NetLicensing Shop.">
  <img alt="Your plugin or theme calls validate() in PluginPass; PluginPass validates the WordPress site as a licensee in NetLicensing and returns true or false. If the site is not licensed, open_shop() sends the customer to the NetLicensing Shop." src="assets/images/integrations/pluginpass-flow.svg" width="100%" />
</a>

<!-- diagram-text:pluginpass-flow -->
<details style="font-size: 0.8125rem; margin: 0.75rem 0 1.75rem;">
<summary style="display: list-item; cursor: pointer; margin-bottom: 0.5rem;">Text version of this diagram <span style="opacity: 0.7">(click to expand)</span></summary>
<ol>
<li>Your plugin or theme → PluginPass: validate( module )</li>
<li>PluginPass → NetLicensing: validate licensee (site URL as customer number)</li>
<li>NetLicensing → PluginPass: valid, licensing model, expiry</li>
<li>PluginPass → Your plugin or theme: true or false</li>
</ol>
<p><strong>Not licensed</strong></p>
<ol start="5">
<li>Your plugin or theme → PluginPass: open_shop()</li>
<li>PluginPass: sends the customer to the NetLicensing Shop</li>
</ol>
</details>
<!-- /diagram-text:pluginpass-flow -->

Each WordPress site is a [licensee](licensee-services): its name is the customer name and its URL is the customer number, created on the first validation. You can list the sites of a product under *Customers* in the [console](https://ui.netlicensing.io){:target="_blank"}{:rel="noopener"}, see each site's licenses, and change a site's status.

## Set up NetLicensing

1. **Create a vendor account** and open the [console](https://ui.netlicensing.io){:target="_blank"}{:rel="noopener"}.
2. **Add a product** for your plugin or theme, switch *Licensee auto-create* on, and note the product number.
3. **Add a product module** with one of the [licensing models](licensing-models), for example [Subscription](subscription), and create its license templates. Create at least one default free package, which is added when a site is first validated. Note the module number.
4. **Create an API key** under *Settings* with the role *Licensee*. Validation requests come from the customer's WordPress site, so use the key with the least rights.

You now have three values for your code: the product number, the module number and the API key.

## Add PluginPass to your plugin or theme

PluginPass needs WordPress 6.8 or newer and PHP 8.2 or newer. Make your plugin or theme refuse to activate without it, for example from `register_activation_hook`, and offer the customer a link to install or activate PluginPass. The [PluginPass wiki](https://github.com/Labs64/PluginPass/wiki/Integrate-PluginPass){:target="_blank"}{:rel="noopener"} has the complete snippet.

Then validate a module wherever a licensed feature starts:

```php
<?php
$api_key        = 'My NetLicensing API Key';
$product_number = 'My Product Number';
$plugin_folder  = 'my-plugin/my-plugin.php';

$guard = new \PluginPass\Inc\Common\PluginPass_Guard( $api_key, $product_number, $plugin_folder );

if ( $guard->validate( 'PRODUCT_MODULE_NUMBER' ) ) {
    // the site has a valid license for this module
} else {
    $guard->open_shop();
}
```

The `PluginPass_Guard` class offers these methods:

| Method | What it does |
|--------|--------------|
| `validate( $module )` | Returns `true` if the module is licensed on this site, otherwise `false`. With the [Multi-Feature](multi-feature) model, pass the module number and the license template number joined by a dot, such as `PRODUCT_MODULE_NUMBER.FEATURE1` |
| `validation_result( $module )` | Returns the validation result as an array: `valid`, `licensingModel`, `expires`, product module name and number. Without a module it returns every module's result |
| `open_shop()` | Redirects the customer to the NetLicensing Shop to buy or renew a license. Optional arguments set the success and cancel URLs and their link titles |
| `get_shop_url()` | Returns the NetLicensing Shop URL |
| `set_consent()` and `has_consent()` | Store and read the customer's consent to process personal data |

## Consent comes first

You, as the plugin or theme developer, are responsible for collecting your customers' consent to process data with NetLicensing. Until consent is stored, `validate()` sends no request and always returns `false`. Ask once, call `set_consent()`, and PluginPass keeps the consent in the site's database for all later calls. See the [Privacy Center](privacy-center) for what NetLicensing processes.

## Things to know

- **Tested models.** PluginPass is tested with the [Try & Buy](try-n-buy), [Subscription](subscription), [Pay-per-Use](pay-per-use) and [Quota](quota) models, and with [Multi-Feature](multi-feature). The Pricing Table, Rental, Floating and Node-Locked models are not tested with PluginPass yet. [Tell the maintainers your use case](https://github.com/Labs64/PluginPass/issues){:target="_blank"}{:rel="noopener"} if you need one.
- **Deactivating a site.** Set the customer's status to *Inactive* in the console. The plugin on that site can still validate until the *time to live* set under *Settings* expires.
- **Where to look next.** The [PluginPass wiki](https://github.com/Labs64/PluginPass/wiki){:target="_blank"}{:rel="noopener"} has the step-by-step setup with screenshots, a FAQ and the developer guide for local development.

## See also

- [Starter Kits and Plugins](starter-kits)
- [Licensing models](licensing-models)
- [NetLicensing Shop](netlicensing-shop)
- [PHP software licensing](php-software-licensing)
