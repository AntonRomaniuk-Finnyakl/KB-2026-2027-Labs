'use strict';

const VARIANT = 23;              // номер варіанта (для коментарів)
const MODAL_DELAY_MS = 60000;    // 1 хвилина (для перевірки можна поставити 3000)

/* ---------- 1. Системна інформація → localStorage → футер ---------- */
function saveSystemInfo() {
    const nav = navigator;
    const info = {
        userAgent: nav.userAgent,
        platform: nav.userAgentData?.platform ?? nav.platform,
        browserBrands: nav.userAgentData?.brands?.map((b) => `${b.brand} ${b.version}`).join(', '),
        vendor: nav.vendor,
        language: nav.language,
        languages: nav.languages?.join(', '),
        cookieEnabled: nav.cookieEnabled,
        onLine: nav.onLine,
        cpuCores: nav.hardwareConcurrency,
        deviceMemoryGB: nav.deviceMemory,
        screen: `${screen.width}x${screen.height}`,
        pixelRatio: window.devicePixelRatio,
        timeZone: Intl.DateTimeFormat().resolvedOptions().timeZone,
    };

    try {
        for (const [key, value] of Object.entries(info)) {
            if (value !== undefined && value !== '') {
                localStorage.setItem(key, String(value)); // localStorage зберігає лише рядки
            }
        }
    } catch (err) {
        console.error('localStorage недоступний:', err);
    }
}

function renderStorageInfo() {
    const list = document.getElementById('storage-info');
    list.textContent = '';
    try {
        for (let i = 0; i < localStorage.length; i++) {
            const key = localStorage.key(i);
            const li = document.createElement('li');
            const label = document.createElement('strong');
            label.textContent = `${key}: `;
            li.append(label, localStorage.getItem(key));
            list.append(li);
        }
    } catch (err) {
        list.textContent = 'localStorage недоступний.';
    }
}

/* ---------- 2. Коментарі з JSONPlaceholder ---------- */
async function loadReviews() {
    const list = document.getElementById('reviews-list');
    try {
        const response = await fetch(`https://jsonplaceholder.typicode.com/posts/${VARIANT}/comments`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const comments = await response.json();

        list.textContent = '';
        comments.forEach((comment) => {
            const card = document.createElement('article');
            card.className = 'review';

            const name = document.createElement('h3');
            name.textContent = comment.name;

            const email = document.createElement('p');
            email.className = 'review__email';
            email.textContent = comment.email;

            const body = document.createElement('p');
            body.textContent = comment.body;

            card.append(name, email, body);
            list.append(card);
        });
    } catch (err) {
        console.error(err);
        list.textContent = 'Не вдалося завантажити відгуки.';
    }
}

/* ---------- 3. Модальне вікно з формою ---------- */
const modal = document.getElementById('contact-modal');
const form = document.getElementById('contact-form');
const formStatus = document.getElementById('form-status');

function openModal() {
    modal.hidden = false;
    form.elements.name.focus();
}

function closeModal() {
    modal.hidden = true;
    try { sessionStorage.setItem('contactClosed', '1'); } catch (err) { /* ігноруємо */ }
}

function initModal() {
    let alreadyClosed = false;
    try { alreadyClosed = sessionStorage.getItem('contactClosed') === '1'; } catch (err) { /* ігноруємо */ }
    if (!alreadyClosed) setTimeout(openModal, MODAL_DELAY_MS);

    document.getElementById('modal-close').addEventListener('click', closeModal);
    modal.addEventListener('click', (e) => { if (e.target === modal) closeModal(); });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !modal.hidden) closeModal(); });

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        formStatus.textContent = 'Надсилання…';
        try {
            const response = await fetch(form.action, {
                method: 'POST',
                body: new FormData(form),
                headers: { Accept: 'application/json' },
            });
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            form.reset();
            formStatus.textContent = 'Дякуємо! Повідомлення надіслано.';
            setTimeout(closeModal, 2000);
        } catch (err) {
            console.error(err);
            formStatus.textContent = 'Не вдалося надіслати. Спробуйте пізніше.';
        }
    });
}

/* ---------- 4. Денна / нічна тема ---------- */
const themeBtn = document.getElementById('theme-toggle');
let manualTheme = false;

function getAutoTheme() {
    const hour = new Date().getHours();
    return hour >= 7 && hour < 21 ? 'light' : 'dark'; // день: 07:00–21:00
}

function applyTheme(theme) {
    document.documentElement.dataset.theme = theme;
    themeBtn.textContent = theme === 'dark' ? 'Світла тема' : 'Темна тема';
}

function initTheme() {
    applyTheme(getAutoTheme());

    themeBtn.addEventListener('click', () => {
        manualTheme = true; // після ручного вибору автоперемикання вимикаємо
        applyTheme(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark');
    });

    // щохвилини перевіряємо час, поки користувач не змінив тему вручну
    setInterval(() => {
        if (!manualTheme) applyTheme(getAutoTheme());
    }, 60000);
}

/* ---------- Запуск ---------- */
initTheme();
saveSystemInfo();
renderStorageInfo();
loadReviews();
initModal();
