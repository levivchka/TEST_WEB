/**
 * Карусель промо-баннеров без смены src — только CSS class is-swapped (order).
 * Дублирует логику React-компонента PromoCarousel.jsx.
 */
(function () {
    var root = document.getElementById('neko-react-promo');
    if (!root) return;

    var banner1 = root.dataset.banner1;
    var banner2 = root.dataset.banner2;
    var catalogUrl = root.dataset.catalogUrl || '/catalog/';
    if (!banner1 || !banner2) return;

    var swapped = false;

    root.innerHTML =
        '<section class="neko-promo-row" id="nekoPromoRow" aria-label="Акции">' +
        '  <a class="neko-promo-slot" href="' + catalogUrl + '">' +
        '    <img src="' + banner1 + '" alt="Снова в продаже" loading="eager" decoding="async">' +
        '  </a>' +
        '  <a class="neko-promo-slot" href="' + catalogUrl + '">' +
        '    <img src="' + banner2 + '" alt="Мерч уже в наличии" loading="eager" decoding="async">' +
        '  </a>' +
        '</section>' +
        '<div class="neko-promo-dots" id="nekoPromoDots" aria-hidden="true">' +
        '  <button type="button" class="is-active" data-index="0" aria-label="Баннеры позиция 1"></button>' +
        '  <button type="button" data-index="1" aria-label="Баннеры позиция 2"></button>' +
        '</div>';

    var row = document.getElementById('nekoPromoRow');
    var dots = document.getElementById('nekoPromoDots').querySelectorAll('button');

    function applyState() {
        row.classList.toggle('is-swapped', swapped);
        dots[0].classList.toggle('is-active', !swapped);
        dots[1].classList.toggle('is-active', swapped);
    }

    function toggle() {
        swapped = !swapped;
        applyState();
    }

    dots.forEach(function (btn) {
        btn.addEventListener('click', function () {
            swapped = btn.dataset.index === '1';
            applyState();
        });
    });

    window.setInterval(toggle, 5000);
})();
