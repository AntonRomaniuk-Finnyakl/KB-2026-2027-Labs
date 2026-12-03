import { useEffect, useState } from 'react';

const FORMSPREE_URL = 'https://formspree.io/f/xyewvnak';
const DELAY_MS = 60000; // 1 хвилина (для перевірки можна поставити 3000)

const inputClass =
  'w-full rounded-md border border-line bg-paper px-3 py-2 text-ink focus:outline-2 focus:outline-accent';

function ContactForm() {
  const [isOpen, setIsOpen] = useState(false);
  const [status, setStatus] = useState('');

  // Показати вікно через 1 хвилину, якщо користувач ще не закривав його в цій сесії
  useEffect(() => {
    if (sessionStorage.getItem('contactClosed')) return;
    const timer = setTimeout(() => setIsOpen(true), DELAY_MS);
    return () => clearTimeout(timer);
  }, []);

  const close = () => {
    setIsOpen(false);
    sessionStorage.setItem('contactClosed', '1');
  };

  // Закриття по Escape
  useEffect(() => {
    if (!isOpen) return;
    const onKey = (e) => {
      if (e.key === 'Escape') close();
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, [isOpen]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    const form = e.currentTarget;
    setStatus('Надсилання…');
    try {
      const response = await fetch(FORMSPREE_URL, {
        method: 'POST',
        body: new FormData(form),
        headers: { Accept: 'application/json' },
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      form.reset();
      setStatus('Дякуємо! Повідомлення надіслано.');
      setTimeout(close, 2000);
    } catch (err) {
      console.error(err);
      setStatus('Не вдалося надіслати. Спробуйте пізніше.');
    }
  };

  // Умовний рендеринг
  if (!isOpen) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/55 p-4"
      onClick={(e) => e.target === e.currentTarget && close()}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby="modal-title"
        className="relative max-h-[90vh] w-full max-w-md overflow-y-auto rounded-xl border border-line bg-card p-6 shadow-xl"
      >
        <button
          type="button"
          onClick={close}
          aria-label="Закрити"
          className="absolute right-3 top-2 text-2xl text-muted hover:text-accent"
        >
          ×
        </button>

        <h2 id="modal-title" className="mb-4 font-heading text-xl font-bold text-ink">
          Зворотний зв’язок
        </h2>

        <form action={FORMSPREE_URL} method="POST" onSubmit={handleSubmit} className="flex flex-col gap-3">
          <label className="flex flex-col gap-1 text-sm font-semibold">
            Ім’я
            <input type="text" name="name" required className={inputClass} />
          </label>
          <label className="flex flex-col gap-1 text-sm font-semibold">
            Email
            <input type="email" name="email" required className={inputClass} />
          </label>
          <label className="flex flex-col gap-1 text-sm font-semibold">
            Номер телефону
            <input type="tel" name="phone" className={inputClass} />
          </label>
          <label className="flex flex-col gap-1 text-sm font-semibold">
            Повідомлення
            <textarea name="message" rows="4" required className={inputClass} />
          </label>

          <button
            type="submit"
            className="rounded-md bg-accent px-4 py-2 font-semibold text-paper transition hover:bg-accent-dark focus:outline-2 focus:outline-offset-2 focus:outline-accent"
          >
            Надіслати
          </button>
          <p role="status" className="min-h-5 text-sm text-muted">{status}</p>
        </form>
      </div>
    </div>
  );
}

export default ContactForm;
