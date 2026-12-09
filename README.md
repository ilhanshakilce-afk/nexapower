# NexaPower · local catalogue preview

Open index.html directly, or run the following command inside website-preview and visit http://localhost:8000/.

    python3 -m http.server 8000 --bind 127.0.0.1

The 31 HTML pages share a stylesheet and a small script. Use build.py to edit catalogue records, project examples or shared page templates, then run python3 build.py. The browser can display every page without a build step or an internet connection.

## Enquiries

Product and project links prefill the quote form. Submitting a valid form downloads the enquiry to the buyer's device. Email delivery, checkout and payment processing require separate integrations.

## Publication

NexaPower is the preview identity. Product illustrations, example project scopes and illustrative stock photography need client review. Confirm inventory, web embedding rights for Gotham, legal name, service areas, project records, contact and social accounts before publishing. A local build includes noindex. For publication, supply the confirmed HTTPS site origin as SITE_ORIGIN when running build.py to generate canonical URLs, a sitemap and its robots.txt reference. Configure HTTPS on the host and verify the resulting domain in Search Console.

## Art direction

The built-in ImageGen tool generated media/transformer.webp (sage-grey outdoor distribution transformer photographed at a low three-quarter angle) and media/equipment.webp (nine isolated industrial products in a three-by-three studio contact sheet). Images illustrate equipment families. The remaining workshop, grid and civil photographs use the original prototype's Unsplash sources.

See [keyword research](KEYWORD-RESEARCH.md), [SEO planning](SEO-AEO-GEO-PLAN.md) and [design system](DESIGN-SYSTEM.md) for the project brief.
