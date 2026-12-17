# Split evidence register · December 14, 2026

Names here are leads identified in the returned evidence, not proof of address or price. C refers to control, V to the variant. Exact restaurant-only prompts, output schemas, text and nominations are in the private JSON captures. Numbering restarts per arm. The duplicated URL in search 3 was skipped.

## Search 1 · 1.55 s · 1 credit

~~~
Split, Croatia cheap eats affordable casual  local restaurants lunch set menus opening hours bistros names addresses
~~~
**C1** [Where to Eat in Split: A Local Food Guide (2026) | Retro Tuk Split](https://retrotuksplit.com/travel-guide/where-to-eat-in-split) · 1258 characters
No establishment. Marenda is a meal service

**C2** [Cheap Eats in Split Croatia: 12 Spots Under €10 (2026)](https://chasingwhereabouts.com/blog/cheap-eats-in-split-croatia) · 1176 characters

Pizzeria Galija, Konoba Matejuška, Figa Food Bar

**C3** [Cheap Eats in Split: Neighborhood Guide for Budget Meals](https://split.ue.is/en/eat-cheap-in-split-neighborhoods-where-everything-costs-less) · 1419 characters

Pizzeria To Je To, Konoba Kod Joze, Ćevabdžinica Toni

**C4** [Best Restaurants in Split 2026: A Food Lover's Guide | BookiScout](https://bookiscout.com/en/guides/split-restaurants) · 594 characters

Villa Spiza, Kantun Paulina

**C5** [Split Local Food Guide: Where to Eat Like a Local in 2026 | Yondli](https://yondli.com/croatia/split/split-local-food-guide) · 920 characters

Kantun Paulina, Villa Spiza, Pizzeria Kaleta, Apetit (contrast), Pizzeria Skipper

## Search 2 · 2.29 s · 1 credit

~~~
Split, Croatia budget-conscious dining cost guide typical lunch and dinner price ranges per person inexpensive restaurants local currency
~~~
**C6** [Restaurant prices in Croatia 2026 | Jelo.hr](https://jelo.hr/en/guides/restaurant-prices-in-croatia) · 1431 characters
City-level prices only

**C7** [Restaurant Prices in Croatia – How much will you | Winiety24](https://winiety24.eu/en/artykul/restaurant-prices-croatia-2025) · 1376 characters

No specific Split venue found

**C8** [Restaurant Prices in Croatia – How much will you spend on meals? [2026] | Winiety24.eu | Winiety24](https://winiety24.eu/en/artykul/ceny-w-restauracjach-w-chorwacji-2025) · 1376 characters

Duplicate text of prior result

**C9** [Split travel budget — realistic costs for 2026](https://www.split-escape.com/guides/split-travel-budget) · 1366 characters

Konoba Hvaranin, Bokeria

**C10** [Is Split, Croatia Expensive? Your Complete 2026 Budget Guide - Radical Storage Travel Guide - Luggage Storage Network Blog](https://radicalstorage.com/travel/is-split-croatia-expensive) · 980 characters

No specific venue found

## Search 3 · 2.35 s · 1 credit

~~~
"The Cheap Local Lunch Nobody Tells You About" Split, Croatia official restaurant menu set lunch dinner price per person address
~~~
**C1 repeat** [Where to Eat in Split: A Local Food Guide (2026) | Retro Tuk Split](https://retrotuksplit.com/travel-guide/where-to-eat-in-split) · 1258 characters
Same URL as first result

**C11** [Split on a Budget: What a Day Really Costs (2026 Prices) — NextTripRadar](https://nexttripradar.com/blog/split-budget-guide) · 996 characters

Fish market, no individual restaurant in snippet

**C12** [Where to Eat in Split Croatia - the best restaurants — ROAM WHERE](https://www.roamwhere.com/blog/where-to-eat-in-split-croatia-the-best-restaurants) · 1389 characters

Pizzeria Kaleta, Bokun Bar and Kitchen

**C13** [Local Guide to the Best Restaurants in Split, Croatia — Go Ask A Local](https://goaskalocal.com/blog/local-guide-to-the-best-restaurants-in-split) · 1292 characters

Meal customs, no specific establishment found

**C14** [Save this so you know some of the best spots to eat in Split Croatia ...](https://www.instagram.com/reel/DZpN85sh7u5) · 132 characters

Bigoli

## Search 4 · 1.55 s · 1 credit

~~~
Split Croatia affordable traditional konobas student cheap eats restaurants menu prices old town
~~~
**V1** [Cheap Eats in Split: Neighborhood Guide for Budget Meals](https://split.ue.is/en/eat-cheap-in-split-neighborhoods-where-everything-costs-less) · 1270 characters · 13543 Markdown characters
Konoba Kod Joze, Konoba Hvaranin. Longer text adds Peka Burek, Caffe bar Luxor, Pizzeria To Je To, Café Uska, Ćevabdžinica Toni, Pekara Stari Grad, Kantina FESB, Pizzeria Mamma Mia and generic stalls

**V2** [Cheap Eats in Split Croatia: 12 Spots Under €10 (2026)](https://chasingwhereabouts.com/blog/cheap-eats-in-split-croatia) · 1167 characters · 9795 Markdown characters

Pizzeria Galija, Konoba Matejuška, Figa Food Bar

## Search 5 · 0.67 s · 1 credit

~~~
Jeftini restorani Split Hrvatska marenda jelovnik cijene konoba
~~~
**V3** [Jeftina hrana Split: obroci za pola cijene | Crumbs](https://crumbs.hr/split) · 1344 characters · 9077 Markdown characters
Restoran Laf, SALT Gluten-Free House, Koteks Restoran, Restoran Robot. Longer text includes Didovo Zlato, Fast Food Champ, Mlinar, Pekara Babić, Tortica, Missy B and Tvornica Zdrave Hrane. Surplus listing, not standard menu prices

**V4** [Jelovnik - Konoba More Split](https://konobamore.com/jelovnik) · 1547 characters · 6566 Markdown characters

Konoba More (name in title, priced pasta in body)

## Control decisions

| Method | Source | Candidate | Outcome and line in day_plan.py |
|---|---|---|---|
| Python | meal-1 | The Cheap Local Lunch Nobody Tells You About | Pass |
| Python | meal-1 | The Cheap Local Lunch Nobody Tells You About | Pass, duplicate merged |
| Python | meal-3 | Pizzeria To Je To | Pass |
| Python | meal-3 | Konoba Kod Joze | Pass |
| Python | meal-3 | Ćevabdžinica Toni | 224 · Admissibility failed · scoped text lacked recognized food vocabulary |
| Python | meal-4 | Opening Hours: ~12:30 | 185 · Unavailable or formatting / opening-hours guard |
| Python | meal-4 | Opening Hours: 10:00 | 185 · Unavailable or formatting / opening-hours guard |
| Python | meal-4 | Best Restaurants in Split 2026: A Food Lover's Guide | 183 · Editorial / pricing or navigation language |
| Python | meal-5 | Eating in Split on a Budget | 224 · Admissibility failed · empty section or editorial/address pattern |
| Python | meal-6 | Restaurant prices in Croatia 2026: how much lunch and dinner cost | 183 · Editorial / pricing or navigation language |
| Python | meal-6 | How much does dinner for two cost in Croatia in 2026? | 183 · Editorial / pricing or navigation language |
| Python | meal-7 | 🍽️ Restaurant Prices in Croatia 2026: The Complete Dining Budget Guide | 183 · Editorial / pricing or navigation language |
| Python | meal-7 | 💶 Average Dining Costs in 2026 | 183 · Editorial / pricing or navigation language |
| Python | meal-7 | 🥐 Breakfast, Lunch and Dinner Prices in Croatia 2026 | 183 · Editorial / pricing or navigation language |
| Python | meal-7 | Is tap water safe to drink in restaurants? | 201 · Generic dining / guide pattern |
| Python | meal-7 | How much does dinner for two cost in Croatia in 2026? | 183 · Editorial / pricing or navigation language |
| Python | meal-8 | 🍽️ Restaurant Prices in Croatia 2026: The Complete Dining Budget Guide | 183 · Editorial / pricing or navigation language |
| Python | meal-8 | 💶 Average Dining Costs in 2026 | 183 · Editorial / pricing or navigation language |
| Python | meal-8 | 🥐 Breakfast, Lunch and Dinner Prices in Croatia 2026 | 183 · Editorial / pricing or navigation language |
| Python | meal-8 | Is tap water safe to drink in restaurants? | 201 · Generic dining / guide pattern |
| Python | meal-8 | How much does dinner for two cost in Croatia in 2026? | 183 · Editorial / pricing or navigation language |
| Python | meal-9 | Eating well on a budget | Pass |
| Python | meal-9 | Typical per-meal costs | 183 · Editorial / pricing or navigation language |
| Python | meal-9 | Frequently asked questions about Split travel budget — realistic costs for 2026 | 183 · Editorial / pricing or navigation language |
| Python | meal-10 | Food and Dining: Is Split Expensive for Food and Drink? | 224 · Admissibility failed · punctuation / editorial pattern |
| Python | meal-10 | Restaurant Pricing Breakdown | 183 · Editorial / pricing or navigation language |
| Python | meal-10 | Restaurant Pricing Breakdown | 183 · Editorial / pricing or navigation language |
| Python | meal-10 | Food Cost Comparison Table | 183 · Editorial / pricing or navigation language |
| Python | meal-12 | Where to Eat in Split Croatia - the best restaurants | 183 · Editorial / pricing or navigation language |
| Python | meal-12 | Top restaurants in Split Croatia | 187 · Numeric, street or generic prefix |
| Python | meal-12 | Pizzeria Kaleta - Best Affordable Meal in Split | 183 · Editorial / pricing or navigation language |
| Python | meal-13 | A Local’s Guide to the Best Restaurants in Split | 183 · Editorial / pricing or navigation language |
| Python | meal-13 | Meals and mealtimes in Split | Pass |
| Qwen | meal-1 | Marenda | Pass |
| Qwen | meal-2 | pekara near the Green Market | 224 · Admissibility failed · prose mention lacked listing syntax |
| Qwen | meal-3 | Pizzeria To Je To | Pass, duplicate merged |
| Qwen | meal-4 | Villa Spiza | Pass |
| Qwen | meal-5 | Kantun Paulina | 224 · Admissibility failed · prose mention lacked listing syntax |
| Qwen | meal-6 | Konoba Hvaranin | 195 · Name absent from cited title and snippet |
| Qwen | meal-9 | Bokeria wine bar and bistro | 224 · Admissibility failed · prose mention lacked listing syntax |
| Qwen | meal-9 | Small pizzerias | 224 · Admissibility failed · prose mention lacked listing syntax |
| Qwen | meal-10 | Casual Local Restaurants (Konovas) | 201 · Generic dining / guide pattern |
| Qwen | meal-11 | Pizzeria Kaleta | 195 · Name absent from cited title and snippet |
| Qwen | meal-11 | Local konoba | 224 · Admissibility failed · prose mention lacked listing syntax |
| Qwen | meal-13 | Traditional taverns (konoba) | 224 · Admissibility failed · prose mention lacked listing syntax |
| Qwen | meal-14 | Bigoli | 208 · No recognized dining vocabulary on page |


Distinct surviving candidates: Villa Spiza, The Cheap Local Lunch Nobody Tells You About, Pizzeria To Je To, Konoba Kod Joze, Eating well on a budget, Meals and mealtimes in Split, Marenda.



## Variant decisions

| Method | Source | Candidate | Outcome and line in day_plan.py |
|---|---|---|---|
| Python | meal-1 | Konoba Kod Joze | Pass |
| Python | meal-1 | Konoba Hvaranin | 224 · Admissibility failed · scoped text lacked recognized food vocabulary |
| Python | meal-1 | Spinut, Poljud and Miletićev Trg — student options and budget dinners | 183 · Editorial / pricing or navigation language |
| Python | meal-4 | Menu | 222 · Specific identity failed |
| Qwen | meal-1 | Konoba Kod Joze | Pass, duplicate merged |
| Qwen | meal-2 | Pizzeria Galija | 224 · Admissibility failed · prose mention lacked listing syntax |
| Qwen | meal-2 | Burek (pekara) | 220 · Table evidence mismatch |
| Qwen | meal-2 | Ćevapi with flatbread | 220 · Table evidence mismatch |
| Qwen | meal-3 | Konoba More Split | 195 · Name absent from cited title and snippet |
| Qwen | meal-4 | Konoba More Split | 224 · Admissibility failed · empty section or editorial/address pattern |


Distinct surviving candidates: Konoba Kod Joze.



## Sections decisions

| Method | Source | Candidate | Outcome and line in day_plan.py |
|---|---|---|---|
| Python | meal-1 | Pizzeria To Je To | Pass |
| Python | meal-1 | Konoba Kod Joze | 224 · Admissibility failed · scoped text lacked recognized food vocabulary |
| Python | meal-1 | Ćevabdžinica Toni | 224 · Admissibility failed · scoped text lacked recognized food vocabulary |
| Python | meal-1 | Konoba Hvaranin | 224 · Admissibility failed · scoped text lacked recognized food vocabulary |
| Qwen | meal-1 | Pizzeria To Je To | Pass, duplicate merged |
| Qwen | meal-1 | Konoba Kod Joze | 224 · Admissibility failed · scoped text lacked recognized food vocabulary |
| Qwen | meal-1 | Ćevabdžinica Toni | 224 · Admissibility failed · scoped text lacked recognized food vocabulary |
| Qwen | meal-1 | Konoba Hvaranin | 224 · Admissibility failed · scoped text lacked recognized food vocabulary |
| Qwen | meal-2 | Pizzeria Galija | 224 · Admissibility failed · prose mention lacked listing syntax |
| Qwen | meal-2 | Picnic from Green Market | 220 · Table evidence mismatch |
| Qwen | meal-2 | Konoba Matejuška | 220 · Table evidence mismatch |
| Qwen | meal-2 | Figa Food Bar | 220 · Table evidence mismatch |


Distinct surviving candidates: Pizzeria To Je To.
