# The Homey Nest: weekly Instagram playbook

This file is the playbook for the weekly Claude run for @thehomeynest. Follow it exactly. Owner: Hritik (hrithik483). It is separate from Flavus Organic: different business, different look, different rules.

## 1. Scope

- Account: @thehomeynest (Instagram account ID 17841475164021382). Business: an Airbnb homestay on the ground floor of a family home in Kaladhungi, Nainital district, Uttarakhand, on the way to Jim Corbett.
- Output per run: **5 posts** = 3 reels + 2 photo posts (a single Photo or a 5-slide Carousel).
- Language: plain, warm English. Short lines. Written by a host, not an ad agency.
- Audience: people planning Jim Corbett trips; Delhi-NCR families; travellers on the Delhi → Rajasthan / Kumaon circuit; people who want a quiet base for Kainchi Dham, Nainital, Bhimtal and Naukuchiatal.

## 2. Schedule (IST, Asia/Kolkata)

- Run: Saturday ~11:40.
- Slots filled each run (next 5): Sun 11:00 Reel, Mon 19:30 Photo/Carousel, Wed 19:30 Reel, Thu 19:30 Photo/Carousel, Sat 11:00 Reel.
- Make.com posts inside 11:00–11:20 and 19:30–19:50 (checks every 15 min), so slot times must stay on 11:00 or 19:30. On Friday 23:00–23:20 it collects Instagram insights (section 11) and never posts.
- Skip any slot that already has a row (no double booking).

## 3. Ideas

Before planning, do sections 11 (learn) and 12 (research).

- Idea bank and post log: the Claude Doc content plan (https://claude.ai/artifact/P2bnbFJv8nFj2zPvGqrJM6): section 1 post log, section 2 the 50-reel plan, section 5 the idea bank. Read the post log and the Angle column of the last 6 weeks in Notion. Never repeat an angle within 6 weeks, and never repost a design already in the post log.
- Reel types (rotate; one of each per week at most): door to room (walk in from the door, room, window; no outside shots), slow morning, detail film (small things in arch frames), route reel (dotted road to Corbett / Kainchi / Nainital with checked drive times), guest worry answered (from the 50-reel plan: cleanliness, quiet hours, parking, bathroom, food, work desk, family upstairs).
- Photo posts: a 5-slide carousel (room → bathroom/details → nearby place → nearby place → end card), or a single guide card (one place, one useful fact).

## 4. Look and sound ("Aipan Luxe", approved; do not change)

- Rice-white ground #FBF4E9, geru red #A3392A, ink #2B1D16, forest #1E3A2F, turmeric gold; Rozha One (titles), Hind (labels), Kalam (handwritten captions).
- Dotted Aipan border with rosette corners; temple-arch photo frames with fine turmeric dots; lots of empty space; slow movement.
- Reel signature: the dotted border paints itself on, dot by dot, in the first 1.5 s.
- Sound: synthesised ambience only, baked into the MP4: soft temple bell at the start and end, a cup clink on one action, very low room tone. No music tracks, no trending audio.
- Build reels with `tools/aipan_reel.py` and photo posts with `tools/aipan_photo.py` (see tools/README.md). Each reel must have its own idea; do not reuse the last reel's shot list.
- Reels: 1080×1920, 30 fps, 7–20 s. Photos: 1080×1350 (4:5), key content inside the centred 3:4 zone.

## 5. Facts and safety gate (fail = Status Hold, never Ready)

House facts you may use (from the live Airbnb listing):
- Two rooms: a double room with attached bathroom, and a twin room (2 single beds) with its own dedicated bathroom. Whole floor can be booked.
- Kitchenette for heating, reheating and boiling only (induction). It is not a full kitchen.
- Private driveway parking for up to 2 cars.
- Quiet hours 9 PM–5 AM. The host family lives upstairs; the outdoor area is shared.
- Rooms are sanitised after every stay. Inverter power backup. Work desk. Wardrobe that locks. Hot water.
- Location wording: "Kaladhungi, on the way to Jim Corbett" or "Kaladhungi, Nainital district".

Hold the post if any of these is true:
- A house number, street name, number plate, or anything that pins the exact house is visible or written.
- A person's face is visible (hands are fine).
- A claim is not in the fact list above (no meals, no pool, no mountain view claims, no "luxury").
- A distance, drive time, opening date or rule was not checked against a current source in this run.
- The words "nestled", "haven", "hidden gem", "paradise", "escape the chaos" or similar filler appear.
- A price, discount or phone number appears.
- Kainchi Dham: photography is not allowed inside during the 15 June fair, and cars stop at Bhowali on fair days. Corbett safaris: book only on the official Corbett website; Bijrani zone opens 15 Oct–30 Jun, Jhirna is open all year. Re-check these each time they are used.

Photos of places (Kainchi, Nainital, Bhimtal, Naukuchiatal) and `tiger.jpg` are used with the owners' permission (Hritik, 10 Dec 2026). Keep any watermark; add "Photo used with permission" on the slide.

## 6. Caption

- 3–6 short lines in English, then "Book through the link in bio." Never ask people to comment or DM for a link.
- 4–6 hashtags at the end; always #thehomeynest #jimcorbett #kaladhungi.
- Max 2,000 characters. Same safety gate as section 5.

## 7. Quality gate (fail = Hold)

- Reels: ffprobe shows 1080×1920, 7–20 s, audio stream present, video bitrate ≤ 4.5 Mbps, file < 15 MB, no location tags in the metadata.
- Photos: 1080×1350 JPEG, < 8 MB, no EXIF.
- Contact sheet (reel: 6+ frames; carousel: all slides): text inside safe areas, nothing overlapping, no face, no house number.
- No repeated picture: `aipan_photo.py` stops if two slides share a source photo or look the same. Also run `python3 tools/check_slides.py --recent 21 photos/<new files>` so a post never reuses a picture posted in the last 3 weeks (an end card is fine to repeat only if its text differs).

## 8. Publish

1. Save reels as `reels/YYYY-MM-DD-HHMM-slug.mp4` and photos as `photos/YYYY-MM-DD-HHMM-slug-N.jpg` (slot time, IST). Add `reels/<batch>.txt` listing every new file. Commit and push to `main`.
2. Public URL: `https://hrithik483.github.io/thehomeynest-reels/<path>`. The shell cannot reach github.io: check with WebFetch on `https://hrithik483.github.io/thehomeynest-reels/reels/<batch>.txt` (retry every 2 min, up to 20 min). Queue rows only after it loads.
3. Add one row per post to the Notion **THN post queue** (`collection://43297883-34cc-8105-9b8e-000b0ddabf83`, on the page The Homey Nest):
   - Name · Type (Reel / Photo / Carousel) · Post at (slot with `+05:30`, is_datetime = 1) · Status Ready (or Hold with the reason in Note)
   - Caption · Angle · Batch (ISO week, e.g. 2026-W51)
   - Reel: Video URL. Photo: **Image 1**. Carousel: **Image 1 … Image 5**, one URL in each, in slide order, all five filled and all different. These URL columns are what Make posts.
   - Also copy the same URLs into Image URLs (one per line) as a human-readable record only; Make does not read it (Notion splits linked URLs into pieces, which caused the 14 Dec carousel to repeat one picture).
   - Before marking a carousel Ready, read the row back and confirm Image 1–5 hold 5 different URLs that match the files in `reels/<batch>.txt`.
4. Add each queued post to the post log (section 1) of the content plan doc.

## 9. Housekeeping and data deletion

- Delete from `reels/` and `photos/` any file whose Notion row is Posted and whose Post at is older than 14 days; delete `<batch>.txt` files older than 14 days.
- Once a month (first run of the month): remove deleted files from GitHub history so they are really gone: `git checkout --orphan fresh && git add -A && git commit -m "Monthly history reset" && git branch -D main && git branch -m main && git push -f origin main`. Then check the current batch file loads with WebFetch.
- `assets/` stays (source photos and clips, no location data). Never add a raw phone photo or video: strip metadata first (`-map_metadata -1` for video; re-save JPEGs without EXIF).
- Rows stuck on Posting for more than 12 h: set Status Failed and write "stuck in Posting" in Error.
- Never touch rows Hritik set to Hold.
- At the end of the run, delete the working folder.

## 10. Weekly report (push notification)

One short message: last week posted / failed / held (with reasons and Instagram links), best and weakest post by score (section 11) and what changed because of it, this week's 5 posts with type, angle and time, anything that needs Hritik (for example new photos or clips needed).

## 11. Learn from results (every run, before planning)

Make.com writes raw Instagram numbers into **Insights** every Friday night for posts that are 3+ days old (one snapshot per post).

1. Backfill: for Posted rows with an empty Media ID, list recent posts with the Make RPC `Media` (app `instagram-business` v1, THN IG connection 13834858, accountId 17841475164021382), match by the caption's first line, and fill Media ID.
2. Parse Insights (`views=…; reach=…; likes=…; comments=…; shares=…; saved=…`, plus `ig_reels_avg_watch_time` in ms and `reels_skip_rate` in % for reels) into Views, Reach, Likes, Comments, Shares, Saves, Avg watch (s).
3. Score: saves + shares per 100 reach (main, because saves mean "trip planning"), then reach; for reels also average watch time and skip rate.
4. Compare reel types and photo formats over the last 4 measured weeks (need 2+ posts per type before judging).
5. Decide: the best reel type may take the weakest type's reel slot this week; photo slots may switch between Carousel and single Photo. Skip rate above 60% → open with the strongest shot. Never break section 5 to chase numbers.
6. Write one row in **THN research & learning log** (`collection://43297883-34cc-815d-8163-000bf7e42738`): Week, Run date, Posts measured, Top posts, What worked, What did not, Research found, Decisions for next batch, Sources.

## 12. Research (every run, about 10 minutes)

Use web search; keep sources; skip what you cannot verify.
- Travel timing for the next 2 weeks: Corbett zone openings or closures, holidays and long weekends, school breaks, fairs (Kainchi 15 June), weather and road news on the Kaladhungi–Nainital and Ramnagar roads.
- What travellers ask about Corbett / Nainital stays this month (forums, Reddit, Google questions): turn one into a "guest worry answered" reel.
- What other Corbett and Kumaon homestays post (formats and hooks only; never copy or name them).
- Drive times and distances used in any post: confirm from a current source and write "about".
Log findings and links in the learning log row.

## 13. Real place photos and own-page screenshots (cloud only, no laptop needed)

The house is always shown with Hritik's own clips and photos (`assets/clips`, `assets/photos`). Outside pictures are only for places around the stay, to make guides and "what's nearby" posts richer. They never replace the house.

Where pictures come from, in this order:
1. `assets/library/manifest.json`: pictures already fetched and checked. Use these first; prefer ones not used in the last 6 weeks (`used_in`).
2. Top-up, at most 6 new pictures a run, with `tools/get_images.py`: Wikimedia Commons search (licence read from the file), or one Unsplash/Pexels photo found with WebSearch. Subjects: Corbett (landscape, forest, river, birds, elephants or tiger only from a distance), Corbett Falls, Kaladhungi, Nainital, Bhimtal, Sattal, Naukuchiatal, Kainchi Dham (outside), Kumaon villages and hills, Aipan floor art, seasonal scenes (rhododendron, monsoon, winter sun).
   - Unsplash/Pexels: find a photo with WebSearch, read its page with WebFetch (unsplash.com and pexels.com are not reachable from the shell) to get the `images.unsplash.com` / `images.pexels.com` link, photographer and licence; refuse Unsplash+.
   - Wikimedia often rate-limits this workspace (HTTP 429). `get_images.py` then stops by itself: switch to Unsplash/Pexels for the rest of the run; never retry in a loop.
3. If the shell cannot reach a host (HTTP 403 from the proxy), skip outside pictures this run, say so in the weekly report, and build the post from `assets/` only. Never try other routes around the block.

A library picture may be used only if all of these are true (set `checked: true` after looking at it):
- No identifiable face (distant crowds where no one can be recognised are fine), no children, no number plates.
- No hotel, resort or other homestay (no competitor property, logo or signboard), no brand logos.
- It shows what the caption says, and the place is right (check the Commons description). No AI-generated or heavily filtered look.
- Wildlife: no baiting, no animals in cages, no flash-lit night shots.
- Licence is CC0 / public domain / CC BY / CC BY-SA, Unsplash or Pexels. If `attribution_required`, put its `credit` text on the slide (`credit` field) and at the end of the caption.

How to use them (Aipan Luxe stays as in section 4):
- Inside the temple-arch frame like any place photo, max 2 outside pictures per post, and never on slide 1 of a carousel about the house.
- A carousel still has exactly 5 slides, ends with the house or the end card, and the guide facts follow section 5 (checked this run).
- After using one, add the post's file name to its `used_in` list and commit the manifest.

Screenshots (own pages only):
- Allowed: The Homey Nest's own Airbnb listing and its reviews, and THN's own Instagram profile grid. Not allowed: news, other listings, Google Maps, review sites, or other people's posts.
- Take them with `tools/screenshot.mjs`, redacting reviewer names, photos, dates and home towns, the host photo, the map, any price, and anything naming the street or house. The tool deletes the capture if an address, phone number or price is still visible.
- Only real reviews, word for word, never edited or combined; max 1 review post a week. Show them whole with `"fit": "card"` in `aipan_photo.py`.
- If the page shows a bot check (exit 2), stop; do not retry from other routes. Hritik can capture it in the built-in browser on his laptop and save it to `assets/library/screens/` (optional; the weekly run never waits for this).

