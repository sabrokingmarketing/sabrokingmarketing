# sabrokingmarketing.co.za

The SA Broking Marketing website. Plain HTML, CSS and JavaScript with no outside packages, so there is nothing to update and very little to attack.

| Folder | What it is |
| --- | --- |
| `src/build.py` | Main pages, packages, prices, portfolio, reviews |
| `src/content.py` | Service pages, SA AI Kit terms, privacy policy |
| `src/seo.py` | Search tags, structured data, sitemap, robots, llms.txt |
| `src/site.css`, `src/site.js`, `src/cursor.js` | Styles, page behaviour, the 3D cursor |
| `public/` | The finished website. This is what goes live. Do not edit its HTML by hand |
| `vercel.json` | Security headers, clean URLs, redirects from the old Framer addresses |
| `tools/` | Local preview, checks, search engine ping |

## Change something

```
python3 src/build.py      # rebuild public/
python3 tools/check.py    # links, titles, structured data, security rules
python3 tools/serve.py    # preview at http://127.0.0.1:4000 with the live security rules
```

Commit `src/` and `public/` together. GitHub runs the checks on every push.

## Go live

1. In Vercel choose Add New, Project, and import this repository. Production branch: `main`. Leave the build settings empty, `vercel.json` has them.
2. Test everything on the `vercel.app` link first.
3. In the project open Settings, Domains and add `sabrokingmarketing.co.za` and `www.sabrokingmarketing.co.za`.
4. At the domain registrar replace the Framer records with the ones Vercel shows. SSL switches on by itself.
5. Keep the Framer site until the new one has been live for a few days.

## After it is live

1. Google Search Console: add the domain, verify it with the TXT record, submit `https://sabrokingmarketing.co.za/sitemap.xml`.
2. Bing Webmaster Tools: import from Search Console, then run `python3 tools/indexnow.py`.
3. Google Business Profile: create one for SA Broking Marketing at 282 Voortrekker Road.
4. If no email is sent from `@sabrokingmarketing.co.za`, add these DNS records so nobody can fake it:
   - TXT `@` `v=spf1 -all`
   - TXT `_dmarc` `v=DMARC1; p=reject; adkim=s; aspf=s`
   - Check LeadConnector first. If it sends from this domain or a subdomain, its records must be added too.
5. Renew `public/.well-known/security.txt` once a year by running the build.
