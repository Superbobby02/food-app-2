# Prep & Plate v10 - navigation fix and optional AI video-to-recipe analysis

This is a complete Render-ready *testing* project built on v9. It fixes the bottom navigation click handler and adds an actual backend integration for AI analysis of downloaded video files (not arbitrary social links).

## Setup on Render
1. Back up your current app and keep the current Render site running. Deploy this ZIP's extracted contents to a separate GitHub repository and Render Blueprint first.
2. Create a Gemini API key at Google AI Studio. In Render service > Environment, set `GEMINI_API_KEY` to the key. **Never commit your key to GitHub or paste it into a chat.**
3. Optional: set `GEMINI_MODEL` (default `gemini-3.5-flash-lite`). Model access and free quotas depend on your Gemini account; charges may apply.
4. Redeploy and install/open the HTTPS site on Samsung Galaxy.
5. Share a downloaded MP4/WebM/MOV recipe video from Gallery to Prep & Plate, or choose it in Share. Tap **Analyze video into recipe**. The backend sends the video to Gemini and saves an editable draft. Review all quantities and steps.

## Limits
- Videos must be under 14 MB in this version. Large files require a future Files API workflow.
- The video is uploaded to the Render server and forwarded to Google's Gemini API only when Analyze is tapped. Google's data-handling terms apply; don't upload sensitive videos.
- Instagram/TikTok links alone do not grant access to their video bytes. Share a downloaded video instead.
- AI may miss measurements, ingredients or food safety details. Always verify.
- The integration is implemented but not live-tested with a real Gemini API key. No key is bundled.
- No cloud synchronization or verified nutrition calculations. Grocery normalization remains best-effort.
- Existing browser data format may not be fully compatible. Keep the prior deployment and export backup first.
