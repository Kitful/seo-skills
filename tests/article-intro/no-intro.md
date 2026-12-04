# What Is a Canonical Tag and When Does a Store Need One?

## How a canonical tag works

A canonical tag is one line of HTML in a page's head that tells search engines which URL is the main version of that page. When two URLs show the same content, search engines index the canonical one and pass the other's links to it.

```html
<link rel="canonical" href="https://example.com/shoes/trail-runner" />
```

## When a store needs one

A store needs canonical tags when one product can be reached at more than one URL. The usual causes:

- Filter and sort parameters, such as `?color=blue` or `?sort=price`
- Tracking parameters added by ads and emails
- One product listed in two collections

## How to add one

Shopify themes add a canonical tag to every product page by default, so check the theme before adding a second one. On WordPress with WooCommerce, an SEO plugin adds the tag, and you can change its URL per page.

## Mistakes to avoid

Point the tag at a URL that loads, not one that redirects. A 2025 audit by [Harbor Metrics](https://example.com/harbor-audit) of 1,200 store pages found 340 with canonical tags that pointed at redirected URLs.

Use one canonical tag per page. Two tags with different URLs are ignored.

## Check your store for free

LanternSEO scans a store for the canonical mistakes above. [Run a free scan](https://example.com/lantern/scan).
