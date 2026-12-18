const theme = document.getElementById('theme');
theme.onclick = () => {
    const root = document.documentElement;
    root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
    localStorage.setItem('nest-theme', root.dataset.theme);
};
const main = document.querySelector('main');
if (main) {
    const page = main.dataset.page;
    for (const form of main.querySelectorAll('form')) {
        const field = document.createElement('input');
        field.name = 'page';
        field.type = 'hidden';
        field.value = page;
        form.append(field);
        form.addEventListener('submit', () => {
            sessionStorage.setItem('scroll-' + page, String(window.scrollY));
        });
    }
    const pos = sessionStorage.getItem('scroll-' + page);
    if (pos) window.scrollTo(0, Number(pos));
    sessionStorage.removeItem('scroll-' + page);
    for (const element of document.querySelectorAll('time')) {
        element.textContent = new Date(element.dateTime).toLocaleString('en-GB',
            {dateStyle:'medium', timeStyle:'medium', timeZone:'Asia/Almaty'}) + ' · Almaty';
    }
    document.querySelector('nav .active')?.scrollIntoView({block:'nearest',inline:'nearest'});
}
