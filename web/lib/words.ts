import type { Language, Risk, Situation } from "./api";

type Words = {
  title: string; intro: string; placeholder: string; label: string; check: string;
  checking: string; examples: string; privacy: string; again: string; deeper: string;
  risk: Record<Risk, string>; spam: string; why: string; whyLow: string; links: string; steps: string;
  done: string; situations: Record<Situation, string>; advice: string; similar: string;
  right: string; yes: string; no: string; thanks: string; failed: string; received: string;
  complaint: string; emergency: string;
};

export const WORDS: Record<Language, Words> = {
  en: {
    title: "Got a message you don't trust?",
    intro: "Paste it here. Satark tells you if it looks like a scam, why, and what to do next.",
    label: "The message", placeholder: "Paste the SMS, WhatsApp message, job offer or link",
    check: "Check message", checking: "Checking", examples: "Or try an example",
    privacy: "Phone, card and account numbers are removed before the message is saved. Names are not.",
    again: "Check another message", deeper: "First result. A deeper check is still running.",
    risk: {
      high: "This looks like a scam", caution: "Be careful with this message",
      low: "No clear signs of a scam",
    },
    spam: "This looks like spam",
    why: "Why", whyLow: "What we checked", links: "Links", steps: "What to do now",
    done: "What have you done so far?",
    situations: {
      nothing: "Nothing yet", clicked: "Opened the link", shared: "Shared an OTP, PIN or card",
      installed: "Installed an app", paid: "Paid money",
    },
    advice: "Official advice", similar: "Others reported something similar",
    right: "Was this result right?", yes: "Yes", no: "No", thanks: "Thank you, that is saved.",
    failed: "The check did not finish. Please try again.", received: "The message",
    complaint: "Prepare a complaint", emergency: "Lost money? Call 1930 now",
  },
  hi: {
    title: "Kisi message par shak hai?",
    intro: "Yahan paste karein. Satark batayega ki ye scam lagta hai ya nahi, kyon, aur ab kya karein.",
    label: "Message", placeholder: "SMS, WhatsApp message, job offer ya link paste karein",
    check: "Message check karein", checking: "Check ho raha hai", examples: "Ya ek example dekhein",
    privacy: "Phone, card aur account number save hone se pehle hata diye jaate hain. Naam nahi hatte.",
    again: "Dusra message check karein", deeper: "Ye pehla result hai. Poori jaanch abhi chal rahi hai.",
    risk: {
      high: "Ye scam lagta hai", caution: "Is message se savdhan rahein",
      low: "Scam ka koi saaf nishaan nahi mila",
    },
    spam: "Ye spam lagta hai",
    why: "Kyon", whyLow: "Humne kya dekha", links: "Links", steps: "Ab kya karein",
    done: "Aapne ab tak kya kiya hai?",
    situations: {
      nothing: "Kuch nahi", clicked: "Link khola", shared: "OTP, PIN ya card bataya",
      installed: "App install kiya", paid: "Paise bheje",
    },
    advice: "Official salah", similar: "Aur logon ne bhi aisa message report kiya",
    right: "Kya ye result sahi tha?", yes: "Haan", no: "Nahi", thanks: "Dhanyavaad, save ho gaya.",
    failed: "Check poora nahi hua. Phir se koshish karein.", received: "Message",
    complaint: "Shikayat taiyar karein", emergency: "Paise gaye? Abhi 1930 par call karein",
  },
};

export const EXAMPLES = [
  { name: "Bank KYC", text: "Dear SBI user, your YONO account will be blocked today. Update your PAN card now: http://sbi-kyc.xyz/pan" },
  { name: "Part-time job", text: "Hello, I am Riya from HR. Like YouTube videos from home and earn Rs 3000 per day. Message me on https://t.me/riya_hr99" },
  { name: "Bijli bill", text: "Priya upbhokta, aapka bijli connection aaj raat 9:30 baje kaat diya jayega. Turant hamare adhikari ko call karein 9876501234" },
  { name: "Real OTP", text: "482913 is your OTP to log in to Flipkart. It expires in 10 minutes. Do not share it with anyone." },
];

/** Hinglish reasons for the fixed warning signs. English ones come from the server. */
export const WHY_HI: Record<string, string> = {
  asks_for_code: "Ye OTP, PIN ya CVV maang raha hai. Koi bank ya company aapse ye nahi maangti.",
  remote_app: "Ye aisa app install karwana chahta hai jo aapka phone padh ya control kar sakta hai.",
  pay_first: "Kuch dene se pehle paise maang raha hai. Ye aam chaal hai.",
  fake_authority: "Police, CBI aur customs call par na arrest karte hain na paise lete hain.",
  prize: "Jis lottery mein aapne hissa nahi liya, wo aap jeet nahi sakte.",
  sure_profit: "Munafe ki guarantee koi nahi de sakta.",
  easy_job: "Video like karne ya hotel rate karne ke paise dena ek jaana-maana scam hai.",
  receive_with_pin: "Paise paane ke liye UPI PIN ya QR code ki zarurat kabhi nahi hoti.",
  threat_block: "Kuch band karne ki dhamki deta hai taaki aap ghabra jayein.",
  urgency: "Jaldi karwata hai taaki aap ruk kar jaanch na karein.",
  kyc_update: "Bank message bhej kar KYC ya PAN update nahi karwate.",
  money_from_family: "Log naye number se rishtedaar ban kar emergency ka bahana karte hain.",
  send_back: "Paise wapas bhejne se pehle apna bank balance khud dekhein.",
  secrecy: "Baat chhupane ko kehna dhokhe ka bada nishaan hai.",
};
