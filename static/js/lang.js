(function () {
    const STORAGE_KEY = 'pariksha_pro_lang';

    function applyLanguage(lang) {
        document.documentElement.setAttribute('lang', lang);
        localStorage.setItem(STORAGE_KEY, lang);

        document.querySelectorAll('[data-gu][data-en]').forEach((el) => {
            el.textContent = lang === 'en' ? el.getAttribute('data-en') : el.getAttribute('data-gu');
        });

        document.querySelectorAll('.pp-lang-btn').forEach((btn) => {
            btn.classList.toggle('active', btn.getAttribute('data-lang') === lang);
        });
    }

    document.addEventListener('DOMContentLoaded', () => {
        const savedLang = localStorage.getItem(STORAGE_KEY) || 'gu';
        applyLanguage(savedLang);

        document.querySelectorAll('.pp-lang-btn').forEach((btn) => {
            btn.addEventListener('click', () => {
                applyLanguage(btn.getAttribute('data-lang'));
            });
        });
    });
})();
