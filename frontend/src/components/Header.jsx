function Header({ isDarkMode, onToggleDarkMode }) {
  return (
    <header className="sticky top-0 z-30 border-b border-white/40 bg-white/75 backdrop-blur-xl dark:border-white/10 dark:bg-slate-950/70">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6 lg:px-8">
        <div>
          <p className="text-sm font-semibold tracking-wide text-emerald-600 dark:text-emerald-300">
            Human Nutrition
          </p>
          <h1 className="text-lg font-semibold text-slate-950 dark:text-white">
            Recommendation System
          </h1>
        </div>
        <button
          type="button"
          onClick={onToggleDarkMode}
          className="rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 transition hover:-translate-y-0.5 hover:border-emerald-300 hover:text-emerald-700 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200 dark:hover:border-emerald-400 dark:hover:text-emerald-200"
        >
          {isDarkMode ? "Light Mode" : "Dark Mode"}
        </button>
      </div>
    </header>
  );
}

export default Header;
