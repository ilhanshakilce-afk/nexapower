"""Rebuild the local, dependency-free catalogue. SITE_ORIGIN enables launch URLs."""
from pathlib import Path
from html import escape
from urllib.parse import quote, urlsplit
import json, os, posixpath

ROOT = Path(__file__).resolve().parent
ORIGIN = os.getenv('SITE_ORIGIN', '').rstrip('/')
SITE_BASE = '/' + os.getenv('SITE_BASE', '').strip('/') + '/' if os.getenv('SITE_BASE', '').strip('/') else '/'
if ORIGIN and (urlsplit(ORIGIN).scheme != 'https' or not urlsplit(ORIGIN).netloc):
    raise ValueError('Use an absolute HTTPS SITE_ORIGIN')

ICONS = {
    'ur': '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17L17 7M9 7h8v8"/></svg>',
    'left': '<svg class="ico ico-sm" viewBox="0 0 24 24" aria-hidden="true"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>',
    'right': '<svg class="ico ico-sm" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M12 5l7 7-7 7"/></svg>',
    'up': '<svg class="ico ico-sm" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg>',
    'down': '<svg class="ico ico-sm" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M19 12l-7 7-7-7"/></svg>',
    'plus': '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>',
    'chev': '<svg class="ico ico-sm" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 18l6-6-6-6"/></svg>',
    'close': '<svg class="ico ico-sm" viewBox="0 0 24 24" aria-hidden="true"><path d="M18 6L6 18M6 6l12 12"/></svg>',
    'search': '<svg class="ico ico-sm" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>',
    'chevdown': '<svg class="ico ico-sm" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>',
}

CATEGORIES = {
    'lighting': (
        'Industrial lighting',
        'Browse lighting for production floors and commercial buildings. For high bays, floodlights or street lighting, include the mounting height, area to be lit and fixture quantity in your enquiry.'
    ),
    'soldering': (
        'Soldering & assembly',
        'Find soldering irons, bench stations and flux for electronics assembly. For solder paste or manufacturing equipment enquiries, specify the material or production process and the pack size or equipment capacity you need.'
    ),
    'power-tools': (
        'Power tools',
        'Source tools for drilling, grinding, cutting and crimping. Include the material, tool size and preferred power source when requesting a bulk quote.'
    ),
    'sensors': (
        'Sensors',
        'Ask about proximity and photoelectric sensors for machine detection, or sensors for temperature, voltage and current. Include the part number, output type and quantity when available.'
    ),
    'components': (
        'Electrical components',
        'Browse relays, measuring instruments and electrical spares for control panels. For replacement components, share the existing part number and panel schedule so the team can review the requirement.'
    )
}

CATEGORY_TILES = {
    'lighting': 0,
    'soldering': 8,
    'power-tools': 3,
    'sensors': 4,
    'components': 7,
}

# The brief defines product families. Model-specific data is supplied with a quote.
PRODUCTS = [
    ('baylight', 'Industrial LED high bay', 'lighting', 0, 'Lighting for high ceilings in workshops, warehouses and production halls.', 'Mounting height|Required output|Supply voltage'),
    ('floodlight', 'LED floodlight', 'lighting', 1, 'Directional area lighting for yards, building exteriors and work sites.', 'Coverage area|Mounting position|Exposure to weather'),
    ('soldering', 'Soldering iron', 'soldering', 2, 'A hand tool for soldering components and making electrical connections.', 'Temperature control|Tip style|Supply voltage'),
    ('grinder', 'Angle grinder', 'power-tools', 3, 'A handheld power tool for cutting or finishing metal with the appropriate disc.', 'Disc diameter|Power source|Intended material'),
    ('sensor', 'Inductive proximity sensor', 'sensors', 4, 'A non-contact sensor for detecting metal parts in machinery.', 'Sensing distance|Output type|Connector'),
    ('relay', 'Control relay', 'components', 5, 'A switching component for control circuits and electrical panels.', 'Coil voltage|Contact configuration|Socket type'),
    ('flux', 'Soldering flux', 'soldering', 6, 'A soldering consumable for preparing joints during electronics assembly.', 'Flux grade|Pack size|Material compatibility'),
    ('clampmeter', 'Digital clamp meter', 'components', 7, 'A measurement instrument for electrical inspection and maintenance.', 'Measurement range|Safety category|AC or DC measurement'),
    ('station', 'Bench soldering station', 'soldering', 8, 'A temperature-controlled bench setup for electronics repair and production.', 'Iron compatibility|Tip availability|Temperature range')
]

SERVICES = [
    ('substations', 'Substations & transformers', 'Plan substation erection or transformer installation for a new facility or an upgrade. Identify the equipment to be supplied, the installation location and any testing or commissioning required at handover.', 'Transformer capacity|Voltage level|Site layout'),
    ('switchgear', 'HT, LT & PFI panels', 'Enquire about high-tension (HT) panels, low-tension (LT) distribution panels and power factor improvement (PFI) panels. Share the panel board drawing and indicate whether you need fabrication, supply or installation.', 'Panel schedule|Load details|Single-line diagram'),
    ('earthing', 'Earthing & wiring', 'Plan earthing, panel connections and electrical wiring for your site. A single-line diagram (SLD) shows how the supply and distribution boards connect. Include it with the wiring layout when requesting a quote.', 'Drawings|Installation area|Existing system'),
    ('lighting', 'Lighting installation', 'Request lighting installation for production floors, commercial premises, outdoor yards or streets. Include the fixture schedule and indicate which areas must remain in operation during the work.', 'Fixture schedule|Mounting layout|Working hours')
]

PROJECTS = [
    ('industrial-substation', 'Industrial substation upgrade', 'Electrical', 'grid', 'Transformer installation, switchgear and coordination of the electrical package.'),
    ('factory-lighting', 'Production floor lighting', 'Electrical', 'workshop', 'High-bay lighting layout, fixture supply and installation coordination.'),
    ('utility-room', 'Utility room & cable trench', 'Civil', 'civil', 'Utility-room preparation and civil work along the cable route.'),
    ('pfi', 'PFI panel installation', 'Electrical', 'workshop', 'Power factor improvement panel supply and site installation.'),
    ('foundation', 'Transformer foundation', 'Civil', 'civil', 'Equipment plinth and foundation preparation for a substation.'),
    ('protection', 'Earthing & protection', 'Electrical', 'grid', 'Earthing works and coordination with the electrical distribution layout.')
]

PROJECT_CROPS = {
    'industrial-substation': 'crop-substation',
    'factory-lighting': 'crop-lighting',
    'utility-room': 'crop-trench',
    'pfi': 'crop-pfi',
    'foundation': 'crop-foundation',
    'protection': 'crop-protection',
}

PHOTO_ALT = {
    'transformer': 'Illustrative view of an outdoor distribution transformer installation',
    'workshop': 'Illustrative workbench review of electrical drawings, tools and components',
    'grid': 'Illustrative high-voltage overhead transmission towers at dusk',
    'civil': 'Illustrative reinforced concrete foundation and trench preparation on site',
}

NAV = [
    ('', 'Home'),
    ('products', 'Products'),
    ('electrical-services', 'Electrical services'),
    ('projects', 'Projects'),
    ('civil-works', 'Civil works'),
    ('about', 'About')
]

CATEGORY_COUNTS = {slug: sum(1 for p in PRODUCTS if p[2] == slug) for slug in CATEGORIES}

pages = []
route = ''
use_root_base = False


def url(to):
    path, _, query = to.partition('?')
    if use_root_base:
        base_target = SITE_BASE + (path + '/' if path else '')
        return base_target + ('?' + escape(query, quote=True) if query else '')
    rel = posixpath.relpath((path + '/' if path else '') + 'index.html', route or '.')
    return rel + ('?' + escape(query, quote=True) if query else '')


def asset(name):
    if use_root_base:
        return SITE_BASE + name.lstrip('/')
    return posixpath.relpath(name, route or '.')


def link(to, label, cls='action', current=False, icon='ur'):
    cur = ' aria-current="page"' if current else ''
    return f'<a class="{cls}" href="{url(to)}"{cur}><span>{escape(label)}</span>{ICONS[icon]}</a>'


def image(name, alt=None, eager=False):
    resolved_alt = PHOTO_ALT.get(name, '') if alt is None else alt
    return (
        f'<img src="{asset("media/" + name + ".webp")}" '
        f'alt="{escape(resolved_alt)}" '
        f'loading="{"eager" if eager else "lazy"}" decoding="async">'
    )


def photo(name, alt=None, cls=''):
    extra = f' {cls}' if cls else ''
    return f'<div class="photo{extra}">{image(name, alt)}</div>'


def shot(p, label=None):
    if label:
        return f'<span class="shot tile-{p[3]}" role="img" aria-label="{escape(label)}"></span>'
    return f'<span class="shot tile-{p[3]}" aria-hidden="true"></span>'


def card(p):
    slug, name, cat, _, desc, fields = p
    cat_name = CATEGORIES[cat][0]
    spec_line = ' · '.join(fields.split('|')[:2])
    search_terms = f'{name} {cat_name} {fields.replace("|", " ")}'.lower()
    return (
        f'<a class="product-card" data-reveal-item data-record="{escape(name.lower())}" '
        f'data-search="{escape(search_terms)}" href="{url("products/" + cat + "/" + slug)}">'
        f'<span class="shot-frame">{shot(p)}</span>'
        f'<span class="card-body">'
        f'<small>{escape(cat_name)}</small>'
        f'<h3>{escape(name)}</h3>'
        f'<p class="card-meta">{escape(spec_line)}</p>'
        f'<span class="row-action"><span>View product</span>{ICONS["ur"]}</span>'
        f'</span></a>'
    )


def crumbs(items):
    steps = [f'<a href="{url("")}">Home</a>']
    back_target = ('', 'Home')
    for path, label in items:
        if path is not None:
            back_target = (path, label)
            inner = f'<a href="{url(path)}">{escape(label)}</a>'
        else:
            inner = f'<span class="crumb-current" aria-current="page">{escape(label)}</span>'
        steps.append(f'<span class="crumb-step"><span class="crumb-sep" aria-hidden="true">/</span>{inner}</span>')
    back_path, back_label = back_target
    back_html = f'<a class="back-pill" href="{url(back_path)}">{ICONS["left"]}<span>{escape(back_label)}</span></a>'
    return f'<div class="crumb-bar"><nav class="crumbs" aria-label="Breadcrumb">{"".join(steps)}</nav>{back_html}</div>'


def intro(title, desc, parents=(), banner_media=None):
    head_html = (
        crumbs([*parents, (None, title)])
        + f'<div class="intro"><div class="intro-title"><h1>{escape(title)}</h1></div>'
        + f'<p>{escape(desc)}</p></div>'
    )
    if banner_media:
        banner_url = asset('media/' + banner_media + '.webp')
        return f'<section class="page-banner has-photo"><img class="page-banner-bg" src="{escape(banner_url)}" alt="" aria-hidden="true" loading="eager" decoding="async"><div class="page-banner-inner">{head_html}</div></section>'
    return f'<div class="shell">{head_html}</div>'


def cta(title, dest='contact', label='Request a quote', note='Share your product list, quantities or site scope to prepare an enquiry.'):
    return (
        f'<aside class="cta" data-reveal aria-label="Enquiry call to action">'
        f'<div class="cta-copy"><h2>{escape(title)}</h2><p>{escape(note)}</p></div>'
        f'{link(dest, label, "btn")}</aside>'
    )


def direct_desk(context='home'):
    is_proj = context == 'projects'
    default_item = 'Electrical & civil project brief' if is_proj else 'Bulk commodities & electrical enquiry'
    quote_dest = 'contact?kind=Electrical' if is_proj else 'contact?kind=Product'
    eyebrow_left = 'DIRECT PROJECT & SUPPLY DESK' if is_proj else 'DIRECT SUPPLY & PROJECT DESK'
    options = (
        ('Product', 'Product &amp; Bulk Commodities (60%)', not is_proj),
        ('Electrical', 'Electrical Engineering — Substation / HT-LT / PFI (30%)', is_proj),
        ('Civil', 'Supporting Civil Works — Plinth &amp; Trench (10%)', False),
    )
    select_opts = ''.join(
        f'<option value="{val}"{" selected" if sel else ""}>{label}</option>'
        for val, label, sel in options
    )
    ico_phone = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.8 19.8 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.12 4.18 2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.12.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.58 2.81.7A2 2 0 0 1 22 16.92z"/></svg>'
    ico_mail = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>'
    ico_layers = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m12 2 9 5-9 5-9-5 9-5z"/><path d="m3 12 9 5 9-5"/><path d="m3 17 9 5 9-5"/></svg>'
    return f'''<section class="direct-desk" data-reveal aria-label="Direct supply and project enquiry desk">
  <div class="desk-grid">
    <div class="desk-info">
      <p class="desk-eyebrow">{eyebrow_left}</p>
      <h2 class="desk-title">Want To Discuss<br>With Us?</h2>
      <p class="desk-lead">Direct line for industrial electrical commodities, transformer &amp; substation packages, HT/LT/PFI panels, and civil site readiness in Bangladesh.</p>
      <div class="desk-chips">
        <a class="desk-chip" href="{url('contact')}"><span class="desk-chip-ico">{ico_phone}</span><span>Enquiry Desk — <strong>Online Quote Form (Preview)</strong></span></a>
        <a class="desk-chip" href="{url('products')}"><span class="desk-chip-ico">{ico_mail}</span><span>Scope Split — <strong>60% Goods · 30% Elec · 10% Civil</strong></span></a>
        <a class="desk-chip" href="{url('simulator')}"><span class="desk-chip-ico">{ico_layers}</span><span>Preview — <strong>8-Device Mobile Simulator</strong></span></a>
      </div>
      <hr class="desk-rule">
      <p class="desk-channels-label">DIRECT CAPABILITY CHANNELS</p>
      <div class="desk-channels">
        <a class="desk-channel-btn" href="{url('products')}" title="Electrical products catalogue" aria-label="Browse electrical products">{ico_layers}</a>
        <a class="desk-channel-btn" href="{url('electrical-services')}" title="Electrical engineering services" aria-label="Electrical engineering services">{ICONS['ur']}</a>
        <a class="desk-channel-btn" href="{url('projects')}" title="Project portfolio" aria-label="View project portfolio">{ICONS['right']}</a>
        <a class="desk-channel-btn" href="{url('contact')}" title="Itemised RFQ form" aria-label="Open itemised quote form">{ico_mail}</a>
      </div>
    </div>
    <div class="desk-form-wrap">
      <p class="desk-eyebrow">BULK SUPPLY COMMISSION &amp; PROJECT DIALOGUE</p>
      <h3 class="desk-dialogue"><strong>Let’s Talk.</strong> Don’t hesitate to <strong>reach out and share</strong> details about your project.</h3>
      <form class="desk-form" data-enquiry-form>
        <input type="hidden" name="item" value="{escape(default_item)}">
        <label class="desk-field"><span class="sr-only">Your Name</span><input name="name" type="text" autocomplete="name" required placeholder="Your Name"></label>
        <label class="desk-field"><span class="sr-only">Email</span><input name="email" type="email" autocomplete="email" required placeholder="Email"></label>
        <label class="desk-field desk-select-wrap"><span class="sr-only">Project Scope</span><select name="kind">{select_opts}</select>{ICONS['chevdown']}</label>
        <label class="desk-field"><span class="sr-only">Project Details</span><textarea name="details" rows="2" required placeholder="Project Details (Product qty, kVA rating, or site scope...)"></textarea></label>
        <div class="desk-actions">
          <button type="submit" class="desk-pill-primary"><span>Send Project Brief</span>{ICONS['ur']}</button>
          <a class="desk-pill-secondary" href="{url(quote_dest)}"><span class="desk-badge">RFQ SPEC</span><span>Configure Itemised Product &amp; Engineering Quote</span>{ICONS['ur']}</a>
        </div>
        <p class="desk-status" role="status" aria-live="polite"></p>
      </form>
    </div>
  </div>
</section>'''


def cookie_dock(is_modal=True):
    title_tag = 'h2' if is_modal else 'h1'
    title_id = 'cookie-gate-title' if is_modal else 'cookie-page-title'
    policy_ctrl = (
        f'<a class="cookie-policy-link" href="{url("cookies")}">Read Full Cookie Policy {ICONS["ur"]}</a>'
        if is_modal
        else '<button type="button" class="cookie-policy-link" style="background:none;border:0;padding:0;cursor:pointer;" data-cookie-reset>Reset First-Visit Popup</button>'
    )
    panel_id = '' if is_modal else ' id="cookie-page-panel"'
    return f'''<div class="cookie-dock"{panel_id}>
  <div class="cookie-dock-top">
    <p class="desk-eyebrow" style="margin:0;">NexaPower · Cookie Preferences</p>
    <span class="cookie-pill-tag">Zero Ad Tracking</span>
  </div>
  <{title_tag} class="cookie-heading" id="{title_id}">Your privacy, clearly configured.</{title_tag}>
  <p class="cookie-desc">Choose how NexaPower stores lightweight interface preferences on this browser. You can change these choices anytime from the footer.</p>
  <div class="cookie-toggles">
    <label class="cookie-toggle-card">
      <div><strong>Essential Storage</strong><span class="cookie-sub">Theme &amp; core routing</span></div>
      <span class="cookie-switch"><input type="checkbox" checked disabled aria-label="Essential storage (always active)"><span class="cookie-slider"></span></span>
    </label>
    <label class="cookie-toggle-card">
      <div><strong>Analytics Cookies</strong><span class="cookie-sub">Optional site speed stats</span></div>
      <span class="cookie-switch"><input type="checkbox" data-cookie-analytics aria-label="Toggle optional analytics cookies"><span class="cookie-slider"></span></span>
    </label>
  </div>
  <div class="cookie-foot">
    {policy_ctrl}
    <div class="cookie-btns">
      <button type="button" class="cookie-btn-ghost" data-cookie-reject>Reject Optional</button>
      <button type="button" class="cookie-btn-solid" data-cookie-accept><span>Accept &amp; Continue</span>{ICONS['ur']}</button>
    </div>
  </div>
  <p class="cookie-status" role="status" aria-live="polite"></p>
</div>'''


def footer_group(heading, entries):
    items = []
    for path, label in entries:
        current = ' aria-current="page"' if route == path else ''
        items.append(f'<li><a href="{url(path)}"{current}>{escape(label)}</a></li>')
    return f'<nav aria-label="Footer {escape(heading)}"><h2>{escape(heading)}</h2><ul>{"".join(items)}</ul></nav>'


def site_footer(brand):
    catalogue = footer_group('Catalogue', [('products/' + slug, data[0]) for slug, data in CATEGORIES.items()])
    capabilities = footer_group('Capabilities', [
        *[('electrical-services/' + slug, title) for slug, title, _, _ in SERVICES],
        ('civil-works', 'Civil works')
    ])
    company = footer_group('Connect', [
        ('about', 'About NexaPower'),
        ('projects', 'Project portfolio'),
        ('contact', 'Contact & enquiries'),
        ('cookies', 'Cookie preferences')
    ])
    return f'''<footer class="site-footer" id="footer">
      <div class="footer-inner">
        <div class="footer-directory">
          <div class="footer-identity">{brand}
            <p>An engineering and industrial supply practice focused on reliable electrical equipment, substation packages and supporting civil works in Bangladesh.</p>
            {link('contact', 'Request a quote', 'footer-quote', current=(route == 'contact'))}
          </div>
          {catalogue}{capabilities}{company}
        </div>
        <div class="footer-base">
          <div class="footer-base-links">
            <a href="{url('products')}">Products</a>
            <a href="{url('electrical-services')}">Electrical services</a>
            <a href="{url('projects')}">Projects</a>
            <a href="#top"><span>Back to top</span>{ICONS['up']}</a>
          </div>
          <small>© NexaPower <span>·</span> Catalogue preview · Bangladesh</small>
        </div>
      </div>
    </footer>'''


def nav_links(for_drawer=False):
    out = []
    for path, label in NAV:
        classes = []
        if path and route.startswith(path + '/'):
            classes.append('ancestor')
        cls_attr = f' class="{" ".join(classes)}"' if classes else ''
        cur_attr = ' aria-current="page"' if route == path else ''
        tail = ICONS['chev'] if for_drawer else ''
        out.append(f'<a href="{url(path)}"{cls_attr}{cur_attr}><span>{escape(label)}</span>{tail}</a>')
    return ''.join(out)


def save(title, desc, content, og_media='transformer', out_path=None):
    if out_path is None:
        pages.append(route)
    drawer_nav = nav_links(for_drawer=True)
    mark = '<span class="mark" aria-hidden="true">N</span><span>NexaPower</span>'
    if ORIGIN:
        canonical = ORIGIN + '/' + (route + '/' if route else '')
        og_img = ORIGIN + '/media/' + og_media + '.webp'
        extra = (
            f'<link rel="canonical" href="{escape(canonical)}">'
            f'<meta property="og:url" content="{escape(canonical)}">'
            f'<meta property="og:image" content="{escape(og_img)}">'
        )
    else:
        extra = f'<meta name="robots" content="noindex,follow"><meta property="og:image" content="{asset("media/" + og_media + ".webp")}">'
    brand = f'<a class="brand" href="{url("")}" aria-label="NexaPower home">{mark}</a>'
    is_contact = (route == 'contact')
    products_url = url('products')

    # Minimal 2-zone glass header: far-left brand, right Contact + Menu pill + Search circle + Theme
    contact_cur = ' aria-current="page"' if is_contact else ''

    # 4 Architectural Menu Columns matching Sanmar's full-height vertical grid
    menu_columns = [
        (
            'Lighting & Tools',
            'products/lighting',
            [
                ('products/lighting', 'Industrial lighting'),
                ('products/lighting/baylight', 'Industrial LED high bay'),
                ('products/lighting/floodlight', 'LED floodlight'),
                ('products/power-tools', 'Power tools'),
                ('products/power-tools/grinder', 'Angle grinder'),
            ]
        ),
        (
            'Soldering & Assembly',
            'products/soldering',
            [
                ('products/soldering', 'All soldering supplies'),
                ('products/soldering/soldering', 'Soldering iron'),
                ('products/soldering/flux', 'Soldering flux'),
                ('products/soldering/station', 'Bench soldering station'),
            ]
        ),
        (
            'Sensors & Spares',
            'products/components',
            [
                ('products/sensors', 'Industrial sensors'),
                ('products/sensors/sensor', 'Inductive proximity sensor'),
                ('products/components', 'Electrical components'),
                ('products/components/relay', 'Control relay'),
                ('products/components/clampmeter', 'Digital clamp meter'),
            ]
        ),
        (
            'Engineering & Civil',
            'electrical-services',
            [
                ('electrical-services', 'Electrical services'),
                ('electrical-services/substations', 'Substations & transformers'),
                ('electrical-services/switchgear', 'HT, LT & PFI panels'),
                ('electrical-services/earthing', 'Earthing & wiring'),
                ('civil-works', 'Supporting civil works'),
            ]
        ),
    ]
    cols_html = ''.join(
        f'<div class="menu-col" data-menu-col>'
        f'<div class="menu-col-head">'
        f'<a class="menu-col-title" href="{url(col_path)}">{escape(col_title)}</a>'
        f'<button type="button" class="menu-circle-btn" data-col-toggle aria-expanded="true" aria-label="Toggle {escape(col_title)} links">{ICONS["chevdown"]}</button>'
        f'</div>'
        f'<ul class="menu-col-list">'
        + ''.join(f'<li><a href="{url(item_path)}">{escape(item_label)}</a></li>' for item_path, item_label in col_items)
        + '</ul></div>'
        for col_title, col_path, col_items in menu_columns
    )

    html = f'''<!doctype html>
<html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="dark light">
<title>{escape(title)} | NexaPower</title><meta name="description" content="{escape(desc)}">{extra}
<meta property="og:type" content="website"><meta property="og:title" content="{escape(title)} | NexaPower"><meta property="og:description" content="{escape(desc)}">
<link rel="icon" href="{asset("favicon.svg")}"><link rel="stylesheet" href="{asset("styles.css")}"><script defer src="{asset("app.js")}"></script></head>
<body><a class="skip" href="#main">Skip to content</a>
<header id="top" tabindex="-1"><div class="bar">
  <div class="header-brand">{brand}</div>
  <div class="header-controls">
    <a class="header-link" href="{url("contact")}"{contact_cur}>Contact</a>
    <button type="button" class="menu-pill" id="menu" aria-label="Open navigation" aria-controls="drawer" aria-expanded="false"><span>Menu</span><span class="menu-bars" aria-hidden="true"><span></span><span></span><span></span></span></button>
    <button type="button" class="search-circle" id="search-toggle" aria-label="Search equipment" aria-expanded="false" aria-controls="header-search-pop">{ICONS['search']}</button>
    <button type="button" class="theme-toggle" id="theme-toggle" aria-pressed="true" aria-label="Toggle dark or light surface"><span class="theme-label">Dark</span><span class="toggle-track" aria-hidden="true"><span class="toggle-knob"></span></span></button>
  </div>
</div>
<div class="header-search-pop" id="header-search-pop" hidden>
  <form class="header-search-form" action="{products_url}" method="get">
    <input type="search" name="q" id="header-search-input" placeholder="Search industrial lighting, soldering, sensors or tools..." aria-label="Search equipment">
    <button type="submit" class="btn">Search</button>
  </form>
</div></header>
<dialog id="drawer" aria-label="Site navigation"><div class="sanmar-menu">
  <div class="sanmar-cols">{cols_html}</div>
  <aside class="sanmar-rail">
    <div class="sanmar-rail-top">
      <div class="sanmar-rail-brand">{brand}</div>
      <button type="button" id="close" class="rail-close-circle" aria-label="Close navigation">{ICONS['close']}</button>
    </div>
    <form class="drawer-search" action="{products_url}" method="get"><input type="search" name="q" placeholder="Search equipment" aria-label="Search equipment"><button type="submit">Find</button></form>
    <nav aria-label="Full menu">{drawer_nav}</nav>
    <div class="sanmar-rail-foot">
      {link('contact', 'Request a quote', 'rail-quote', current=is_contact)}
      <small>© NexaPower · Bangladesh</small>
    </div>
  </aside>
</div></dialog>
<main id="main" tabindex="-1">{content}</main>
{site_footer(brand)}
<dialog id="cookie-gate" class="cookie-gate" aria-labelledby="cookie-gate-title">{cookie_dock(True)}</dialog>
</body></html>'''
    dest = out_path if out_path is not None else (ROOT / route / 'index.html')
    dest.parent.mkdir(exist_ok=True, parents=True)
    dest.write_text(html)


def rows(entries):
    items = []
    for idx, entry in enumerate(entries, 1):
        path, title, description, *rest = entry
        tags = rest[0] if rest else ()
        tag_html = ''
        if tags:
            tag_html = '<div class="row-tags">' + ''.join(f'<span class="row-tag">{escape(t)}</span>' for t in tags) + '</div>'
        items.append(
            f'<a href="{url(path)}">'
            f'<span class="row-index">{idx:02d}</span>'
            f'<div class="row-copy"><h3>{escape(title)}</h3><p>{escape(description)}</p>{tag_html}</div>'
            f'{ICONS["ur"]}</a>'
        )
    return '<div class="rows">' + ''.join(items) + '</div>'


def project_card(p, index=None):
    slug, title, kind, pic, desc = p
    crop = PROJECT_CROPS.get(slug, '')
    prefix = f'{index:02d} · ' if index is not None else ''
    return (
        f'<a data-kind="{escape(kind)}" data-reveal-item class="case" href="{url("projects/" + slug)}">'
        f'{photo(pic, PHOTO_ALT.get(pic, ""), crop)}'
        f'<div class="case-body">'
        f'<div class="case-meta"><small>{escape(prefix + kind)}</small><span class="sample-pill">Illustrative scope</span></div>'
        f'<h3>{escape(title)}</h3>'
        f'<p class="case-desc">{escape(desc)}</p>'
        f'<span class="row-action"><span>Inspect scope</span>{ICONS["ur"]}</span>'
        f'</div></a>'
    )


# 1. Homepage (Shanta Holdings Architectural Cadence + Top 25 Craft + 60/30/10 Hierarchy)
spotlight_slides = [
    {
        'eyebrow': 'Featured scope · Electrical',
        'sub': 'Substations & power distribution',
        'title': 'Substation & transformer supply',
        'desc': 'Plan transformer installation, HT/LT switchgear integration and handover testing for industrial facilities.',
        'href': url('electrical-services/substations'),
        'linkLabel': 'View substation scope',
        'bg': asset('media/transformer.webp'),
        'inset': asset('media/grid.webp'),
        'insetTag': 'Grid & HV',
        'insetLabel': 'Substation package'
    },
    {
        'eyebrow': 'Featured scope · Switchgear',
        'sub': 'Power control & correction',
        'title': 'HT, LT & PFI panels',
        'desc': 'Fabrication, supply and site installation of distribution boards and power factor improvement panels.',
        'href': url('electrical-services/switchgear'),
        'linkLabel': 'View panel scope',
        'bg': asset('media/grid.webp'),
        'inset': asset('media/workshop.webp'),
        'insetTag': 'Drawings',
        'insetLabel': 'Single-line & schedules'
    },
    {
        'eyebrow': 'Featured scope · Lighting',
        'sub': 'Production & yard illumination',
        'title': 'Industrial lighting supply',
        'desc': 'High-bay fixtures, floodlights and coordinated installation schedules for warehouses and production lines.',
        'href': url('products/lighting'),
        'linkLabel': 'Browse lighting',
        'bg': asset('media/workshop.webp'),
        'inset': asset('media/transformer.webp'),
        'insetTag': '60% Supply',
        'insetLabel': 'Bulk quantity pricing'
    },
    {
        'eyebrow': 'Featured scope · Civil',
        'sub': 'Site readiness',
        'title': 'Foundations & cable trenches',
        'desc': 'Transformer plinths, equipment foundations, switchgear utility rooms and protected cable trenching.',
        'href': url('civil-works'),
        'linkLabel': 'View civil scope',
        'bg': asset('media/civil.webp'),
        'inset': asset('media/transformer.webp'),
        'insetTag': '10% Civil',
        'insetLabel': 'Plinths & trenches'
    }
]

hero = f'''<section class="shanta-hero">
  <div class="hero-wordmark-row">
    <p class="hero-statement">powering standards</p>
    <p class="hero-location">Engineering &amp; supply · Bangladesh</p>
  </div>
  <div class="hero-stage">
    {image('transformer', 'Illustrative view of an outdoor distribution transformer', True)}
    <div class="hero-stage-caption">
      <div class="hero-stage-copy">
        <h1>Electrical supply &amp; engineering<span style="color:var(--olive)">.</span></h1>
        <p>Source industrial equipment or plan the electrical and civil work behind your next installation.</p>
      </div>
      <div class="hero-stage-actions">
        {link('products', 'Browse products', 'btn')}
        <a class="dot-link" href="{url('projects')}">View projects</a>
      </div>
    </div>
  </div>
  <div class="pillar-bento" aria-label="Primary business pillars">
    <div class="bento-grid" data-reveal-group>
      <div class="bento-primary" data-reveal-item>
        <div class="bento-primary-top">
          <p class="pillar-eyebrow">01 · Commodities — 60% Focus</p>
          <h2>Industrial equipment, lighting &amp; tools</h2>
          <p class="bento-desc">Direct bulk supply for production lighting, soldering irons, flux, power tools, relays and industrial sensors.</p>
        </div>
        <div class="bento-primary-foot">
          <div class="bento-tags">
            <span>9 Core Families</span>
            <span>Bulk RFQ Pricing</span>
          </div>
          {link('products', 'Explore Catalogue', 'btn')}
        </div>
      </div>
      <div class="bento-stack">
        <a class="bento-card" data-reveal-item href="{url('electrical-services')}">
          <div class="bento-card-head">
            <div>
              <p class="pillar-eyebrow">02 · Electrical Engineering — 30%</p>
              <h3>Substations, HT/LT &amp; PFI panels</h3>
            </div>
            {ICONS['ur']}
          </div>
          <p class="bento-desc">Transformer erection, switchgear fabrication, SLD wiring and site earthing.</p>
        </a>
        <a class="bento-card is-compact" data-reveal-item href="{url('civil-works')}">
          <div>
            <p class="pillar-eyebrow">03 · Site Infrastructure — 10%</p>
            <h3>Foundations, plinths &amp; cable trenches</h3>
          </div>
          {ICONS['ur']}
        </a>
      </div>
    </div>
  </div>
</section>'''

commodities_cards = ''.join(
    f'<a class="biz-card" data-reveal-item href="{url("products/" + k)}">'
    f'<span class="biz-visual tile-{CATEGORY_TILES[k]}" aria-hidden="true"></span>'
    f'<span class="biz-plus" aria-hidden="true">{ICONS["plus"]}</span>'
    f'<div class="biz-caption"><span>{CATEGORY_COUNTS[k]} product{"" if CATEGORY_COUNTS[k] == 1 else "s"}</span><h3>{escape(v[0])}</h3></div>'
    f'</a>'
    for k, v in CATEGORIES.items()
)

commodities_band = f'''<section class="commodities-band" aria-label="Product families">
  <div class="band-top">
    <div><h2>Equipment families</h2></div>
    {link('products', 'View all products')}
  </div>
  <div class="overlap-title-wrap"><p class="display-outline" aria-hidden="true">COMMODITIES</p></div>
  <div class="business-strip" data-reveal-group>{commodities_cards}</div>
</section>'''

spotlight_dashes = ''.join(
    f'<button type="button" class="dash-btn" data-slide-index="{idx}" aria-label="Show featured scope {idx + 1}" aria-pressed="{str(idx == 0).lower()}"></button>'
    for idx in range(len(spotlight_slides))
)

first_slide = spotlight_slides[0]
spotlight_band = f'''<section class="spotlight-band" id="spotlight" data-slides="{escape(json.dumps(spotlight_slides))}" aria-label="Featured engineering scope">
  <div class="spotlight-bg"><img id="spotlight-bg" src="{escape(first_slide['bg'])}" alt="Featured engineering installation" decoding="async"></div>
  <div class="spotlight-inner">
    <div class="spotlight-copy" id="spotlight-copy">
      <p class="spotlight-eyebrow" id="spotlight-eyebrow">{escape(first_slide['eyebrow'])}</p>
      <p class="spotlight-sub" id="spotlight-sub">{escape(first_slide['sub'])}</p>
      <h2 id="spotlight-title">{escape(first_slide['title'])}</h2>
      <p id="spotlight-desc">{escape(first_slide['desc'])}</p>
      <a class="dot-link" id="spotlight-link" href="{escape(first_slide['href'])}">{escape(first_slide['linkLabel'])}</a>
      <div class="spotlight-controls">
        <button type="button" class="arrow-btn" id="spotlight-prev" aria-label="Previous scope">{ICONS['left']}</button>
        <button type="button" class="arrow-btn" id="spotlight-next" aria-label="Next scope">{ICONS['right']}</button>
        <div class="dash-track">{spotlight_dashes}</div>
      </div>
    </div>
    <div class="spotlight-inset" id="spotlight-inset-card">
      <img id="spotlight-inset" src="{escape(first_slide['inset'])}" alt="Supporting technical overview" decoding="async">
      <div class="spotlight-inset-meta"><strong id="spotlight-inset-tag">{escape(first_slide['insetTag'])}</strong><span id="spotlight-inset-label">{escape(first_slide['insetLabel'])}</span></div>
    </div>
  </div>
</section>'''

service_pills = ''.join(
    f'<a class="service-pill" href="{url("electrical-services/" + s)}"><span>{escape(t)}</span>{ICONS["ur"]}</a>'
    for s, t, _, _ in SERVICES
)

connect_split = f'''<section class="connect-split" data-reveal aria-label="Engineering and civil capabilities">
  <div class="connect-left">
    <h2 class="connect-title">Engineering<br>Services</h2>
    <div class="connect-stack">
      <a class="connect-item" href="{url('electrical-services')}">
        <div>
          <h3>Electrical installation</h3>
          <p>Substations, distribution transformers, HT/LT &amp; PFI panels, earthing, SLD wiring and industrial lighting packages.</p>
        </div>
        {ICONS['ur']}
      </a>
      <a class="connect-item" href="{url('civil-works')}">
        <div>
          <h3>Supporting civil works</h3>
          <p>Transformer plinths, substation foundations, cable trenches and utility-room construction coordinated with site installation.</p>
        </div>
        {ICONS['ur']}
      </a>
    </div>
    <div class="service-quicklinks" aria-label="Specific electrical services">{service_pills}</div>
  </div>
  <div class="connect-right">{image('workshop', 'Illustrative workbench review of electrical drawings, tools and components')}</div>
</section>'''

save(
    'Electrical products & engineering in Bangladesh',
    'Explore electrical products, transformer and substation services, and supporting civil works in Bangladesh.',
    hero
    + commodities_band
    + f'<section class="home-catalog"><div class="section-head"><div><h2>Equipment for the job</h2><p class="section-sub">Inspect key items across lighting, power tools, soldering and industrial sensors.</p></div>{link("products", "Browse full catalogue")}</div><div class="cards featured" data-reveal-group>'
    + ''.join(card(PRODUCTS[i]) for i in [0, 3, 2, 4])
    + '</div></section>'
    + spotlight_band
    + connect_split
    + '<section class="block"><div class="section-head"><div><h2>Project portfolio</h2></div>'
    + link('projects', 'View all projects')
    + '</div><div class="overlap-title-wrap"><p class="display-outline" aria-hidden="true">PORTFOLIO</p></div><div class="cases" data-reveal-group>'
    + ''.join(project_card(p, idx) for idx, p in enumerate(PROJECTS[:3], 1))
    + '</div></section>'
    + direct_desk('home'),
    og_media='transformer'
)

# 2. Product Catalogue & Category Pages
for category in [None, *CATEGORIES]:
    route = 'products' + ('/' + category if category else '')
    title, description = (
        CATEGORIES[category]
        if category
        else ('Electrical products', 'Browse equipment by application, compare product details and request pricing for a single item or a bulk order.')
    )
    subset = [p for p in PRODUCTS if category is None or p[2] == category]
    filter_entries = [('products', 'All products', len(PRODUCTS))] + [
        ('products/' + k, v[0], CATEGORY_COUNTS[k]) for k, v in CATEGORIES.items()
    ]
    filters = ''.join(
        f'<a href="{url(path)}"'
        + (' aria-current="page"' if path == route else '')
        + f'><span>{escape(name)}</span><span class="filter-count">{cnt}</span></a>'
        for path, name, cnt in filter_entries
    )
    plural = '' if len(subset) == 1 else 's'
    save(
        title + ' in Bangladesh',
        description,
        intro(title, description, [('products', 'Products')] if category else [], banner_media='transformer')
        + '<div class="taupe-bar-wrap"><div class="taupe-bar"><div class="tools"><label>Find a product<input type="search" id="search" placeholder="Search by product or category"></label><label>Sort by<select id="sort"><option>Featured</option><option>Name A–Z</option></select></label></div></div></div>'
        + f'<div class="catalog"><aside class="catalog-rail"><h2>Categories</h2><nav class="filters" aria-label="Product categories">{filters}</nav></aside>'
        + f'<section class="catalog-main" aria-label="Catalogue products"><div class="results-meta"><p class="count" id="count" role="status">{len(subset)} product{plural}</p></div>'
        + f'<div class="cards results" data-reveal-group>{"".join(card(p) for p in subset)}</div>'
        + '<p id="empty" class="empty-box" hidden>No matching products. Try a different name or browse another category.</p></section></div>'
        + direct_desk('products'),
        og_media='equipment'
    )

# 3. Product Detail Pages
for p in PRODUCTS:
    slug, title, cat, _, desc, fields = p
    route = 'products/' + cat + '/' + slug
    parent = 'products/' + cat
    cat_title = CATEGORIES[cat][0]
    spec_items = ''.join(
        f'<li><span class="spec-num">{idx:02d}</span><span>{escape(f)}</span></li>'
        for idx, f in enumerate(fields.split('|'), 1)
    )
    related = sorted([x for x in PRODUCTS if x != p], key=lambda x: x[2] != cat)[:4]
    save(
        title + ' in Bangladesh',
        desc,
        crumbs([('products', 'Products'), (parent, cat_title), (None, title)])
        + f'<section class="detail"><div class="product-plate">{shot(p, "Illustrative studio view of " + title)}<div class="plate-caption"><span>{escape(cat_title)}</span><span>Quote by quantity</span></div></div>'
        + f'<div class="detail-copy"><p class="eyebrow-note">{escape(cat_title)}</p><h1>{escape(title)}</h1><p class="lead">{escape(desc)}</p>'
        + f'<div class="spec-box"><h2 class="sub">Details for your quote</h2><ul class="spec-list">{spec_items}</ul></div>'
        + '<p class="quote-hint">Include your preferred model and quantity to confirm price and availability.</p>'
        + f'<div class="actions">{link("contact?kind=Product&item=" + quote(title), "Request product pricing", "btn")}{link(parent, "More in " + cat_title)}</div>'
        + '</div></section>'
        + '<section class="block"><div class="section-head"><div><h2>Related equipment</h2></div>'
        + link('products', 'All products')
        + '</div><div class="cards featured" data-reveal-group>'
        + ''.join(card(x) for x in related)
        + '</div></section>',
        og_media='equipment'
    )

# 4. Electrical Services Index
route = 'electrical-services'
description = 'Explore the installation scope for transformers, switchgear, lighting, earthing and site wiring.'
save(
    'Electrical engineering services in Bangladesh',
    description,
    intro('Electrical services', description, banner_media='transformer')
    + '<section class="feature service-index"><div class="feature-visual">'
    + photo('transformer')
    + '<div class="visual-caption"><strong>Distribution &amp; industrial packages</strong><span>Supply, erection &amp; handover</span></div></div>'
    + '<div class="feature-content"><h2 class="sub">Scope of electrical works</h2>'
    + rows([
        *[(f'electrical-services/{s}', t, d, tuple(f.split('|'))) for s, t, d, f in SERVICES],
        ('civil-works', 'Supporting civil works', 'Plan transformer plinths, substation foundations, cable trenches and utility rooms alongside electrical installation.', ('Foundations & plinths', 'Cable trenches', 'Switchgear rooms'))
    ])
    + '</div></section>'
    + cta('Discuss your electrical package', 'contact?kind=Electrical', 'Prepare a project enquiry', 'Share single-line diagrams, load schedules or site location details to begin a scope review.'),
    og_media='transformer'
)


def scope_page(title, desc, pic, parent, typ, items):
    checklist = ''.join(
        f'<li><span class="spec-num">{idx:02d}</span><span>{escape(x)}</span></li>'
        for idx, x in enumerate(items, 1)
    )
    extra_route = link('civil-works', 'Supporting civil works') if typ == 'Electrical' else link('electrical-services', 'Electrical services')
    return (
        intro(title, desc, parent, banner_media=pic)
        + f'<section class="scope">{photo(pic)}'
        + f'<div class="scope-body"><h2>What to share</h2>'
        + f'<ul class="spec-list">{checklist}</ul>'
        + f'<div class="actions">{link("contact?kind=" + typ + "&item=" + quote(title), "Prepare a project enquiry", "btn")}{extra_route}</div>'
        + '</div></section>'
    )


# 5. Individual Electrical Service Scope Pages
for slug, title, desc, fields in SERVICES:
    route = 'electrical-services/' + slug
    media_key = 'transformer' if slug == 'substations' else 'workshop'
    save(
        title + ' in Bangladesh',
        desc,
        scope_page(title, desc, media_key, [('electrical-services', 'Electrical services')], 'Electrical', fields.split('|'))
        + cta('Explore electrical project scopes', 'projects', 'View projects', 'Inspect illustrative project records covering substations, panels, lighting and protection.'),
        og_media=media_key
    )

# 6. Civil Works
route = 'civil-works'
save(
    'Civil works for electrical projects',
    'Foundations, cable trenches and utility rooms for electrical installations.',
    scope_page(
        'Civil works',
        'Plan transformer plinths and substation foundations, cable trenches, switchgear rooms or a standalone civil package. Share the site drawings and identify where the civil work meets the electrical installation.',
        'civil',
        [],
        'Civil',
        [
            'Foundation layout and equipment dimensions',
            'Cable route, trench length and site access',
            'Utility-room drawings and preferred schedule'
        ]
    )
    + cta('Review civil project examples', 'projects?filter=Civil', 'View civil projects', 'Filter the project portfolio to inspect illustrative foundation, utility-room and trench scopes.'),
    og_media='civil'
)

# 7. Projects Portfolio
route = 'projects'
filter_buttons = ''.join(
    f'<button type="button" data-filter="{k}" aria-pressed="{str(k == "All").lower()}">{k}</button>'
    for k in ['All', 'Electrical', 'Civil', 'Government']
)
save(
    'Electrical & civil project portfolio',
    'Explore illustrative project scopes covering industrial electrical installation and supporting civil work.',
    intro('Project portfolio', 'Explore sample scopes for electrical and civil work. These examples illustrate how a project can be documented.', banner_media='grid')
    + f'<div class="taupe-bar-wrap"><div class="taupe-bar"><div class="filters inline" role="group" aria-label="Filter projects">{filter_buttons}</div></div></div>'
    + '<section class="shell block" aria-label="Project records">'
    + '<div class="results-meta"><p role="status" class="count" id="project-count">6 project examples</p></div>'
    + '<div class="cases compact" data-reveal-group>'
    + ''.join(project_card(p, idx) for idx, p in enumerate(PROJECTS, 1))
    + '</div>'
    + '<div id="no-projects" class="empty-box" hidden><p>For government electrical work enquiries, share the tender reference, schedule of items and project location.</p><div class="actions" style="margin-top:14px">'
    + link('contact?kind=Electrical&item=Government%20electrical%20works', 'Prepare a government project enquiry', 'btn')
    + '</div></div></section>'
    + direct_desk('projects'),
    og_media='grid'
)

# 8. Individual Project Record Pages
for idx, (slug, title, kind, pic, desc) in enumerate(PROJECTS, 1):
    route = 'projects/' + slug
    crop = PROJECT_CROPS.get(slug, '')
    save(
        title + ' | Project scope',
        desc,
        crumbs([('projects', 'Projects'), (None, title)])
        + f'<section class="detail case-detail"><div class="detail-copy"><p class="eyebrow-note">{escape(kind)} works · Illustrative scope</p><h1>{escape(title)}</h1><p class="lead">{escape(desc)}</p>'
        + '<h2 class="sub">Record overview</h2>'
        + f'<div class="record-grid"><div class="record-cell"><span>Record ID</span><strong>Example {idx:02d}</strong></div><div class="record-cell"><span>Discipline</span><strong>{escape(kind)} works</strong></div><div class="record-cell"><span>Status</span><strong>Illustrative scope</strong></div><div class="record-cell"><span>Enquiry basis</span><strong>Site drawings &amp; schedule</strong></div></div>'
        + '<p class="quote-hint">For a similar project, include the site location, drawings and the work you want covered.</p>'
        + f'<div class="actions">{link("contact?kind=" + kind + "&item=" + quote(title), "Discuss a similar project", "btn")}{link("projects", "All project records")}</div>'
        + f'</div>{photo(pic, PHOTO_ALT.get(pic, ""), crop)}</section>',
        og_media=pic
    )

# 9. About Page
route = 'about'
save(
    'About the electrical supply & engineering business',
    'Learn how the catalogue, engineering services and project portfolio support equipment and project enquiries.',
    intro(
        'About NexaPower',
        'NexaPower supplies electrical and electronics products and undertakes electrical and civil work in Bangladesh. Its electrical experience includes government work. Buyers can enquire about individual items, bulk quantities or installation packages.',
        banner_media='workshop'
    )
    + '<section class="feature"><div class="feature-visual">'
    + photo('workshop')
    + '<div class="visual-caption"><strong>Supply, installation &amp; civil support</strong><span>Bangladesh operations preview</span></div></div>'
    + '<div class="feature-content"><h2>How we can help</h2>'
    + rows([
        ('products', 'Equipment supply', 'Find tools, lighting, controls and assembly supplies for your specification.', ('Lighting & tools', 'Soldering & flux', 'Sensors & relays')),
        ('electrical-services', 'Engineering enquiries', 'Share your drawings, equipment schedule and installation scope.', ('Substations', 'HT/LT & PFI panels', 'Earthing & wiring')),
        ('civil-works', 'Supporting civil works', 'Coordinate equipment plinths, cable trenches and utility rooms with site installation.', ('Plinths', 'Trenches', 'Utility rooms')),
        ('projects', 'Project portfolio', 'Explore electrical and civil work by project type.', ('Electrical records', 'Civil records', 'Government enquiries'))
    ])
    + '</div></section>'
    + cta('Tell us what you need'),
    og_media='workshop'
)

# 10. Contact & Quote Form Page
route = 'contact'
save(
    'Contact & request a quote',
    'Prepare an itemised product or project enquiry with quantity, delivery location and scope.',
    crumbs([(None, 'Contact')])
    + f'''<section class="quote-layout">
  <div class="quote-guide">
    <h1>Request a quote</h1>
    <p class="lead">For equipment, include the model and quantity. For project work, describe the site, scope and preferred timeline.</p>
    <div class="guide-cards">
      <div class="guide-card">
        <h2>Equipment &amp; bulk supply</h2>
        <p>List product names, preferred specifications, required quantities and delivery district.</p>
      </div>
      <div class="guide-card">
        <h2>Electrical &amp; civil works</h2>
        <p>Mention transformer or panel ratings, available single-line or civil drawings, site location and target schedule.</p>
      </div>
    </div>
    <p class="note-box">Local preview · Download your enquiry as a text file. It stays on your device.</p>
  </div>
  <form id="quote">
    <h2 class="sub">Enquiry details</h2>
    <label>Enquiry type<select name="kind"><option>Product</option><option>Electrical</option><option>Civil</option></select></label>
    <label><span>Product or project <span class="req" aria-hidden="true">*</span></span><input name="item" required maxlength="160" placeholder="e.g. Industrial LED high bay or Substation upgrade"></label>
    <div class="pair">
      <label><span>Your name <span class="req" aria-hidden="true">*</span></span><input name="name" autocomplete="name" required></label>
      <label><span>Email <span class="req" aria-hidden="true">*</span></span><input name="email" type="email" autocomplete="email" required></label>
    </div>
    <label>Delivery or site location<input name="location" placeholder="District or area"></label>
    <label><span>Requirements <span class="req" aria-hidden="true">*</span></span><textarea name="details" rows="4" required placeholder="Quantity, specifications or scope of work"></textarea></label>
    <button class="btn" type="submit"><span>Download enquiry</span>{ICONS['down']}</button>
    <p role="status" aria-live="polite" id="quote-status"></p>
  </form>
</section>''',
    og_media='transformer'
)

# 10b. Cookie Preferences Page (/cookies/index.html — Cookie Option 03)
route = 'cookies'
save(
    'Cookie preferences & browser storage',
    'Review and configure the minimal first-party browser storage keys used by NexaPower.',
    f'''<section class="cookie-stage" aria-label="Cookie preferences and storage transparency">
  <img class="cookie-stage-bg" src="{asset("media/transformer.webp")}" alt="" aria-hidden="true" loading="eager" decoding="async">
  {cookie_dock(False)}
  <div class="cookie-ledger" aria-label="Stored browser keys">
    <p class="desk-eyebrow" style="margin-bottom:8px;">Transparency Ledger</p>
    <div class="cookie-ledger-row is-head"><span>Storage Key</span><span>Purpose</span><span>Duration</span></div>
    <div class="cookie-ledger-row"><code>nexapower-theme</code><span style="color:var(--muted);">Remembers Dark or Light surface mode</span><span style="color:var(--muted);">Persistent</span></div>
    <div class="cookie-ledger-row"><code>nexapower-cookie-consent</code><span style="color:var(--muted);">Stores your cookie preference choice</span><span style="color:var(--muted);">Persistent</span></div>
    <div class="cookie-ledger-row"><code>?kind / ?item / ?q</code><span style="color:var(--muted);">Prefills search and quote form locally</span><span style="color:var(--muted);">Session</span></div>
  </div>
</section>''',
    og_media='transformer'
)

# 10c. 404 Error Page (/404.html — Option 01 + Direct Company Contact Details)
route = '404'
use_root_base = True
save(
    'Page not found (404)',
    'The requested page could not be found. Contact NexaPower or browse the equipment catalogue and engineering services.',
    f'''<section class="e404-shell" aria-label="404 error recovery and company contact details">
  <div class="e404-status">
    <span class="e404-dot" aria-hidden="true"></span>
    <span class="desk-eyebrow" style="margin:0;">Circuit Interrupted · HTTP 404</span>
  </div>
  <div class="e404-monolith">
    <div class="e404-numeral" aria-hidden="true">404</div>
    <div class="e404-copy">
      <h1>This page isn’t on the grid.</h1>
      <p>The link may have moved or the address may contain a typo. Jump straight back into the catalogue, inspect engineering services, or reach our team directly below.</p>
      <div class="e404-actions">
        <a class="e404-pill-gold" href="{url('')}"><span>Return to Homepage</span>{ICONS['ur']}</a>
        <a class="cookie-btn-ghost" href="{url('products')}">Browse Products</a>
      </div>
    </div>
  </div>
  <div class="e404-contact-band">
    <p class="desk-eyebrow" style="margin:0;">Direct Company Contact &amp; Enquiry Desk</p>
    <div class="e404-contact-grid">
      <div class="e404-contact-card">
        <span class="meta">01 · Online RFQ &amp; Quote Desk</span>
        <a class="contact-val" href="{url('contact')}">Prepare a Product or Project Enquiry ↗</a>
        <p>Submit equipment quantities, substation ratings or site scope.</p>
      </div>
      <div class="e404-contact-card">
        <span class="meta">02 · Phone &amp; Email (Preview Placeholders)</span>
        <strong>+880 1XXX-XXXXXX · enquiries@nexapower-preview.example</strong>
        <p>Sun–Thu, 9:00 AM–6:00 PM BST · Replace with confirmed company contacts before launch.</p>
      </div>
      <div class="e404-contact-card">
        <span class="meta">03 · Operations Coverage</span>
        <strong>Dhaka &amp; Nationwide Sites · Bangladesh</strong>
        <p>60% Electrical Commodities · 30% Electrical Engineering · 10% Civil Works.</p>
      </div>
    </div>
  </div>
  <div class="e404-foot-links">
    <a href="{url('products')}"><span>01 · Catalogue</span><strong>Industrial Lighting &amp; Tools ↗</strong></a>
    <a href="{url('electrical-services')}"><span>02 · Engineering</span><strong>Substations &amp; HT/LT Panels ↗</strong></a>
    <a href="{url('contact')}"><span>03 · Support</span><strong>Request a Project Quote ↗</strong></a>
  </div>
</section>''',
    og_media='transformer',
    out_path=ROOT / '404.html'
)
use_root_base = False

(ROOT / 'robots.txt').write_text('User-agent: *\nAllow: /\n' + ('Sitemap: ' + ORIGIN + '/sitemap.xml\n' if ORIGIN else ''))

# 11. Multi-Device Mobile Simulator (/simulator/index.html)
sim_html = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="dark"><meta name="robots" content="noindex,nofollow">
<title>Mobile &amp; Multi-Device Simulator | NexaPower</title>
<link rel="icon" href="../favicon.svg"><link rel="stylesheet" href="../simulator.css"><script defer src="../simulator.js"></script></head>
<body>
<div class="sim-app">
  <header class="sim-toolbar" aria-label="Simulator controls">
    <div class="sim-group">
      <a class="sim-brand" href="../index.html"><span class="sim-mark" aria-hidden="true">N</span><span>NexaPower</span></a>
      <span class="sim-badge">Real-Size Device Simulator</span>
    </div>
    <div class="sim-group">
      <button type="button" class="sim-btn" id="sim-back" aria-label="Back in simulator">{ICONS['left']}<span>Back</span></button>
      <button type="button" class="sim-btn" id="sim-reload">Reload</button>
      <button type="button" class="sim-btn" id="sim-rotate" aria-pressed="false">Rotate</button>
      <button type="button" class="sim-btn" id="sim-frameless" aria-pressed="false">Frameless</button>
      <button type="button" class="sim-btn" id="sim-theme" aria-pressed="true">Theme: <span>Dark</span></button>
      <select class="sim-select" id="sim-zoom" aria-label="Simulator zoom">
        <option value="fit" selected>Auto fit</option>
        <option value="1">100%</option>
        <option value="0.85">85%</option>
        <option value="0.7">70%</option>
      </select>
      <a class="sim-btn" id="sim-open-live" href="../index.html"><span>Open page</span>{ICONS['ur']}</a>
    </div>
  </header>
  <div class="sim-devices-bar" role="group" aria-label="Device presets">
    <button type="button" class="sim-btn" data-device="iphone16" aria-pressed="true">iPhone 16</button>
    <button type="button" class="sim-btn" data-device="iphone16pro" aria-pressed="false">16 Pro</button>
    <button type="button" class="sim-btn" data-device="iphone16promax" aria-pressed="false">16 Pro Max</button>
    <button type="button" class="sim-btn" data-device="s25" aria-pressed="false">S25</button>
    <button type="button" class="sim-btn" data-device="s25ultra" aria-pressed="false">S25 Ultra</button>
    <button type="button" class="sim-btn" data-device="pixel8" aria-pressed="false">Pixel 8</button>
    <button type="button" class="sim-btn" data-device="ipad11" aria-pressed="false">iPad 11"</button>
    <button type="button" class="sim-btn" data-device="tabs10" aria-pressed="false">Tab S10</button>
    <button type="button" class="sim-btn" data-device="desktop" aria-pressed="false">Desktop 1440</button>
    <span class="sim-spec-readout" id="sim-spec" aria-live="polite">393 × 852 · 6.1" · 3x DPR · iOS</span>
  </div>
  <nav class="sim-routes" aria-label="Simulator page switcher">
    <button type="button" class="sim-route-pill" data-route="../index.html" aria-pressed="true">Home</button>
    <button type="button" class="sim-route-pill" data-route="../products/index.html" aria-pressed="false">Products</button>
    <button type="button" class="sim-route-pill" data-route="../products/lighting/index.html" aria-pressed="false">Lighting</button>
    <button type="button" class="sim-route-pill" data-route="../products/lighting/baylight/index.html" aria-pressed="false">High Bay Detail</button>
    <button type="button" class="sim-route-pill" data-route="../electrical-services/index.html" aria-pressed="false">Electrical Services</button>
    <button type="button" class="sim-route-pill" data-route="../projects/index.html" aria-pressed="false">Projects</button>
    <button type="button" class="sim-route-pill" data-route="../civil-works/index.html" aria-pressed="false">Civil Works</button>
    <button type="button" class="sim-route-pill" data-route="../about/index.html" aria-pressed="false">About</button>
    <button type="button" class="sim-route-pill" data-route="../contact/index.html" aria-pressed="false">Request Quote</button>
    <button type="button" class="sim-route-pill" data-route="../cookies/index.html" aria-pressed="false">Cookies</button>
    <span class="sim-url-readout" id="sim-url-readout">/</span>
  </nav>
  <main class="sim-stage" id="sim-stage">
    <div class="device-scaler" id="device-scaler">
      <div class="device-frame is-phone os-ios model-iphone16" id="device-frame">
        <div class="device-screen" id="device-screen">
          <div class="device-statusbar" aria-hidden="true">
            <span id="sim-status-left">9:41</span>
            <span class="device-camera"></span>
            <span class="device-status-right" id="sim-status-right">5G · 100%</span>
          </div>
          <iframe id="sim-iframe" title="NexaPower multi-device preview" src="../index.html"></iframe>
          <div class="device-homebar" aria-hidden="true"><span></span></div>
        </div>
      </div>
    </div>
  </main>
</div>
</body></html>'''
sim_dest = ROOT / 'simulator' / 'index.html'
sim_dest.parent.mkdir(exist_ok=True, parents=True)
sim_dest.write_text(sim_html)

if ORIGIN:
    (ROOT / 'sitemap.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + ''.join('<url><loc>' + escape(ORIGIN + '/' + (p + '/' if p else '')) + '</loc></url>' for p in pages)
        + '</urlset>'
    )
elif (ROOT / 'sitemap.xml').exists():
    (ROOT / 'sitemap.xml').unlink()
