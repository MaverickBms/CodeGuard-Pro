/* Resolve the saved theme before stylesheets are painted.
   Kept separate from codeguard.js so the preference is available during HTML parsing. */
(function () {
  const validThemes = [
    "light", "dark", "high-contrast", "retro-pixel", "cyberpunk", "fantasy",
    "sci-fi", "warrior", "mage", "rogue", "paladin", "dark-mage"
  ];

  try {
    const saved = localStorage.getItem("cg-theme");
    const legacy = localStorage.getItem("codeguard-tema");
    const theme = validThemes.includes(saved)
      ? saved
      : (validThemes.includes(legacy) ? legacy : "light");
    document.documentElement.setAttribute("data-theme", theme);
  } catch (error) {
    document.documentElement.setAttribute("data-theme", "light");
  }
})();
