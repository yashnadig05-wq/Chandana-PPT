import Film from "@/components/film/Film";
import Nav from "@/components/Nav";
import SmoothScroll from "@/components/SmoothScroll";
import Collections from "@/components/shop/Collections";
import Panels from "@/components/shop/Panels";
import Contact from "@/components/sections/Contact";
import Finale from "@/components/sections/Finale";
import Personalise from "@/components/sections/Personalise";
import { Corporate, Difference, Discover, Footer, Philosophy, Weddings } from "@/components/sections/Story";
import { StoreProvider } from "@/lib/store";
export default function Page() {
  return (
    <StoreProvider>
      <a className="skip-link" href="#collections">Skip the film and go to the gifts</a>
      <SmoothScroll /><Nav />
      <main><Film /><Discover /><Collections /><Weddings /><Corporate /><Personalise /><Difference /><Philosophy /><Contact /><Finale /></main>
      <Footer /><Panels />
    </StoreProvider>
  );
}
