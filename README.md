# Prep & Plate v5: Selective meal planning and smarter groceries

## New in this version
- Each day has breakfast, lunch and dinner checkboxes. Uncheck a meal or a whole day to remove it from the plan and shopping list.
- **Generate selected meals** fills only checked slots; **Replace** changes only one checked meal.
- Grocery list combines equivalent amounts and ingredient names, ignoring simple prep descriptions. For example, 2 garlic cloves minced + 3 cloves garlic sliced = **5 garlic cloves**.
- Ambiguous ingredient lines and incompatible units remain separate rather than being combined incorrectly. Manually added groceries remain.

## Deploy on Render
1. Back up your saved recipes first from Settings. This update keeps the existing v4 browser storage key (`prepplate-v4`) to preserve your v4 data on the same site/browser.
2. Extract this ZIP and upload **the extracted files** to the root of your GitHub repository, replacing the existing files. Do not upload only the ZIP.
3. Commit to the branch connected to Render. Check Render Deploys for a successful deployment. If auto-deploy is disabled, trigger a manual deployment.
4. Open Prep & Plate on your Samsung, refresh, then open Planner. Uncheck unwanted slots and tap Generate selected meals.

## Notes
- The planner uses saved recipes and free TheMealDB search, and may repeat meals. It does not optimize nutrition or allergies.
- Recipe imports depend on the website's readable structured recipe data; some sites may block importing.
- Shopping consolidation is conservative and doesn't convert units (e.g., grams to cups). Verify grocery amounts before shopping.
- Data remains in your phone browser; there is no cloud account, authentication, or automatic sync. Existing v4 data stays only if you keep the same browser and site origin.
- Instagram/TikTok AI video extraction remains unavailable.
