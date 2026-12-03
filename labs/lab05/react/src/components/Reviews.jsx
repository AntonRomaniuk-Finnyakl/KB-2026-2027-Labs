import { useEffect, useState } from 'react';

const VARIANT = 23; // номер варіанта

function Reviews() {
  const [comments, setComments] = useState([]);
  const [status, setStatus] = useState('loading'); // loading | done | error

  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        const response = await fetch(`https://jsonplaceholder.typicode.com/posts/${VARIANT}/comments`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const data = await response.json();
        if (!cancelled) {
          setComments(data);
          setStatus('done');
        }
      } catch (err) {
        console.error(err);
        if (!cancelled) setStatus('error');
      }
    }

    load();
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <section className="rounded-lg border border-line bg-card p-6 shadow-sm">
      <h2 className="mb-4 border-b-2 border-accent pb-2 font-heading text-xl font-bold text-ink">
        Відгуки роботодавців
      </h2>

      {status === 'loading' && <p className="text-muted">Завантаження…</p>}
      {status === 'error' && <p className="text-muted">Не вдалося завантажити відгуки.</p>}

      <div className="grid gap-4 md:grid-cols-2">
        {comments.map((c) => (
          <article
            key={c.id}
            className="rounded-lg border border-line bg-paper p-4 transition hover:border-accent hover:shadow-md"
          >
            <h3 className="font-semibold capitalize text-ink">{c.name}</h3>
            <p className="mb-2 text-sm text-accent">{c.email}</p>
            <p className="whitespace-pre-line text-sm leading-relaxed">{c.body}</p>
          </article>
        ))}
      </div>
    </section>
  );
}

export default Reviews;
