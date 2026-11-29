#!/usr/bin/env python3
"""Builds the Eazy F&I site from _build/: each page's own meta (_build/heads/<page>.html, copied from the
pre-redesign pages so titles, descriptions, canonicals and schema stay exactly as they were) plus its body
(_build/pages/<page>.html), wrapped in the shared nav and footer below. Writes <page>.html in the repo root.

    python3 _build/build.py

Placeholders in page bodies: {{APPLY}} (Signio application link), {{icon:name}} (inline SVG icon),
{{ARROW}} (button arrow)."""
import os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "_build")
import hashlib
VER = hashlib.md5(b"".join(open(os.path.join(ROOT, f), "rb").read() for f in ("css/site.css", "js/site.js"))).hexdigest()[:8]  # cache-buster
APPLY = "https://thirdparty.signio.co.za/ThirdPartyIntegration/application?skin=LIGHTSTONE&amp;uuid=00000197-f510-d0f1-971a-4bd93b7825ff"

PAGES = [  # file, nav key
    ("index", "/"), ("services", "/services"), ("dealer-partners", "/dealer-partners"), ("about", "/about"),
    ("contact", "/contact"), ("privacy-policy", None), ("terms", None),
]

def svg(body, extra=""):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true" focusable="false"{extra}>{body}</svg>')

ICONS = {
    "arrow": '<line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
    "shield-check": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
    "pulse": '<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>',
    "users": '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "lock": '<rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    "zap": '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>',
    "layers": '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>',
    "scale": '<path d="M12 3v18"/><path d="M5 7h14"/><path d="M5 7l-3 7a4 4 0 0 0 6 0z"/><path d="M19 7l-3 7a4 4 0 0 0 6 0z"/><path d="M8 21h8"/>',
    "trend": '<polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/>',
    "user": '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
    "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/>',
    "check": '<polyline points="20 6 9 17 4 12"/>',
    "x": '<line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>',
    "dollar": '<line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>',
    "link": '<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>',
    "award": '<circle cx="12" cy="8" r="7"/><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"/>',
    "phone": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/>',
    "mail": '<path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/>',
    "chat": '<path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/>',
    "pin": '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>',
    "doc": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/>',
    "send": '<line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/>',
    "key": '<path d="M21 2l-2 2m-7.61 7.61a5.5 5.5 0 1 1-7.778 7.778 5.5 5.5 0 0 1 7.777-7.777zm0 0L15.5 7.5m0 0l3 3L22 7l-3-3m-3.5 3.5L19 4"/>',
}

def icon(name):
    return svg(ICONS[name])

def route():
    """The hero picture: one application -> 12 lenders -> the best approval. Drawn as an SVG; labels are HTML."""
    n, best = 12, 7
    ys = [30 + i * 360 / (n - 1) for i in range(n)]
    fans, joins, dots, pulses = [], [], [], []
    for i, y in enumerate(ys):
        f = f"M150 210 C 232 210, 248 {y:.1f}, 330 {y:.1f}"
        j = f"M330 {y:.1f} C 410 {y:.1f}, 424 210, 484 210"
        fans.append(f'<path class="fan" d="{f}" style="animation-delay:{0.9 + i * 0.05:.2f}s"/>')
        joins.append(f'<path class="join{" join--best" if i == best else ""}" d="{j}" style="animation-delay:{(2.1 if i == best else 1.5 + i * 0.03):.2f}s"/>')
        dots.append(f'<circle class="lender{" lender--best" if i == best else ""}" cx="330" cy="{y:.1f}" r="{7 if i == best else 5.5}" style="animation-delay:{1.4 + i * 0.05:.2f}s"/>')
        pulses.append(f'<circle class="pulse" r="2.4" opacity="0"><animateMotion dur="2.6s" begin="{2.6 + i * 0.22:.2f}s" repeatCount="indefinite" path="{f}"/><set attributeName="opacity" to="1" begin="{2.6 + i * 0.22:.2f}s"/></circle>')
    best_path = f"M84 210 L150 210 C 232 210, 248 {ys[best]:.1f}, 330 {ys[best]:.1f} C 410 {ys[best]:.1f}, 424 210, 484 210"
    pulses.append(f'<circle class="pulse" r="3.4" opacity="0"><animateMotion dur="3.2s" begin="3.2s" repeatCount="indefinite" path="{best_path}"/><set attributeName="opacity" to="1" begin="3.2s"/></circle>')
    return ('<div class="route" aria-hidden="true">'
            '<svg viewBox="0 0 560 420" preserveAspectRatio="xMidYMid meet">'
            '<defs><linearGradient id="fanGrad" x1="150" y1="0" x2="330" y2="0" gradientUnits="userSpaceOnUse">'
            '<stop offset="0" stop-color="#4a9bec"/><stop offset="1" stop-color="rgba(163,175,191,0.35)"/></linearGradient></defs>'
            '<path class="trunk" d="M84 210 L150 210"/>' + "".join(fans) + "".join(joins) + "".join(dots) + "".join(pulses) +
            '</svg>'
            f'<div class="route__node" style="left:10%;top:50%"><span class="route__dot">{icon("file")}</span></div>'
            f'<div class="route__node" style="left:90%;top:50%"><span class="route__dot route__dot--end">{icon("key")}</span></div>'
            '</div>'
            '<div class="route__caption" aria-hidden="true"><span>One application</span><span>Multiple banks and financiers</span><span>Best approval</span></div>')

def nav(active):
    items = [("/", "Home"), ("/services", "Services"), ("/dealer-partners", "Dealer Partners"), ("/about", "About Us")]
    cur = ' aria-current="page"'
    links = "".join(f'<a href="{h}"{cur if h == active else ""}>{t}</a>' for h, t in items)
    cta_cur = ' aria-current="page"' if active == "/contact" else ""
    return f'''<a class="skip-link" href="#main-content">Skip to main content</a>
<div class="progress" aria-hidden="true"></div>
<header class="nav">
  <div class="wrap nav__inner">
    <a href="/" class="nav__logo" aria-label="Eazy F&amp;I Solutions home">
      <img src="js/images/logo/eazy-logo-white-crop-360.webp" alt="Eazy F&amp;I Solutions" width="360" height="219" />
    </a>
    <nav class="nav__links" aria-label="Main">
      {links}<a href="/contact" class="nav__cta"{cta_cur}>Get in Touch</a>
    </nav>
    <a href="{APPLY}" target="_blank" rel="noopener" class="nav__apply">Apply Now</a>
    <button class="nav__burger" type="button" aria-label="Menu" aria-expanded="false" aria-controls="menu"><span class="nav__burger-lines"><span></span><span></span><span></span></span></button>
  </div>
</header>
<nav class="menu" id="menu" aria-label="Mobile">
  {links}<a href="/contact"{cta_cur}>Get in Touch</a>
  <a href="{APPLY}" target="_blank" rel="noopener" class="btn btn--primary">Apply Now {icon("arrow")}</a>
</nav>
'''

FOOTER = f'''<footer class="footer">
  <div class="wrap">
    <div class="footer__grid">
      <div>
        <img src="js/images/logo/eazy-logo-white-crop-360.webp" alt="Eazy F&amp;I Solutions" class="footer__logo" width="360" height="219" loading="lazy" decoding="async" />
        <p class="footer__desc">Vehicle finance specialists serving South Africa with integrity and expertise.</p>
      </div>
      <div>
        <h4>Navigation</h4>
        <ul>
          <li><a href="/">Home</a></li>
          <li><a href="/services">Services</a></li>
          <li><a href="/dealer-partners">Dealer Partners</a></li>
          <li><a href="/about">About Us</a></li>
          <li><a href="/contact">Contact</a></li>
        </ul>
      </div>
      <div>
        <h4>Services</h4>
        <ul>
          <li><a href="/services">Personal Vehicle Finance</a></li>
          <li><a href="/services">Refinancing</a></li>
          <li><a href="/dealer-partners">Dealer F&amp;I Solutions</a></li>
          <li><a href="{APPLY}" target="_blank" rel="noopener">Commercial Finance</a></li>
        </ul>
      </div>
      <div>
        <h4>Contact</h4>
        <div class="footer__contact">
          <a href="tel:+27605267407">+27 60 526 7407</a>
          <a href="mailto:admin@eazyfi.co.za">admin@eazyfi.co.za</a>
          <span>191 Gouws Avenue, Raslouw AH, Centurion</span>
        </div>
      </div>
    </div>
    <div class="footer__wordmark" aria-hidden="true">Eazy</div>
    <div class="footer__bottom">
      <p class="footer__compliance"><strong>Regulatory Notice:</strong> Eazy F&amp;I Solutions is an authorised Financial Services Provider (FSP) in terms of the Financial Advisory and Intermediary Services Act, 37 of 2002 (FAIS Act). FSP Licence No. 28260, mandated under IDA Risk Management (Pty) Ltd. @@NOTICE@@</p>
      <div class="footer__row">
        <span>&copy; <span data-year>2026</span> Eazy F&amp;I Solutions (Pty) Ltd. All rights reserved. <span class="footer__credit">Website by <a href="https://www.positionxero.com/">Position Xero</a></span></span>
        <div class="footer__legal">
          <a href="/privacy-policy">Privacy Policy</a>
          <a href="/terms">Terms of Service</a>
          <a href="documents/fsca-fsp-licence-28260.pdf" target="_blank" rel="noopener">FSP Licence</a>
          <a href="documents/ida-representative-certificate.pdf" target="_blank" rel="noopener">Representative Certificate</a>
        </div>
        <a class="pref-source" href="https://www.google.com/preferences/source?q=eazyfi.co.za" target="_blank" rel="noopener" aria-label="Add Eazy F&amp;I as a preferred source on Google">
          <img src="/js/images/google-preferred-source-light.png" width="190" height="60" alt="Add as a preferred source on Google" loading="lazy" decoding="async">
        </a>
      </div>
    </div>
  </div>
</footer>
<div class="dock" aria-label="Quick actions">
  <a class="dock__call" href="https://wa.me/27605267407">{icon("chat")} WhatsApp</a>
  <a class="dock__apply" href="{APPLY}" target="_blank" rel="noopener">Apply Now {icon("arrow")}</a>
</div>
'''

HEAD_TOP = '''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
  <meta name="theme-color" content="#090c11" />
  <!-- Google Analytics 4 (Position Xero clients): only on the live domain, so previews never count as visits -->
  <script>
    if (location.hostname === 'eazyfi.co.za') {
      var gs = document.createElement('script'); gs.async = true; gs.src = 'https://www.googletagmanager.com/gtag/js?id=G-P3R6J764GX'; document.head.appendChild(gs);
      window.dataLayer = window.dataLayer || [];
      window.gtag = function(){dataLayer.push(arguments);};
      gtag('js', new Date());
      gtag('config', 'G-P3R6J764GX');
    }
  </script>
'''

HEAD_ASSETS = f'''  <link rel="preload" href="css/fonts/archivo-var-latin.woff2" as="font" type="font/woff2" crossorigin />
  <link rel="stylesheet" href="css/site.css?v={VER}" />
  <link rel="icon" href="favicon.ico?v=2" sizes="any" />
  <link rel="icon" type="image/png" sizes="32x32" href="favicon-32x32.png?v=2" />
  <link rel="icon" type="image/png" sizes="16x16" href="favicon-16x16.png?v=2" />
  <link rel="icon" type="image/png" sizes="192x192" href="favicon-192x192.png?v=2" />
  <link rel="apple-touch-icon" href="apple-touch-icon.png?v=2" />
  <script>document.documentElement.classList.add('js');setTimeout(function(){{if(!window.__eazy)document.documentElement.classList.remove('js');}},3500);</script>
</head>
'''

NOTICE = {  # the footer's last two sentences differ on the dealer page, as on the old site
    "default": "We are committed to treating customers fairly and operating in full compliance with the National Credit Act (NCA) and the Protection of Personal Information Act (POPIA), Act 4 of 2013. Your personal information is processed securely and will not be shared without your consent.",
    "dealer-partners": "All dealer partnerships operate in compliance with the National Credit Act (NCA) and POPIA, Act 4 of 2013. Dealer partners are required to maintain their own NCA and FAIS compliance obligations.",
}

def fill(body):
    body = body.replace("{{APPLY}}", APPLY).replace("{{ARROW}}", icon("arrow")).replace("{{ROUTE}}", route())
    body = re.sub(r"\{\{partial:([a-z-]+)\}\}", lambda m: open(os.path.join(B, "partials", m.group(1) + ".html")).read(), body)
    return re.sub(r"\{\{icon:([a-z-]+)\}\}", lambda m: icon(m.group(1)), body)

def main():
    for name, active in PAGES:
        meta = open(os.path.join(B, "heads", name + ".html")).read().strip()
        meta = "\n".join("  " + l if l.strip() else l for l in meta.splitlines())
        body = fill(open(os.path.join(B, "pages", name + ".html")).read())
        out = (HEAD_TOP + meta + "\n" + HEAD_ASSETS + "<body>\n" + nav(active) + '<main id="main-content" tabindex="-1">\n'
               + body.strip() + "\n</main>\n" + FOOTER.replace("@@NOTICE@@", NOTICE.get(name, NOTICE["default"]))
               + f'<script src="js/lenis.min.js?v={VER}" defer></script>\n<script src="js/site.js?v={VER}" defer></script>\n</body>\n</html>\n')
        open(os.path.join(ROOT, name + ".html"), "w").write(out)
        print("built", name + ".html", len(out))

if __name__ == "__main__":
    main()
