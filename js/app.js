'use strict';

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const root = document.documentElement;

initTheme();
initMobileMenu();
initFilters();
bindCoverErrors();
$('#year').textContent = new Date().getFullYear();

/* ============ ТЕМА ============ */
function initTheme() {
    const saved = localStorage.getItem('vireist-theme');
    if (saved) setTheme(saved, true);
    $('#theme-btn').addEventListener('click', () =>
        setTheme(root.dataset.theme === 'dark' ? 'light' : 'dark'));
}

function setTheme(t, silent) {
    const animate = !silent && matchMedia('(prefers-reduced-motion: no-preference)').matches;
    if (animate) root.classList.add('theme-anim');
    root.dataset.theme = t;
    if (!silent) localStorage.setItem('vireist-theme', t);
    $('#theme-btn').textContent = t === 'dark' ? '☀' : '☾';
    if (animate) {
        clearTimeout(setTheme._t);
        setTheme._t = setTimeout(() => root.classList.remove('theme-anim'), 500);
    }
}

/* ============ МОБИЛЬНОЕ МЕНЮ ============ */
function initMobileMenu() {
    const drawer = $('#nav-drawer');
    const backdrop = $('#nav-backdrop');
    $('#nav-drawer-list').innerHTML = $('#main-nav').innerHTML;

    const open = () => {
        drawer.classList.add('open');
        backdrop.classList.add('open');
        document.body.classList.add('no-scroll');
        drawer.setAttribute('aria-hidden', 'false');
    };
    const close = () => {
        drawer.classList.remove('open');
        backdrop.classList.remove('open');
        document.body.classList.remove('no-scroll');
        drawer.setAttribute('aria-hidden', 'true');
    };

    $('#nav-open').addEventListener('click', open);
    $('#nav-close').addEventListener('click', close);
    backdrop.addEventListener('click', close);
    drawer.addEventListener('click', e => { if (e.target.closest('a')) close(); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
}

/* ============ ФИЛЬТРЫ ПО КАТЕГОРИЯМ ============ */
function initFilters() {
    const cards = $$('.case-card');
    const total = cards.length;
    const count = $('#projects-count');
    const empty = $('#catalog-empty');

    $('#category-filters').addEventListener('click', e => {
        const btn = e.target.closest('.chip');
        if (!btn) return;
        $$('#category-filters .chip').forEach(c => c.classList.remove('active'));
        btn.classList.add('active');

        const cat = btn.dataset.category;
        let shown = 0;
        cards.forEach(card => {
            const visible = cat === 'all' || card.dataset.category === cat;
            card.hidden = !visible;
            if (visible) shown++;
        });
        count.textContent = cat === 'all'
            ? 'Всего материалов: ' + total
            : 'Показано: ' + shown + ' из ' + total;
        empty.hidden = shown !== 0;
    });
}

/* ============ ФОЛБЭК ОБЛОЖЕК ============ */
function bindCoverErrors() {
    $$('.case-cover img').forEach(img =>
        img.addEventListener('error', () => {
            img.parentNode.classList.add('empty');
            img.remove();
        }));
}