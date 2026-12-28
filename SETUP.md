# Prep & Plate v11 setup (Samsung + GitHub + Render)

1. Back up your old app: Settings > Export backup. Keep the old Render deployment until v11 is tested. This is a rebuilt integrated release, not a verified migration from every older build.
2. Extract the ZIP and upload **all extracted files** to the root of a GitHub repository. Commit. Connect that repository to a new Render Python web service or Blueprint using `render.yaml`.
3. Open the new HTTPS Render URL in Samsung Chrome. Test every bottom tab. If old code appears, refresh; if installed, uninstall/reinstall the PWA after the new deployment to refresh the share target.
4. To enable Gemini: open https://aistudio.google.com/api-keys and create/copy a key. In https://dashboard.render.com select your new web service > Environment > Add variable. Key: `GEMINI_API_KEY`. Value: your secret key. Choose Save and deploy. Never paste the key into GitHub, code, or chat.
5. The app defaults to `gemini-3.5-flash-lite`. If that model is unavailable for your project, set a second Render variable `GEMINI_MODEL` to an available video-capable model from Google AI Studio.
6. Download a short cooking video under 14 MB. Share it from Gallery to Prep & Plate, or select it in the Share tab. Tap Analyze video. Wait for an editable recipe draft; review ingredients and cooking instructions before using it.

## Limitations
- Link-only Instagram/TikTok analysis is not implemented. You must share a downloaded video. Video bytes are sent from your phone to Render and onward to Google only when Analyze is tapped.
- The app is a personal testing build, not a verified production release. The Gemini integration needs a real API key and live validation. Quotas or billing may apply. No key is included.
- Some websites block JSON-LD recipe importing. Grocery combining is best effort; nutrition/macro calculation, cloud sync and comprehensive pantry deduction are not implemented.
- Data remains in local browser storage using `prepplate-v4`. Back up before upgrades. Older data schemas may not migrate perfectly.
