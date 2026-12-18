# Lilt website

A static product site with public HTML pages for privacy, support, and data
deletion. The complete site lives in this directory. It requires Python 3.9+
to build and no server-side code, analytics, or remote fonts to run.

```sh
python3 build.py
python3 -m http.server 8771 --bind 127.0.0.1 --directory dist
```

Open <http://127.0.0.1:8771/>. Use `--preview` on the build to generate
non-indexable preview pages. The output can also be hosted by any HTTPS static host.

## GitHub Pages

The planned public base URL is `https://rchowdary.github.io/liltapp/`. Use a
separate repository named `liltapp` and put the contents of this directory at its
root, including the hidden `.github` directory. Keep app code, recordings, and
local build output in the app workspace. In GitHub, set **Settings → Pages →
Build and deployment → Source** to **GitHub Actions**, then run **Publish Lilt
website** on the default branch. The workflow runs on demand and publishes only
the generated `dist` directory. [GitHub Pages workflow documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).

The workflow uses GitHub's reported base URL. Relative links also work under a
project path such as `/liltapp/`. If the owner changes or you add a custom
domain, update `site.json` for local builds and confirm the deployed URL before
changing the store listings. Set `downloads` in `site.json` only after the
respective installer or store listing goes live.

## Store listing URLs

Use the following routes after verifying they load publicly over HTTPS,
without signing in. Append each route to the live Pages base URL.

| Route | Use |
| --- | --- |
| `/` | Website and App Store marketing URL |
| `/privacy/` | Apple Privacy Policy URL and the privacy policy link in the app. The same route can serve Google Play after updating the policy for the Android build. |
| `/support/` | Apple Support URL and the Play Store support website. Enter the same support email separately in Play Console. |
| `/data-deletion/` | Apple’s optional Privacy Choices URL and a public help page for deleting local data or requesting removal of support correspondence. |

The current policy reflects the Mac, iPhone, and iPad implementation and includes
GitHub Pages, model download hosts, and email support. Verify it against your
store publisher identity, the shipped binaries, and actual retention practices
before submission. When Android ships, update the scope and disclosures based on
its real permissions, SDKs, processing, and network activity. Fill out App Privacy
and Data safety in the store consoles separately. Google Play’s account-deletion
link requirement applies if the app supports account creation. Lilt has no
account feature, and the data deletion page documents the controls it has.

[Apple App Privacy details](https://developer.apple.com/app-store/app-privacy-details/) ·
[Apple Support URL reference](https://developer.apple.com/help/app-store-connect/reference/app-information/platform-version-information/) ·
[Google Play User Data policy](https://support.google.com/googleplay/android-developer/answer/10144311) ·
[Google Play account deletion guidance](https://support.google.com/googleplay/android-developer/answer/13327111).

The Cadence mark comes from the Lilt app. The studio photograph is generated.
Font license texts are in `assets/fonts`.
