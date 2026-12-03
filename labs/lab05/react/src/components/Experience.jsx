const card =
  'rounded-lg border border-line bg-card p-6 shadow-sm transition hover:border-accent hover:shadow-lg';
const h2 = 'mb-4 border-b-2 border-accent pb-2 font-heading text-xl font-bold text-ink';
const entry = 'border-b border-dashed border-line pb-5 last:border-b-0 last:pb-0';
const h3 = 'font-heading text-lg font-bold text-ink';
const period = 'mb-2 text-sm text-muted';
const list = 'list-disc space-y-1 pl-5 marker:text-accent';

function Experience() {
  return (
    <div className="flex flex-col gap-6 md:col-span-2">
      <section className={card}>
        <h2 className={h2}>Про себе</h2>
        <p className="leading-relaxed">Захоплююся графічним дизайном та обробкою зображень у Adobe Photoshop, а також опановую основи 3D-моделювання. Вивчаю програмування для всебічного технічного розвитку</p>
      </section>

      <section className={card}>
        <h2 className={h2}>Досвід роботи та проєкти</h2>

        <div className="space-y-5">
          <article className={entry}>
            <h3 className={h3}>Графічний дизайнер — Фріланс</h3>
            <p className={period}><em>Період: 2022-2024 </em></p>
            <p className="mb-2">Створення графічного дизайну на замовлення та ведення власного творчого профілю в TikTok</p>
            <ul className={list}>
              <li>Виконав перші комерційні замовлення на розробку графіки в Adobe Photoshop (від ідеї до фінального рендеру).</li>
              <li>Спілкувався із замовниками, узгоджував вимоги та вносив правки відповідно до побажань клієнтів.</li>
              <li>Публікував власні дизайнерські роботи та 3D-графіку в TikTok для формування портфоліо та залучення аудиторії.</li>
            </ul>
          </article>

          <article className={entry}>
            <h3 className={h3}>Університетська практика</h3>
            <p className={period}><em>Період: 2025-2026</em></p>
            <ul className={list}>
              <li>Виконання практичних завдань у межах навчання в університеті.</li>
              <li>Створення семантичної розмітки вебсторінок за допомогою HTML.</li>
            </ul>
          </article>
        </div>
      </section>
    </div>
  );
}

export default Experience;
