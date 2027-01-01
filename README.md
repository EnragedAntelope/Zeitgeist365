# Zeitgeist365

A nerdy TV or movie screenshot for every day of the year, on a retro TV whose living room redecorates itself to match the show.

366 days (February 29 included), 658 screenshots. Heavy on The Simpsons, Star Wars and Twin Peaks, with Futurama, Star Trek, The Twilight Zone, Seinfeld and a few dozen films filling in. On days with more than one, the site picks at random and there is a button for another.

Each picture earns its date: someone says it on screen, it happens in the story, it premiered that day, it's someone's birthday, or it's a real (or "real") holiday.

## Put it online

It is plain files: no server, no database, no keys.

**GitHub Pages.** Merge this branch into `main`, then go to Settings > Pages > Source and choose **GitHub Actions**. The included job publishes on every push and once a day, so the RSS feed moves on. Pages on a *private* repository needs a paid GitHub plan, and the published site is public either way.

**Netlify, Cloudflare Pages and the like** also work from a private repository. Build command: `pip install pillow && python3 tools/build.py --cards`. Publish folder: the repository root. Put your address in `data/site.json` first. To keep the RSS feed current there, have the host rebuild once a day.

**On your own computer:**

```
pip install pillow
python3 tools/build.py --cards
python3 -m http.server
```

Then open http://localhost:8000. The `--cards` step draws the wallpapers, about 170 MB, which is why they are not in the repository.

## Use it from other things

`use.html` has copy-and-paste steps for each of these, with your site's address filled in.

- iPhone and iPad: a daily lock screen with Shortcuts, or a Home Screen widget with Scriptable
- Android: a daily wallpaper with an automation app
- Windows and Mac: a small script in `extras/` that changes the desktop every day
- Calendar: subscribe to `calendar.ics`
- Websites: `<iframe src="https://YOUR-SITE/embed.html" width="640" height="360"></iframe>`, with `?date=05-04`, `&option=2` or `?caption=0` if you want them
- Feed readers: `feed.xml` (RSS) or `feed.json`

For apps, everything is a file named after the date, so the device uses its own clock and there are no time zone surprises:

- `api/01-01.json`: one day, with every option
- `api/days.json`: the whole year
- `api/today.json`: today by UTC, refreshed by the daily job
- `img/01-01.webp`: the plain screenshot. Second and third options are `01-01-2`, `01-01-3`
- `cards/01-01.jpg`: 1600 x 900 with the date and quote on it
- `phone/01-01.jpg`: 1080 x 2340 with the date and quote on it

## Change or add a screenshot

Everything lives in `data/screenshots.json`. Each day is a list, and the first entry is the main one.

1. Save the picture as `img/MM-DD.webp`, or `img/MM-DD-2.webp` for a second option, and so on in list order.
2. Add or edit the entry:
   - `title`, `show`, `where` (episode or film and year), `why` (the line under the TV) and `credit`
   - `quote`: the subtitle. Use ` / ` for a line break, or leave it empty
   - `kind`: `said`, `canon`, `holiday`, `aired`, `born` or `real`
   - `theme`: which living room. `simpsons`, `starwars`, `twinpeaks`, `futurama`, `trek`, `zone` or `seventies`
   - `"baked": true` if the words are already in the picture, `"clear": true` to put the caption under it instead of over it
3. Run `python3 tools/build.py --cards MM-DD`. It checks everything and tells you what is missing.

## Credits

Frames come from [Frinkiac](https://frinkiac.com) and [Morbotron](https://morbotron.com), [FilmGrab](https://film-grab.com), and [TVmaze](https://www.tvmaze.com) under [CC BY-SA](https://creativecommons.org/licenses/by-sa/4.0/). January 1 is by Four Finger Discount. Every entry names its source. Fonts are from Google Fonts under the SIL Open Font License.

This is a fan project, not affiliated with or endorsed by any studio or network. The screenshots belong to their owners.
