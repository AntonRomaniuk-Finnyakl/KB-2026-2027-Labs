import { useEffect, useState } from 'react';

function Footer() {
  const [info, setInfo] = useState([]);

  // Один раз при монтуванні: зчитуємо дані браузера, зберігаємо в localStorage і читаємо назад
  useEffect(() => {
    const data = {
      userAgent: navigator.userAgent,
      platform: navigator.platform,
      language: navigator.language,
      screen: `${screen.width}x${screen.height}`,
    };

    try {
      Object.entries(data).forEach(([key, value]) => localStorage.setItem(key, value));
      setInfo(Object.keys(data).map((key) => [key, localStorage.getItem(key)]));
    } catch (err) {
      console.error('localStorage недоступний:', err);
    }
  }, []);

  return (
    <footer className="border-t border-line pt-6 text-sm text-muted">
      <p className="text-center">© 2026 Романюк Антон Олексійович. Усі права захищено.</p>

      <section className="mt-4 rounded-lg border border-line bg-card p-4 text-xs">
        <h3 className="mb-2 font-semibold text-ink">Дані в localStorage</h3>
        <ul className="space-y-1">
          {info.map(([key, value]) => (
            <li key={key} className="break-words">
              <strong className="text-ink">{key}:</strong> {value}
            </li>
          ))}
        </ul>
      </section>
    </footer>
  );
}

export default Footer;
