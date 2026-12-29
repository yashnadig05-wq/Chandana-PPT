export const CATEGORIES = ["Wedding", "Corporate", "Personalised", "Festive", "Family", "Botanical"] as const;
export type Category = (typeof CATEGORIES)[number];
export type Product = { id: string; name: string; category: Category; price: number; line: string; about: string; inside: string[]; tone: string };

/** Frames in each rendered turntable (public/products/<id>-00.webp …). */
export const TURN = 16;

/** Demonstration catalogue: names, contents and prices are assumed. */
export const PRODUCTS: Product[] = [
  { id: "vivaah", name: "Vivaah", category: "Wedding", price: 4800, tone: "#6e3358", line: "Silk, sweets and two lit diyas",
    about: "The box a family sends home with the people who mattered most. A folded silk stole, motichoor laddoos and a pair of brass diyas, set on ivory tissue with fresh marigold.",
    inside: ["Rose silk stole, 200 × 70 cm", "Eight motichoor laddoos", "Two hand-turned brass diyas", "Marigold and rose heads"] },
  { id: "saptapadi", name: "Saptapadi", category: "Wedding", price: 12500, tone: "#8c5562", line: "A trousseau in three boxes",
    about: "Three nested boxes for the couple, meant to be opened slowly: one for the home, one for the kitchen, one for the two of them. Arrives stacked on loose marigold and rose.",
    inside: ["Large box: silk bed throw", "Middle box: brass serving set", "Small box: two silver-plated cups", "One handwritten card in each"] },
  { id: "karya", name: "Karya", category: "Corporate", price: 3200, tone: "#a9b78f", line: "Notebook, pen, copper bottle",
    about: "A first-day or tenth-year gift that stays on the desk. A Jamun notebook, a weighted brass pen and a hammered copper bottle, with your company's note on the card.",
    inside: ["A5 bound notebook, 192 pages", "Brass and lacquer pen", "Copper water bottle, 700 ml", "Company card, printed or handwritten"] },
  { id: "sabha", name: "Sabha", category: "Corporate", price: 5400, tone: "#5b2a4d", line: "Tea for the whole table",
    about: "For clients and boardrooms: two teas, two porcelain cups, roasted almonds and something sweet. Made to be opened with other people in the room.",
    inside: ["Darjeeling first flush, 75 g", "Kahwa blend, 60 g", "Two porcelain cups", "Roasted almonds, six laddoos"] },
  { id: "naam", name: "Naam", category: "Personalised", price: 3900, tone: "#b98282", line: "Built around one name",
    about: "It starts with a name and what you want to say to them. We set your words on an ivory card, then fill the box to suit the person you describe.",
    inside: ["Ivory card in your words", "Contents chosen from your brief", "Name on the outer sleeve", "Rose, jasmine and marigold heads"] },
  { id: "deepa", name: "Deepa", category: "Festive", price: 2900, tone: "#3b1433", line: "Seven lights for the threshold",
    about: "Six brass diyas and a lacquered candle, filled and ready to light the evening it arrives. The brass is made to be used again next year.",
    inside: ["Six brass diyas, wax filled", "Jamun lacquer candle, 180 g", "Marigold heads", "A small box of matches"] },
  { id: "parivaar", name: "Parivaar", category: "Family", price: 4200, tone: "#bccaa3", line: "Enough for everyone at home",
    about: "One box for a full house. Fifteen laddoos and four jars to pass around: almonds, green cardamom, cashews and rose petals for the evening's tea.",
    inside: ["Fifteen besan laddoos", "Almonds and cashews", "Green cardamom", "Dried rose petals"] },
  { id: "vanya", name: "Vanya", category: "Botanical", price: 3600, tone: "#7f8f68", line: "Saffron, cardamom, rose, attar",
    about: "Indian botanicals worth keeping on a shelf. Saffron threads, whole cardamom and rose petals in glass, a small bottle of attar and a tin of floral tea.",
    inside: ["Saffron threads, 2 g", "Whole green cardamom, 50 g", "Rose petals, 20 g", "Rose attar, 10 ml", "Floral tea, 40 g"] },
];
export const byId = (id: string) => PRODUCTS.find((p) => p.id === id);
