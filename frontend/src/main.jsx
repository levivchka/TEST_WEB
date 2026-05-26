import { createRoot } from 'react-dom/client';
import PromoCarousel from './PromoCarousel.jsx';

const promoRoot = document.getElementById('neko-react-promo');

if (promoRoot) {
  const { banner1, banner2, catalogUrl } = promoRoot.dataset;
  createRoot(promoRoot).render(
    <PromoCarousel
      banner1={banner1}
      banner2={banner2}
      catalogUrl={catalogUrl || '/catalog/'}
    />,
  );
}
