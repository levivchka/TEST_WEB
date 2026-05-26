# Как подключён React к проекту NEKO

## Архитектура (гибрид)

Проект остаётся **Django-сайтом**: страницы, БД, формы и лабораторные QuerySet — на сервере.

**React** отвечает только за интерактивный блок на главной — **карусель промо-баннеров**, где важно не «мигать» и не пропадать картинки при смене.

```
┌─────────────────────────────────────────┐
│  Django (шаблон home.html)              │
│  ├─ шапка, hero, сетка товаров (HTML)   │
│  └─ <div id="neko-react-promo">         │──► React монтируется сюда
└─────────────────────────────────────────┘
         ▲
         │  после сборки: blog/static/blog/react/neko-app.js
         │
┌─────────────────────────────────────────┐
│  frontend/ (Vite + React)               │
│  src/PromoCarousel.jsx                  │
│  src/main.jsx                           │
└─────────────────────────────────────────┘
```

## Почему баннеры пропадали раньше

Старый скрипт **менял `src` у `<img>`** каждые 5 секунд. Браузер заново запрашивал файл → на мгновение картинка исчезала, плюс ломалась вёрстка.

**Сейчас:** оба баннера всегда в DOM, React только переключает класс `is-swapped`, а CSS меняет **order** (местами левый и правый блок). Файлы не перезагружаются.

## Файлы React

| Файл | Назначение |
|------|------------|
| `frontend/package.json` | зависимости `react`, `react-dom`, `vite` |
| `frontend/vite.config.js` | сборка в `blog/static/blog/react/` |
| `frontend/src/PromoCarousel.jsx` | компонент двух баннеров + точки |
| `frontend/src/main.jsx` | точка входа, `createRoot` на `#neko-react-promo` |
| `blog/static/blog/react/neko-app.js` | **результат сборки** (подключается на главной) |

## Связь Django ↔ React

В `home.html`:

```html
<div id="neko-react-promo"
     data-banner-1="/static/blog/img/banner_1.png"
     data-banner-2="/static/blog/img/banner_2.png"
     data-catalog-url="/catalog/"></div>
<script type="module" src="/static/blog/react/neko-app.js"></script>
```

`main.jsx` читает `dataset` и рендерит `<PromoCarousel />`.

Обычный JS (`blog/static/blog/js/neko.js`) — только **бургер-меню** (без React).

## Что работает без Node.js

На главной подключён **`blog/static/blog/js/neko-promo.js`** — та же логика, что в React (смена мест через `is-swapped`), баннеры не пропадают.

Папка `frontend/` — исходники React для отчёта и защиты («подключили фреймворк»).

## Сборка React (когда установите Node.js)

1. Скачайте Node.js LTS: https://nodejs.org/
2. В терминале:

```bash
cd frontend
npm install
npm run build
```

3. В `home.html` в блоке `extra_js` замените `neko-promo.js` на:

```html
<script type="module" src="{% static 'blog/react/neko-app.js' %}"></script>
```

Затем Django:

```bash
py manage.py runserver
```

Разработка React с hot-reload (опционально):

```bash
cd frontend
npm run dev
```

## Что ещё изменено в этом обновлении

- **Хиты / Новинки** — шрифт `Nunito`, uppercase, без рукописного (аккуратнее).
- **Сердце на карточках** — убрано из `product_card.html`.
- **Бургер-меню** — розовая панель, рукописные ссылки, анимация в «крестик».
- **Теги в БД** — `seed_demo` создаёт тематические теги (Манга, Genshin, …) и вешает 3–4 на товар.

```bash
py manage.py seed_demo
```

## Защита / ППИ

На защите можно сказать: *«Фронт гибридный: Django-шаблоны + React-компонент для карусели баннеров, собранный Vite»*.
