function LoadingSpinner() {
  return (
    <div className="card flex items-center gap-3 p-4 text-sm font-medium text-slate-600 dark:text-slate-200">
      <span className="h-5 w-5 animate-spin rounded-full border-2 border-emerald-500 border-t-transparent" />
      Calculating recommendation...
    </div>
  );
}

export default LoadingSpinner;
