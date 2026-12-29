import { asset } from "@/lib/asset";
import { PRODUCTS } from "@/lib/products";
import { Card } from "../shop/Collections";

export const Discover = () => (
  <section className="band discover" id="discover">
    <h2>A gift is the part of the celebration that goes home with someone.</h2>
    <p>ADARA makes gift boxes for the moments Indian families already know how to mark: the wedding, the new job, the first Diwali in a new house. We choose what goes inside, build the box around it and write the card by name, so it feels like it came from you.</p>
  </section>
);
export const Weddings = () => (
  <section className="weddings" id="weddings">
    <div className="weddings-pic">
      <img src={asset("/stills/wedding.webp")} alt="ADARA boxes on carved plinths in a wedding pavilion hung with marigold" width={1920} height={1080} loading="lazy" />
      <div className="weddings-title"><h2>For the wedding, and everyone who came</h2><p>Invitations, trousseau, return gifts. One family of boxes, matched to your palette and packed for every guest by name.</p><a className="btn" href="#contact">Plan wedding gifts</a></div>
    </div>
    <div className="band weddings-row">
      <figure className="arch"><img src={asset("/people/mandap.webp")} alt="A couple at the mandap, surrounded by family" loading="lazy" /></figure>
      {PRODUCTS.filter((p) => p.category === "Wedding").map((p) => <Card key={p.id} p={p} />)}
    </div>
  </section>
);
export const Corporate = () => (
  <section className="corporate" id="corporate">
    <img src={asset("/stills/corporate.webp")} alt="Rows of closed ADARA boxes, one lifted above the rest" width={1920} height={1080} loading="lazy" />
    <div className="corporate-text">
      <h2>Two hundred boxes, each one meant for somebody</h2>
      <dl>
        <div><dt>Welcome and work anniversaries</dt><dd>A gift on the desk the morning it matters.</dd></div>
        <div><dt>Clients and partners</dt><dd>Your note inside, our box outside.</dd></div>
        <div><dt>Festivals and company days</dt><dd>One order, sent to an office or to every home address.</dd></div>
      </dl>
      <a className="btn dark" href="#contact">Discuss a company order</a>
    </div>
  </section>
);
export const Difference = () => (
  <section className="difference" id="difference">
    <img src={asset("/stills/macro.webp")} alt="Close view of the pista emblem printed on a Jamun lid" width={1600} height={1000} loading="lazy" />
    <div className="difference-text">
      <h2>The ADARA difference</h2>
      <ul>
        <li><strong>The box is kept.</strong> Rigid board, a floral wrap and a lid that lifts slowly. It ends up holding letters.</li>
        <li><strong>The card is yours.</strong> Your words on ivory stock, with their name first.</li>
        <li><strong>Someone checks.</strong> Each box is packed to order and looked over before the lid goes on.</li>
        <li><strong>We mind the date.</strong> Tell us the day it should be opened. We work back from there.</li>
      </ul>
    </div>
  </section>
);
export const Philosophy = () => (
  <section className="band philosophy" id="story">
    <figure className="arch tall"><img src={asset("/people/family.webp")} alt="A family at home, sharing a gift" loading="lazy" /></figure>
    <div>
      <h2>Thought first. Then the gift.</h2>
      <p>Most people forget what a thing cost. They remember that you knew their favourite tea, spelt their mother’s name correctly, and wrapped it as if it mattered.</p>
      <p>So we begin with the person. Quality is what makes a gift last, and presentation is how it says hello, but thought is the part they keep.</p>
    </div>
  </section>
);
export const Footer = () => (
  <footer className="footer">
    <nav aria-label="Footer"><a href="#collections">Collections</a><a href="#weddings">Weddings</a><a href="#corporate">Corporate</a><a href="#personalised">Personalised</a><a href="#story">Our Story</a><a href="#contact">Contact</a><a href="#top">Watch the film again</a></nav>
    <p>A demonstration store: products, prices and services are illustrative. People photographed and filmed by contributors to <a href="https://www.pexels.com" rel="noreferrer">Pexels</a>.</p>
  </footer>
);
