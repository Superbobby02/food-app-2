# Prep & Plate v6: Protein-varied planning and simplified groceries

## Improvements
- Automatically generates only your checked meal slots, balancing **protein variety** with **overlap of ingredients** to reduce the number of distinct grocery items.
- The replacement button also considers proteins and existing ingredients while leaving other meals unchanged.
- Grocery quantities combine compatible unit synonyms and simple preparation differences. Examples: `2 garlic cloves minced + 3 cloves garlic sliced = 5 garlic cloves`, `1 tbsp olive oil + 2 tablespoons olive oil = 3 tbsp olive oil`, `2 onions diced + 3 onions chopped = 5 onions`.
- Preserves manually added groceries, meal selection, recipe editing, fraction scaling, pantry, and backups.

## Updating GitHub and Render
1. In the existing app, use Settings to export a backup before updating.
2. Extract this ZIP, then upload the extracted files (not the ZIP) to the root of the GitHub repository linked to Render, replacing the old files.
3. Commit to the connected branch and check Render's Deploys page. If auto-deploy is disabled, trigger a manual deploy.
4. Refresh the site on Android and check the Planner and Groceries screens.

## Important limitations
- This is a heuristic, not an optimization guaranteed to minimize grocery cost or waste. It recognizes protein types mainly from recipe names, so misclassification is possible.
- It does not automatically account for allergies, exact nutrition targets, packaging sizes, pantry subtraction, or ingredient substitutions.
- Ingredients with incompatible or unclear units are deliberately left separate. Review the list before shopping.
- Browser storage key stays `prepplate-v4` to preserve existing v4/v5 data when the site URL and browser are unchanged. Export backups regularly.
- Online recipe discovery uses TheMealDB's development API; website imports depend on the source's structured data and accessibility. TikTok/Instagram video analysis is not connected.
