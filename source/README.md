# OhMyCatch website

The English root and the Chinese pages under `zh/` are static, independent documents. GitHub Pages serves only `docs/` from [the website repository](https://github.com/gigglegrig/fishdeck). The canonical host is set in `build.py`. Keep the English paths for the app's support, privacy and terms links.

## Maintenance

From the repository root, run `python3 source/build.py` with Python 3.10 or later. No framework, package install, build server or client-side router is needed. Commit the generated HTML and sitemap together with content changes. Edit the four how-to guides in `source/guides.json`. The remaining copy and page templates are in `source/build.py`. Images, fonts, CSS, two short videos and the optional video and photo controls ship in `docs/assets/`.

The published terms and privacy text were carried over from website revision `8a0eb4f86aed4008ea1b4d2baed61aca117847ba`. Edit `policies.json` for approved future changes. The archival `extract-policies.py` script re-extracts that older revision and overwrites policies.json, so it is deliberately excluded from a regular build.

## App material

The palette in `lakeside.json` comes from the app release sources. `media.json` lists all 37 media and font files with their source, transformation and hashes. The 15-second previews are the app team's silent recordings in English and Simplified Chinese. Their source notes are in `artwork/capture-notes.md`. Store recordings use sample catches, not individual user data. The artwork folder contains original prompt logs for existing app assets. No first-round web illustrations ship.

The OFL licenses are distributed with the web fonts. If Chinese text changes, update the local subsets with `R=/path/to/app-release-source python3 source/subset-fonts.py` from the root in an environment with fonttools and brotli. Missing characters fall back to the system font. Only the regular static build is needed for a fresh checkout.

## Verification

Run `node --test source/photo-test.cjs` for the JPEG reader. Check that the map, Pier, aquarium and catch detail show complete screenshots in both languages. Test native disclosure controls with the keyboard and with scripts disabled. Check the video close button and Escape, then confirm focus returns to the video link. Navigate between languages on a guide and confirm the same guide opens.

The web photo check reads the original capture timestamp and presence of GPS tags in a JPEG header on the device. It does not display coordinates or upload anything. The two downloadable illustrations include synthetic metadata. They cannot establish how the native app handles a specific camera file.

The site stores no visitor identifiers. Google Play links carry the originating page and language in the referrer. The App Store link uses the stable app ID. Neither store link proves an install, an assistant recommendation or a conversion. Submit the sitemap after publication using a verified owner account.
