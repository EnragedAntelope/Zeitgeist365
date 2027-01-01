// Zeitgeist365 Home Screen widget for the free Scriptable app on iPhone and iPad.
// New script > paste this > add a Scriptable widget (medium or large) > choose this script.
const SITE = "https://enragedantelope.github.io/Zeitgeist365/";
const now = new Date();
const two = n => String(n).padStart(2, "0");
const day = await new Request(`${SITE}api/${two(now.getMonth() + 1)}-${two(now.getDate())}.json`).loadJSON();
const mains = day.options.filter(o => o.main); // the ones that say the date
const pick = mains[Math.floor(Math.random() * mains.length)];
const widget = new ListWidget();
widget.backgroundColor = new Color("#2a1533");
widget.setPadding(0, 0, 0, 0);
widget.url = pick.link;
const picture = widget.addImage(await new Request(`${SITE}cards/${pick.id}.jpg`).loadImage());
picture.centerAlignImage();
picture.applyFittingContentMode();
widget.refreshAfterDate = new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1, 0, 2);
Script.setWidget(widget);
if (!config.runsInWidget) await widget.presentLarge();
Script.complete();
