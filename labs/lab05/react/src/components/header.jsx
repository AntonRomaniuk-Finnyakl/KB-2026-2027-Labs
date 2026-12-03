const linkClass =
  'text-accent underline-offset-4 hover:text-accent-dark hover:underline focus:outline-2 focus:outline-offset-2 focus:outline-accent';

function Header({ theme, onToggleTheme }) {
  return (
    <header className="flex flex-col gap-6 rounded-lg border border-line border-l-8 border-l-accent bg-card p-6 shadow-md md:flex-row md:justify-between md:p-8">
      <div>
        <h1 className="mb-2 font-heading text-3xl font-bold tracking-tight text-ink md:text-4xl">
          Романюк Антон Олексійович
        </h1>
        <p className="text-lg text-muted">
          <strong className="text-ink">Позиція:</strong> Студент Кібербезпеки/2 курс
        </p>
        <button
          type="button"
          onClick={onToggleTheme}
          className="mt-4 rounded-md border-2 border-accent px-4 py-1.5 text-sm font-semibold text-accent transition hover:bg-accent hover:text-paper focus:outline-2 focus:outline-offset-2 focus:outline-accent"
        >
          {theme === 'dark' ? 'Світла тема' : 'Темна тема'}
        </button>
      </div>

      <ul className="space-y-1 text-sm">
        <li>Місто: Lviv/Львів</li>
        <li>
          Email:{' '}
          <a className={linkClass} href="mailto:anton.romaniuk.kb.2025@lpnu.ua">
            anton.romaniuk.kb.2025@lpnu.ua
          </a>
        </li>
        <li>
          Телефон:{' '}
          <a className={`whitespace-nowrap ${linkClass}`} href="tel:+380635903474">
            +38 (063) 590-34-74
          </a>
        </li>
        <li>
          GitHub:{' '}
          <a
            className={`font-semibold ${linkClass}`}
            href="https://github.com/AntonRomaniuk-Finnyakl"
            target="_blank"
            rel="noreferrer"
          >
            github.com/AntonRomaniuk-Finnyakl
          </a>
        </li>
      </ul>
    </header>
  );
}

export default Header;
