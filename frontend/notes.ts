export const openings = {
  Heartfelt: ["With heartfelt wishes", "Sending a little joy your way"],
  "Warm and casual": [
    "Here’s a little something for you",
    "Hope this makes you smile",
  ],
  Funny: [
    "Surprise! No thank-you speech required",
    "Warning: may cause spontaneous smiling",
  ],
  Formal: ["With my best wishes", "Please accept this small gift"],
  "Short and simple": ["For you", "Enjoy"],
};
export type Tone = keyof typeof openings;
export const limits = { Short: 110, Medium: 210, Long: 340 };
export function suggest(
  tone: Tone,
  length: keyof typeof limits,
  version: number,
  occasion: string,
  relationship: string,
  detail: string,
) {
  const event = occasion.trim().slice(0, 32);
  const who: Record<string, string> = {
    mother: "Mom",
    father: "Dad",
    sister: "Sis",
    brother: "brother",
    friend: "my friend",
  };
  const address =
    tone === "Formal" ? undefined : who[relationship.toLowerCase()];
  const intro: Record<string, string> = {
    birthday: "Happy birthday",
    anniversary: "Happy anniversary",
    graduation: "Congratulations on your graduation",
    christmas: "Merry Christmas",
  };
  const greeting = event
    ? (intro[event.toLowerCase()] ?? "Celebrating " + event) +
      (address ? ", " + address : "") +
      "! "
    : "";
  const lead = greeting + openings[tone][version % 2] + ".";
  const extra =
    tone === "Formal"
      ? "I hope you find this useful and enjoyable."
      : tone === "Funny"
        ? "The wrapping is optional. The fun is encouraged."
        : "Wishing you a day filled with your favorite things.";
  const closing =
    "May there be plenty of time to enjoy it, in just the way you like best.";
  let text = lead;
  for (const line of [
    detail.trim(),
    length !== "Short" && extra,
    length === "Long" && closing,
  ]) {
    if (line && text.length + line.length + 1 <= limits[length])
      text += " " + line;
  }
  return text;
}
