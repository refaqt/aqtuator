# 2026-12-01 — Who sells the lubrication fittings in a supplier PDF

**Role(s):** engineering, purchasing

## Goal

We received a PDF of 8 catalogue pages (pages 6 to 13) in German, with the file name
"Smeeraansluiting voor kunststofslang enz." ("lubrication connection for plastic hose etc."). The
pages show lubrication parts for linear guides and ball screws. The question was: which company
offers these parts?

The pages show:

- swivel fittings for 4 mm tube, for example `SV4M6x0,75`, `SV4M6x0,75-E` and `SV4 PT1/8"`
- grease nipples to DIN, and funnel-type grease nipples ("Trichterschmiernippel")
- thread adapters for grease nipples, for example `Adapter-PB1021-M5` and `Adapter-PB107-M5`
- straight and angled push-in lubrication connections for plastic hose, M3 to R1/8
- grease gun adapter tubes, and plastic hose 4x0,75

## Short answer

**The same catalogue pages are on the website of Indunorm, a German supplier.** Indunorm has
them in its section for THK linear guide accessories:
[Schmierung.pdf](https://www.indunorm.eu/fileadmin/pdf/produkte/thk-linearfuehrungen/zubehoer/Schmierung.pdf).
We downloaded that PDF. Its first page has the same text as page 6 of our PDF.

This is **not fully confirmed** as the maker:

- The pages have no company name, logo or address. Indunorm's PDF does not name a company in its
  text either.
- Hidden data in our PDF from 2011 names "Harbeke" as the creator. This may be the original maker
  of the parts or of the catalogue, with Indunorm as a seller. We did not confirm this.
- A second set of hidden data shows that someone saved the file again in 2020 under a Dutch file
  name ("Zubehor, stopjes balgen enz.pdf"). This suggests a reseller in the Netherlands or Belgium
  passed the pages on.
- Names such as THK, PB107, PB1021B, HSR15 and SR15 in the pages only say which carriages and
  grease nipples the parts fit. They do not name the maker.

## Work done

1. **Read the PDF and its hidden data.** No company name in the text. The hidden data gave
   "Harbeke" (2011) and a Dutch file name (2020).
2. **Web search for Harbeke.** Two searches found no Harbeke product page for these part numbers.
3. **Google Lens.** We tried to upload the product photos from a browser in the cloud. Google
   blocked it with a robot check (CAPTCHA). Google Lens has no public interface for programs.
4. **Reverse image search on Yandex and Bing.** We searched 8 product photos on Yandex. It found
   only similar parts on Russian and Chinese web shops, and no copy of the catalogue photos. Bing
   did not accept the upload.
5. **Text search on the special part names.** A search for `SV4M6x0,75`, `Adapter-PB1021-M5`,
   `Trichterschmiernippel-4/5` and `Schmieranschluss-M6x0,75-G` found the Indunorm PDF and a copy
   on docplayer.org.

Searching the special part names worked. Searching the photos did not.

## Open questions

- Is Indunorm the maker, or does Indunorm sell parts made by Harbeke or another company?
- Price, stock and the current product range are not checked.

## Next steps

- Ask Indunorm, or the person who sent the PDF, who makes the parts and for a quote.
- Before we choose a part, get the maker's own data sheet. This follows the
  `source-documents` rule.

<details>
<summary>Technical detail</summary>

- Source PDF: `Smeeraansluiting_voor_kunststofslang_enz.pdf`, 8 pages, 554.9 KB. It was not added
  to the repository, because the copyright belongs to the supplier.
- PDF data: Title "Zubehor, stopjes balgen enz.pdf", Author "marcel", Nitro Pro 13, 2020-11-04.
  XMP data: dc:creator "Harbeke", created 2011-09-01 with Adobe Acrobat 9.4.5.
- Indunorm PDF: 9 pages, title "Kugelgewindetriebe2", QuarkXPress 8.51, 2012-08-14.
- Other source found:
  [docplayer.org copy](https://docplayer.org/54045747-Schwenkverschraubung-sv4m6x0-75-mit-gewinde-m6x0-75-in-knieform-fuer-4mm-rohr-und-schlauchanschluss.html).
- Image search: images taken from the PDF with `pdfimages`, uploaded with Playwright in a headless
  Chromium browser.

</details>
