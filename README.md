# Prep & Plate v8, Render-ready share-to-app test build

Upload the extracted files (not the ZIP) to the ROOT of a GitHub repository, and deploy through Render with `render.yaml`. Back up your current app first. This is a rebuilt test version, not a verified in-place upgrade of your v7 code. It retains the `prepplate-v4` localStorage key, but older data structures may not be fully compatible. Consider a separate Render test deployment.

## Samsung Galaxy test
1. Deploy on Render and open the HTTPS site in Chrome.
2. Use Chrome menu > Install app. A simple bookmark may not register in the Android share sheet. If the app was installed before v8, uninstall and reinstall after deployment to refresh the manifest share target.
3. From Instagram or TikTok, tap Share and look for Prep & Plate. The app receives the shared link/text and opens the Share screen.
4. From Samsung Gallery, share a downloaded MP4 video to Prep & Plate. The app previews it locally. It does NOT upload or analyze the video.
5. If the target does not appear, verify Chrome installed the PWA, reopen after installation, and check whether the sending app exposes the system share sheet.

## What is implemented
- Manifest Web Share Target for links, text, and video files.
- Service worker POST multipart receiver; caches a single pending share and redirects to the Share screen.
- Share input preserved locally, video preview, clear and save-link actions, error feedback.
- Basic recipe search, recipe library, meal planning, grocery list, manual extras, backup/restore.

## Known limitations
- No AI video transcription, extraction, or direct social API access. Shared links are saved as references, not complete recipes.
- The app will not accept video files over 150 MB via share target. File sharing support varies by sender.
- The v8 rebuilt version does not reproduce all v7 recipe-import and nutrition features. Keep your current v7 deployment until you confirm this test build meets your needs.
- The video is temporarily cached on-device by the service worker, then previewed; it is not sent to Render.
