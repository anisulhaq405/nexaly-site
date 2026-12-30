# Validated technical SEO publishing

Main is the existing Hostinger deployment branch. Publish every content batch through a feature branch and pull request.

Owner core freeze (October 5): read `docs/SITE-CORE-LOCK.md` and run `python3 scripts/check-core-lock.py` before publishing. Routine editorial updates must retain the protected baseline; do not refresh the baseline to hide unexpected core changes. Known Polar provider exceptions are documented separately and are not certified healthy by source checks.

1. Add or update complete pages under journal/<slug>/index.html or planners/<slug>/index.html.
2. Run python3 scripts/seo-build.py to generate canonical/social metadata, sitemap and static/JavaScript listings.
Add each new free planner to its matching category in tools/index.html before running the SEO build. The build moves newly published cards to the top of that category, preserving the order of existing cards.

3. Run python3 scripts/test-seo.py, then python3 scripts/seo-build.py --check.
4. Commit all source and generated changes together.
5. Open a PR to main. Wait for the rebuild status check on the current revision; merge only when successful.
6. Verify the live deployment, article/listing content and sitemap.

The workflow is read-only. It checks committed generated output BEFORE running isolated regression tests. It no longer commits directly to main after deployment, so it is compatible with mandatory PR protection. Stale generated output fails CI instead of reaching main through the approved flow.

## Validation and protected scope

Validation rejects missing internal targets (including header/footer links), duplicate document titles/descriptions, invalid JSON-LD, missing images and invalid/mismatched product price or checkout data. The legacy-link exceptions have been removed after the owner's authorized navigation repair.

Checkout validation checks HTTPS Polar URL structure and consistency, not payment-provider availability; no payment is made. Existing product detail files, product catalogue, prices, bundles, CSS, worker and checkout JS are preserved by tests. Journal cards refresh title, description, image and alt text from page metadata. Publication dates and editorial order are retained.

New products need their real price, an existing image, actual HTTPS Polar checkout link, and the appropriate nexaly:category (Digital Planners or Business Operating Systems). Noindex drafts stay out of sitemap/listings. A custom draft status also needs robots noindex. URL changes need genuine hosting redirects; never redirect an unavailable calculator to an unrelated product.

## One-time GitHub enforcement activation

The prepared ruleset is docs/nexaly-main-protection.json. It requires a PR, an up-to-date successful rebuild check, blocks force pushes/deletion, and has no bypass actors. It allows the solo repository owner to merge their own passing PR (zero mandatory reviewers).

Repository administrators must import this JSON under Settings > Rules > Rulesets > New ruleset > Import a ruleset, review Active enforcement and main targeting, then Create. Saving the JSON in git does not activate protection. The connected GitHub tools do not expose administration writes.

After activation, verify the ruleset is Active and main is protected through GitHub's rules/branch endpoints. Do not claim enforcement until verified. Direct Hostinger uploads remain outside GitHub's rules. Hosting/TLS, performance and Google indexing require separate live verification.

The four broken legacy navigation destinations in the old AI-business journal have been replaced with existing category, Journal and Business Copilot pages. Design and unrelated links remain unchanged.

### Record a substantive page update

Run the publisher with the actual editorial update date and changed detail-page paths. Include each product, guide, journal or free planner whose content was updated. Use the ordinary build for catalog regeneration and site-wide formatting changes.

```sh
python3 scripts/seo-build.py --updated-on YYYY-MM-DD journal/example/index.html planners/example/index.html
```

The publisher renders the date on the page and in the sitemap. When a page supplies its own Article JSON-LD, keep its `dateModified` aligned with the editorial date.

### FAQ structured data

The publisher adds FAQPage JSON-LD automatically when a page has a visible question section (a heading containing "questions" or "FAQ" with details/summary pairs, question sub-headings, bold questions, or question sentences) and no hand-written FAQPage. Questions and answers are copied from the visible text only, so keep the visible FAQ accurate.

### Journal topics ("What do you want to do?")

The publisher rebuilds this section of /journal/ on every run, so never edit it in journal/index.html. A new article is linked under the topic that matches its URL slug, then its title; a removed or noindex article drops out. Goals, topics, hand-written link text and matching rules live in `scripts/journal_topics.py`.

To choose the topic yourself, add `<meta name="nexaly:topic" content="topic-id">` to the article. An article that fits no topic is listed under "More guides" and reported as `journals_without_topic` in the build output: give it the meta tag, extend a rule, or add a topic once a few related articles exist.
