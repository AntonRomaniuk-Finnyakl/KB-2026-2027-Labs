const card =
  'rounded-lg border border-line bg-card p-6 shadow-sm transition hover:border-accent hover:shadow-lg';
const h2 = 'mb-4 border-b-2 border-accent pb-2 font-heading text-xl font-bold text-ink';
const list = 'list-disc space-y-3 pl-5 marker:text-accent';

function Education() {
  return (
    <aside className="flex flex-col gap-6">
      <section className={card}>
        <h2 className={h2}>Освіта</h2>
        <article>
          <h3 className="mb-1 font-heading text-lg font-bold text-ink">Національний університет "Львівська Політехніка"</h3>
          <p><strong>Спеціальність:</strong> Кібербезпека</p>
          <p className="text-sm text-muted"><em>Роки навчання: 2025 – 2029</em></p>
        </article>
      </section>

      <section className={card}>
        <h2 className={h2}>Навички</h2>
        <ul className={list}>
          <li><strong className="text-accent">Мови програмування та технології:</strong> Python, HTML, Git</li>
          <li><strong className="text-accent">Інструменти та ПЗ:</strong> VS Code, Cisco Packet Tracer, Adobe Photoshop, Adobe After Effects, Blender </li>
          <li><strong className="text-accent">Іноземні мови:</strong> Англійська — B1</li>
        </ul>
      </section>
    </aside>
  );
}

export default Education;
