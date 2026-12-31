"use client";
import { useState } from "react";
export default function Contact() {
  const [sent, setSent] = useState("");
  return (
    <section className="band contact" id="contact">
      <div><h2>Tell us who it is for</h2><p>A wedding of six hundred, a team of twelve, one grandmother. Give us the occasion and the date, and we will suggest a box.</p></div>
      {sent ? <p className="sent" role="status">Thank you, {sent}. This is a demonstration site, so your note was not sent anywhere.<button className="text" onClick={() => setSent("")}>Write another</button></p> : (
        <form onSubmit={(e) => { e.preventDefault(); setSent(String(new FormData(e.currentTarget).get("name")).trim()); }}>
          <label htmlFor="c-name">Your name</label><input id="c-name" name="name" required pattern=".*\S.*" autoComplete="name" />
          <label htmlFor="c-mail">Email</label><input id="c-mail" name="email" type="email" required autoComplete="email" />
          <label htmlFor="c-occ">Occasion</label><select id="c-occ" name="occasion"><option>Wedding</option><option>Corporate gifting</option><option>Festival</option><option>Family celebration</option><option>Just because</option></select>
          <label htmlFor="c-msg">About the gift</label><textarea id="c-msg" name="message" rows={3} required />
          <button className="btn">Send enquiry</button>
        </form>)}
    </section>
  );
}
