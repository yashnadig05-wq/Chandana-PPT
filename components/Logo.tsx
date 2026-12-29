import { EMBLEM, TAGLINE, WORD } from "@/lib/logo";
export const Emblem = ({ className }: { className?: string }) => (
  <svg className={className} viewBox="456 295 342 367" aria-hidden="true"><path fill="currentColor" fillRule="evenodd" d={EMBLEM} /></svg>
);
export const Wordmark = ({ className }: { className?: string }) => (
  <svg className={className} viewBox="148 724 960 150" role="img" aria-label="ADARA"><path fill="currentColor" fillRule="evenodd" d={WORD} /></svg>
);
export const FullLogo = ({ className }: { className?: string }) => (
  <svg className={className} viewBox="148 295 960 682" role="img" aria-label="ADARA. Thoughtfully given"><path fill="currentColor" fillRule="evenodd" d={EMBLEM + WORD + TAGLINE} /></svg>
);
