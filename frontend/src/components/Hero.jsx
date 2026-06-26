function Hero({ onGetStarted }) {
  return (
    <section className="relative overflow-hidden bg-[radial-gradient(circle_at_top_left,_#34d399_0,_transparent_34%),linear-gradient(135deg,_#0f172a_0%,_#134e4a_45%,_#0f766e_100%)]">
      <div className="mx-auto grid min-h-[560px] max-w-7xl items-center gap-10 px-4 py-16 sm:px-6 lg:grid-cols-[1fr_0.8fr] lg:px-8">
        <div className="animate-fade-up text-white">
          <p className="mb-4 inline-flex rounded-lg border border-white/20 bg-white/10 px-3 py-1 text-sm font-medium backdrop-blur">
            Personalized nutrition planning
          </p>
          <h2 className="max-w-3xl text-4xl font-bold leading-tight sm:text-5xl lg:text-6xl">
            Build calorie and macro targets from your body metrics.
          </h2>
          <p className="mt-5 max-w-2xl text-base leading-7 text-emerald-50 sm:text-lg">
            Enter your profile, calculate BMI, BMR, TDEE, and macro targets,
            then review a meal-plan dashboard designed for nutrition workflows.
          </p>
          <button
            type="button"
            onClick={onGetStarted}
            className="mt-8 rounded-lg bg-white px-6 py-3 text-sm font-semibold text-teal-900 shadow-lg shadow-teal-950/20 transition hover:-translate-y-1 hover:bg-emerald-50"
          >
            Get Started
          </button>
        </div>

        <div className="animate-fade-up rounded-lg border border-white/15 bg-white/10 p-5 text-white shadow-2xl shadow-slate-950/30 backdrop-blur">
          <div className="grid grid-cols-2 gap-3">
            {["BMI", "BMR", "TDEE", "Macros"].map((item) => (
              <div
                key={item}
                className="rounded-lg border border-white/15 bg-white/10 p-4"
              >
                <p className="text-sm text-emerald-100">{item}</p>
                <div className="mt-4 h-2 rounded-full bg-white/15">
                  <div className="h-2 w-2/3 rounded-full bg-emerald-300" />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}

export default Hero;
