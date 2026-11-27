# Search launch

- Set SITE_URL=https://hotspot.worldlinksecurity.co.tz in the production environment.
- Run the tests and collectstatic. The bundled 1200x630 PNG is the default share image; admin page-specific or global share images take precedence.
- Verify both languages, canonical links, alternate links, robots.txt, sitemap.xml, favicon and share image over HTTPS.
- Add the URL-prefix property in Google Search Console; set verification code in Site settings if using HTML-tag verification; submit sitemap.xml.
- Check structured data with Google's Rich Results Test and Schema.org validator. No ratings or reviews are fabricated; software markup does not guarantee a Google rich result.
- Keep the operational wifi subdomain and its services independent. Back up the website database and media and transfer them securely outside Git.

English and Kiswahili use explicit ?lang=en and ?lang=sw URLs. Session language preferences continue on unqualified URLs. Search-filtered help and journal pages and the registration handoff are noindex. Structured data is based on existing branding, contacts and the displayed monthly plan.

Validation: Python syntax and PNG dimensions checked; Django runtime tests not executed in the build environment. Run python manage.py test before pushing.
