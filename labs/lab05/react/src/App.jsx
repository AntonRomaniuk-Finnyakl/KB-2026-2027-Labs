import { useEffect, useState } from 'react';
import Header from './components/header';
import Experience from './components/Experience';
import Education from './components/Education';
import Reviews from './components/Reviews';
import Footer from './components/Footer';
import ContactForm from './components/ContactForm';

// День: 07:00–21:00, у решту часу — ніч
function getAutoTheme() {
  const hour = new Date().getHours();
  return hour >= 7 && hour < 21 ? 'light' : 'dark';
}

function App() {
  const [theme, setTheme] = useState(getAutoTheme);
  const [manual, setManual] = useState(false);

  // Автоматичний вибір теми за часом (і перевірка щохвилини, поки не було ручного вибору)
  useEffect(() => {
    if (manual) return;
    setTheme(getAutoTheme());
    const id = setInterval(() => setTheme(getAutoTheme()), 60000);
    return () => clearInterval(id);
  }, [manual]);

  // Клас dark на <body>
  useEffect(() => {
    document.body.classList.toggle('dark', theme === 'dark');
  }, [theme]);

  const toggleTheme = () => {
    setManual(true);
    setTheme((t) => (t === 'dark' ? 'light' : 'dark'));
  };

  return (
    <div className="min-h-screen">
      <div className="mx-auto flex max-w-5xl flex-col gap-6 px-5 py-8">
        <Header theme={theme} onToggleTheme={toggleTheme} />
        <main className="grid grid-cols-1 items-start gap-6 md:grid-cols-3">
          <Experience />
          <Education />
        </main>
        <Reviews />
        <Footer />
      </div>
      <ContactForm />
    </div>
  );
}

export default App;
