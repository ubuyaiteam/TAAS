# Changelog

Newest first. The "Release TAAS.exe" workflow uses the GitHub release notes; this file is for people.

## 2.5.1
- Package TAAS as an app folder with its supporting DLLs alongside the executable, avoiding temporary one-file extraction at startup.

## 2.5.0
- Added formatted article copying with a plain-text fallback, and clarified the image instructions with a line break.
- Google sign-in and blog selection are optional for generating and reviewing articles; sign in only when posting to Blogger.
- Optimized the window and sidebar layout for shorter desktop displays.
- Pinned dependency and Inno Setup versions for repeatable release builds.

## 2.2.0
- The bundled Google client file is copied into the user's TAAS settings folder on first run.

## 2.1.3
- Renamed the sidebar section from Markets to Marketplace.
- When a website refuses the page reader (HTTP 401, 403 or 429), TAAS now retries once in a hidden Google Chrome or Microsoft Edge window (Playwright). If that also fails, the original message is shown with the reason. Add `BROWSER_VISIBLE=1` to the `.env` file next to the app to show the browser window instead of hiding it (some websites block hidden browsers).

## 2.0.2
- Check for updates now downloads and verifies the versioned Inno Setup installer, launches setup, and closes TAAS so the new version can be installed. Finish setup to launch the updated app.
- Releases publish only the setup installer (plus the user guide); the app executable remains bundled inside the installer.

## 1.2.1
- Update checks now download, verify and install the Windows executable, then restart TAAS after confirmation.

## 1.2.0
- New look: a sidebar with the four steps (a tick appears when a step is done), a white card for the form, and the
  main buttons at the bottom right with a quiet **Back** next to them. Calm indigo and lavender-grey colors with the
  Ubuy yellow on the logo badge, rounded boxes and one readable font.
- **Dark mode** button in the sidebar (TAAS starts light each time). **Settings** and **Check for updates** moved to the
  sidebar; the version is shown at the bottom of it.
- A green **Looks good** appears under a web address that looks right.
- Pages that could not be read, and check warnings, now show in a soft amber instead of red. Posting errors still show
  in red.
- The first button is now called **Read my pages**. Everything else works as before.
- URL entry starts with one field; add up to two more with **+ Add another URL**.

## 1.1.0
- Pictures in articles: a new **Images** section on the article screen. Paste a picture address and a description,
  click **Add image**. Pictures are checked (address, description, no brand names in the description).
- Button **Generate images automatically** is shown but not clickable yet (planned).
- Version number shown in the top bar and the window title.
- **Check for updates** button, and a quiet check at start-up that shows a notice when a newer version is released.
- Releases through Git: `release.py` makes the version commit and tag; pushing the tag builds `TAAS.exe` on GitHub and
  publishes it as a Release (workflow `release.yml`).
- Added `.gitignore` (keeps `client_secret.json`, `.env`, `token.json` out of Git).

## 1.0.0-rc1
- First complete version: read pages, write the article with Gemini, edit, check, post to Blogger.
