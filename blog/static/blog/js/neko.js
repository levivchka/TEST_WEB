(function () {
    var burger = document.getElementById('nekoBurger');
    var nav = document.getElementById('nekoMobileNav');
    if (!burger || !nav) return;

    burger.addEventListener('click', function () {
        var open = nav.classList.toggle('is-open');
        burger.classList.toggle('is-active', open);
        burger.setAttribute('aria-expanded', open ? 'true' : 'false');
        document.body.classList.toggle('neko-menu-open', open);
    });

    nav.querySelectorAll('a').forEach(function (link) {
        link.addEventListener('click', function () {
            nav.classList.remove('is-open');
            burger.classList.remove('is-active');
            burger.setAttribute('aria-expanded', 'false');
            document.body.classList.remove('neko-menu-open');
        });
    });
})();
