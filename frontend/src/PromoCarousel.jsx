import { useEffect, useState } from 'react';

/**
 * Два баннера меняются местами через CSS order — картинки не перезагружаются и не «пропадают».
 */
export default function PromoCarousel({ banner1, banner2, catalogUrl }) {
  const [swapped, setSwapped] = useState(false);

  useEffect(() => {
    const timer = window.setInterval(() => {
      setSwapped((value) => !value);
    }, 5000);
    return () => window.clearInterval(timer);
  }, []);

  const rowClass = swapped ? 'neko-promo-row is-swapped' : 'neko-promo-row';

  return (
    <>
      <section className={rowClass} aria-label="Акции">
        <a className="neko-promo-slot" href={catalogUrl}>
          <img src={banner1} alt="Снова в продаже" loading="eager" decoding="async" />
        </a>
        <a className="neko-promo-slot" href={catalogUrl}>
          <img src={banner2} alt="Мерч уже в наличии" loading="eager" decoding="async" />
        </a>
      </section>
      <div className="neko-promo-dots" aria-hidden="true">
        <button
          type="button"
          className={!swapped ? 'is-active' : ''}
          aria-label="Расположение баннеров 1"
          onClick={() => setSwapped(false)}
        />
        <button
          type="button"
          className={swapped ? 'is-active' : ''}
          aria-label="Расположение баннеров 2"
          onClick={() => setSwapped(true)}
        />
      </div>
    </>
  );
}
