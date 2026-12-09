# NexaPower | Website redesign handoff

## Assignment from the owner

Redesign the existing Bangladesh electrical supply and engineering website. The owner wants a more premium visual result across the entire site and has given you responsibility for the design. Keep the existing English buyer-facing content, product families, photographs, illustrations and enquiry flow. Use the current implementation as a working baseline. The owner particularly liked the earlier, substantial dark footer. Preserve that direction. The latest request supersedes earlier image-generation ideas: work with the supplied assets.

## Open the actual website first

Open [the homepage HTML](website-preview/index.html). For a browser preview, extract the entire handoff folder, open a terminal there and run:

    python3 -m http.server 8000 --bind 127.0.0.1 --directory website-preview

Then open [the local homepage](http://127.0.0.1:8000/). Each machine runs its own local server. Paths inside this document are relative so the project can travel with the ZIP.

| Inspect | What to look for |
|---|---|
| [Home](website-preview/index.html) | Product-first entry, service discovery, projects and the full footer |
| [Catalogue](website-preview/products/index.html) and [lighting category](website-preview/products/lighting/index.html) | Search, sort, category navigation and scannable product names |
| [Product detail](website-preview/products/lighting/baylight/index.html) | Equipment image, buyer requirements and prefilled pricing enquiry |
| [Services](website-preview/electrical-services/index.html) and [substations](website-preview/electrical-services/substations/index.html) | Scope, equipment, information needed for a quote |
| [Projects](website-preview/projects/index.html) and [example project](website-preview/projects/industrial-substation/index.html) | Filters, case-study hierarchy, visible sample status |
| [Civil works](website-preview/civil-works/index.html) and [About](website-preview/about/index.html) | Supporting construction scope and business background |
| [Quote form](website-preview/contact/index.html) | Prefill, required fields and downloadable enquiry |

## Business and information hierarchy

The owner specified 60% electrical/electronics commodities, 30% electrical engineering and 10% civil work. Use this to decide prominence and order. Product buyers need to find a lighting fixture, tool, soldering supply, sensor or component and request pricing by quantity. Project buyers need to review transformer/substation, HT/LT/PFI panel, lighting, wiring or earthing scope, inspect relevant work and discuss a site. Civil buyers need foundations, cable trenches and utility-room work. Keep these journeys distinct. Their names and actions should make sense without trade jargon outside the technical pages.

## Where to make changes

| File | Responsibility |
|---|---|
| [build.py](website-preview/build.py) | Python standard-library generator. Product, category, service and project data are near the top. Shared templates include save (document/header/layout), site_footer, card, project_card and scope_page. The page-generation blocks compose the individual screens. Change shared markup here. |
| [styles.css](website-preview/styles.css) | Shared Gotham font faces, palette, spacing, layouts, component states, breakpoints, drawer and reduced motion. Start the visual redesign here. |
| [app.js](website-preview/app.js) | Vanilla browser interactions: legacy hash redirects, mobile menu, catalogue search/sort, project filters, enquiry prefill and text-file download. Preserve its element IDs and data attributes or update both sides together. |
| [media](website-preview/media/) and [fonts](website-preview/fonts/) | Local WebP photography, equipment atlas and Gotham WOFFs. Equipment cards use atlas positions tied to product records. Keep the object matched to the correct product. |
| HTML files under website-preview | 31 generated pages served directly to browsers. Editing generated markup alone loses the edit on the next build. |

After editing the generator, run from the handoff root:

    python3 website-preview/build.py

Refresh the local preview. CSS and JS edits take effect on refresh. Keep production settings unset during design review. Local preview pages carry noindex. A production build uses the confirmed HTTPS SITE_ORIGIN to create canonical URLs and a sitemap. All public-facing copy and navigation should remain readable in the initial HTML.

## Design sequence

1. **Establish the art direction.** Inspect the actual homepage, catalogue, product detail and footer at desktop and phone widths. First present two concrete homepage concepts using the same existing image and copy. Show the difference in composition, type scale and product prominence. The owner can choose the direction before the full rollout.
2. **Set the shared system.** Use Gotham, warm ivory, deep forest and restrained brass. Define reusable content widths, gutters, reading measure, type, buttons, links, image crops and focus states. Preserve the opaque mobile drawer. Use the dark footer as a visual reference for the rest of the site.
3. **Design the buying journey first.** Give the catalogue and equipment photography visual priority. In lists, align product names and actions consistently. On detail pages, keep use, quote requirements and the price enquiry easy to find. On mobile, put the product in view early.
4. **Apply the direction to the remaining templates.** Services should read like a scope of work. Projects should read like individual records. Give civil work a clear route from both services and the footer. Keep the footer's grouped catalogue, capabilities and company links, quote action and back-to-top control. Social links require genuine company profiles.
5. **Run the customer journeys and show the owner the result.** Capture actual desktop and mobile screenshots of the home, catalogue, product detail and footer. Include the HTML preview, changed source files and any remaining launch dependencies.

## Acceptance checks

- Check 1440, 1024, 768, 390 and 360 px widths. Verify drawer opening, Escape and focus return, readable card text, unclipped images and no page-level horizontal scrolling. An earlier defect squeezed paragraphs into a 42 px icon column. Check the actual text width when reusing a grid.
- Browse a category, search for a product, sort, open its detail page and follow its pricing link. Check the product name in the form and download a valid enquiry. Filter projects by Civil and Government, then follow a project enquiry. Test keyboard navigation, visible focus, reduced motion, headings and form labels.
- Keep independent page URLs, descriptive internal links, breadcrumbs, one useful main heading and unique titles and descriptions. Use the actual equipment names and buyer questions naturally. Treat the keyword research as preliminary. No ranking or volume figures have been verified.
- NexaPower is the preview brand. Product visuals and project records are illustrative. The brief mentions government electrical work, but specific clients and completion records await verification. Preserve the sample labels. The quote form saves a local file. Email delivery, live inventory, prices, payment and deployment are outside this visual redesign.

## Background supplied by the owner

Read [the original ideation](Website-Ideation.md), [design system](website-preview/DESIGN-SYSTEM.md), [keyword research](website-preview/KEYWORD-RESEARCH.md), [SEO/AEO/GEO plan](website-preview/SEO-AEO-GEO-PLAN.md) and [prototype README](website-preview/README.md). The ZIP also includes Founder-UX-Blueprint.txt, the owner's original taste and UX reference. Its examples from other products give context for visual preferences; the electrical site flows and latest owner requests above define this assignment.
