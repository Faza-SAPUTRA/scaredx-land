Verify the dark/light theme toggle works correctly on the every pages in this workspace
page. Specifically check:
- Every text, background, border, and shadow element switches correctly when 
  toggled — nothing stays hardcoded to the old dark-only values.
- Any page-specific interactive elements (e.g. the pricing page's Monthly/
  Lifetime toggle switch, the trust center's pulsing status dot, the cookie 
  policy's preference toggles, form inputs, search/filter fields) render 
  correctly in both themes using the same token table from the setup step — 
  not left behind in a dark-only style.
- Animations and motion still behave identically in both themes.
- The theme choice persists when navigating from this page to another page 
  and back.

If you find any hardcoded color left over from before the toggle was added, 
fix it to use the theme tokens instead. Don't change anything else about the 
page while doing this — this is a verification/fix pass only, not a redesign