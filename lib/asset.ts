export const asset = (p: string) => `${process.env.NEXT_PUBLIC_BASE || ""}${p}`;
export const inr = (n: number) => "₹" + n.toLocaleString("en-IN");
