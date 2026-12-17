# Prep & Plate v7

Full Render-ready personal meal-planning web app. Upload all files in this folder to the root of your GitHub repository (not the ZIP itself). In Render, connect the repository as a Blueprint using `render.yaml`; or configure a Python web service with build command `pip install -r requirements.txt` and start command `python server.py`. Check deployment logs, then reload the same Render URL on your phone.

## What's new
- Meal-plan generation searches a broader pool of free TheMealDB recipes and more strongly discourages repeating recipe, protein type, and cuisine. Ingredient overlap remains a secondary consideration. Results depend on available recipes; perfect diversity is not guaranteed.
- TikTok/Instagram recipe entry: paste a post link and the creator's caption or your own transcript/notes with Ingredients and Instructions. Preview and edit the extracted recipe before saving. Optional video file picker records its filename in the interface only. **No automatic video download, upload, speech transcription, or visual analysis is implemented.** Public post links alone cannot be converted into full recipes in this version.
- Recipe library, selected meal slots, replace-meal action, grocery combining and custom grocery items, pantry, backup/restore, recipe scaling, and website import remain available.

## Data and privacy
App data is stored in this browser's localStorage, using the same `prepplate-v4` key as earlier builds. Export a JSON backup before upgrading. A private GitHub repository does not make the deployed Render URL private. Social text is handled locally in the browser; the optional video file is not sent to a server.

## Limitations
Website importing relies on accessible structured recipe information. Recipe measurements and grocery normalization are best effort; verify amounts before shopping. Nutritional values depend on source data and may be incomplete. This is a testing build, not a verified production release.
