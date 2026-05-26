/**
 * Карусель промо-баннеров (логика как в React PromoCarousel.jsx).
 * Меняем местами блоки через CSS order — src картинок не трогаем.
 */
(function () {
    var root = document.getElementById('neko-react-promo');
    if (!root) return;

    var banner1 = root.dataset.banner1;
    var banner2 = root.dataset.banner2;
    var catalogUrl = root.dataset.catalogUrl || '/catalog/';
    var swapped = false;

    root.innerHTML =
        '<section class="neko-promo-row" aria-label="Акции" id="nekoPromoRow">' +
        '<a class="neko-promo-slot" href="' + catalogUrl + '">' +
        '<img src="' + banner1 + '" alt="Снова в продаже" loading="eager" decoding="async">' +
        '</a>' +
        '<a class="neko-promo-slot" href="' + catalogUrl + '">' +
        '<img src="' + banner2 + '" alt="Мерч уже в наличии" loading="eager" decoding="async">' +
        '</a>' +
        '</section>' +
        '<div class="neko-promo-dots" aria-hidden="true">' +
        '<button type="button" class="is-active" data-index="0" aria-label="Баннеры вариант 1"></button>' +
        '<button type="button" data-index="1" aria-label="Баннеры вариант 2"></button>' +
        '</div>';

    var row = document.getElementById('nekoPromoRow');
    var dots = root.querySelectorAll('.neko-promo-dots button');

    function applyState() {
        row.classList.toggle('is-swapped', swapped);
        dots.forEach(function (btn) {
            var active = Number(btn.dataset.index) === (swapped ? 1 : 0);
            btn.classList.toggle('is-active', active);
        });
    }

    dots.forEach(function (btn) {
        btn.addEventListener('click', function () {
            swapped = Number(btn.dataset.index) === 1;
            applyState();
        });
    });

    window.setInterval(function () {
        swapped = !swapped;
        applyState();
    }, 5000);
})();
