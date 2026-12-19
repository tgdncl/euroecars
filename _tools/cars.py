# The car data for euroecars.com: the world's most exotic and expensive electric cars.
# To add or change a car, edit this list, then run:  python3 _tools/build.py
#
# Notes on the numbers:
# - Specs are the maker's published or claimed figures for the version named in "version".
# - "range_note" says which test the range comes from (WLTP = Europe, EPA = USA, CLTC = China).
# - Prices are rough prices when new, converted to euros where the car was sold in another currency.
# - Use None where a figure was never published.

# "car_box" = where the car sits in the photo (left, top, right, bottom as fractions);
# the site zooms each photo so the whole car fills the frame. "img_ratio" = photo width / height.
# "img" is the 1920px Wikimedia thumbnail; the home page uses the 960px size of the same photo.

CARS = [
    {
        "slug": "aspark-owl", "car_box": [0.09, 0.13, 0.97, 0.81], "img_ratio": 1.5, "make": "Aspark", "model": "Owl", "country": "Japan",
        "type": "Hypercar", "years": "2020 – 2024", "built": "Turin, Italy (by Manifattura Automobili Torino)",
        "version": "Owl", "units": "50 planned",
        "range_km": 451, "range_note": "claimed", "battery_kwh": 69, "power_kw": 1456,
        "accel": 1.72, "top_kmh": 413, "dc_kw": None, "charge_time": None,
        "price_eur": 2500000, "price_note": "list price",
        "tagline": "A Japanese hypercar that stands less than one metre tall.",
        "about": [
            "The Owl comes from Aspark, an engineering company from Osaka that had never built a car before. It stands only 99 cm tall, so low that you could rest your elbow on the roof.",
            "Four electric motors deliver almost 2,000 horsepower. Aspark claims 0 to 100 km/h in 1.72 seconds, which would put it among the fastest-accelerating cars ever made.",
            "Only 50 were planned, each hand-built in Italy, which makes the Owl one of the rarest and most expensive electric cars in the world.",
        ],
        "img": "https://thumb.wikimedia.org/wikipedia/commons/thumb/3/38/Aspark_Owl%2C_IAA_2017%2C_Frankfurt_%281Y7A3342%29.jpg/1920px-Aspark_Owl%2C_IAA_2017%2C_Frankfurt_%281Y7A3342%29.jpg",
        "img_page": "https://commons.wikimedia.org/wiki/File:Aspark_Owl,_IAA_2017,_Frankfurt_(1Y7A3342).jpg",
        "img_author": "Matti Blume", "img_license": "CC BY-SA 4.0",
    },
    {
        "slug": "pininfarina-battista", "car_box": [0.02, 0.07, 0.99, 0.9], "img_ratio": 2.062, "make": "Automobili Pininfarina", "model": "Battista", "country": "Italy",
        "type": "Hypercar", "years": "2022 – 2025", "built": "Cambiano, Italy",
        "version": "Battista", "units": "150",
        "range_km": 500, "range_note": "WLTP", "battery_kwh": 120, "power_kw": 1417,
        "accel": 1.89, "top_kmh": 358, "dc_kw": 180, "charge_time": "about 25 min (20–80%)",
        "price_eur": 2200000, "price_note": "approx. ($2 million)",
        "tagline": "The most powerful road car ever built in Italy.",
        "about": [
            "The Battista is named after Battista \"Pinin\" Farina, who founded the legendary Pininfarina design house that shaped many of the world's most beautiful Ferraris.",
            "Under the hand-finished body sits the same kind of electric drivetrain as the Rimac Nevera, with a motor at each wheel and about 1,900 horsepower in total.",
            "Only 150 are being made, each finished by hand in Cambiano near Turin, and buyers can personalise almost every colour and material.",
        ],
        "img": "https://thumb.wikimedia.org/wikipedia/commons/thumb/2/2f/Pininfarina_Battista_Anniversario.jpg/1920px-Pininfarina_Battista_Anniversario.jpg",
        "img_page": "https://commons.wikimedia.org/wiki/File:Pininfarina_Battista_Anniversario.jpg",
        "img_author": "MrWalkr", "img_license": "CC BY-SA 4.0",
    },
    {
        "slug": "lotus-evija", "car_box": [0.05, 0.12, 1.0, 0.88], "img_ratio": 1.996, "make": "Lotus", "model": "Evija", "country": "United Kingdom",
        "type": "Hypercar", "years": "2023 – today", "built": "Hethel, Norfolk, England",
        "version": "Evija", "units": "up to 130",
        "range_km": 346, "range_note": "WLTP", "battery_kwh": 93, "power_kw": 1500,
        "accel": 2.9, "accel_text": "<3", "top_kmh": 349, "dc_kw": 800, "charge_time": None,
        "price_eur": 2100000, "price_note": "approx. ($2.3 million)",
        "tagline": "Lotus's first electric car has more than 2,000 horsepower.",
        "about": [
            "Lotus is famous for small, light sports cars. The Evija is the opposite: a 2,000-horsepower electric hypercar, the most powerful car the brand has ever made.",
            "Air flows straight through the body via two big tunnels behind the doors, which helps push the car onto the road at high speed. The tunnels are framed by thin red rear lights.",
            "Lotus designed it to charge at up to 800 kW, far faster than any public charger that existed when it was revealed.",
        ],
        "img": "https://thumb.wikimedia.org/wikipedia/commons/thumb/0/05/2023_Lotus_Evija_2.jpg/1920px-2023_Lotus_Evija_2.jpg",
        "img_page": "https://commons.wikimedia.org/wiki/File:2023_Lotus_Evija_2.jpg",
        "img_author": "Calreyn88", "img_license": "CC BY-SA 4.0",
    },
    {
        "slug": "rimac-nevera", "car_box": [0.01, 0.18, 0.97, 0.92], "img_ratio": 1.778, "make": "Rimac", "model": "Nevera", "country": "Croatia",
        "type": "Hypercar", "years": "2022 – 2026", "built": "Sveta Nedelja, Croatia",
        "version": "Nevera", "units": "150",
        "range_km": 490, "range_note": "WLTP", "battery_kwh": 120, "power_kw": 1408,
        "accel": 1.82, "top_kmh": 412, "dc_kw": 500, "charge_time": "about 19 min (10–80%)",
        "price_eur": 2000000, "price_note": "approx.",
        "tagline": "The record-breaking hypercar from Croatia.",
        "about": [
            "Mate Rimac started by converting an old BMW to electric power in his garage. His company grew into Rimac Automobili, and today he also runs Bugatti.",
            "The Nevera has four motors, one at each wheel, and a computer that adjusts each wheel's power many times per second. In 2023 it set 23 speed records in a single day.",
            "It reached 412 km/h, making it one of the fastest production cars of any kind. The name comes from a sudden, powerful storm on the Croatian coast.",
        ],
        "img": "https://thumb.wikimedia.org/wikipedia/commons/thumb/0/0b/Rimac_-_Nevera_01.jpg/1920px-Rimac_-_Nevera_01.jpg",
        "img_page": "https://commons.wikimedia.org/wiki/File:Rimac_-_Nevera_01.jpg",
        "img_author": "Miroslav.vajdic", "img_license": "CC BY-SA 4.0",
    },
    {
        "slug": "hispano-suiza-carmen", "car_box": [0.07, 0.11, 0.97, 0.97], "img_ratio": 1.412, "make": "Hispano Suiza", "model": "Carmen", "country": "Spain",
        "type": "Grand tourer", "years": "2019 – today", "built": "Barcelona, Spain",
        "version": "Carmen", "units": "19 (+ 5 Carmen Boulogne)",
        "range_km": 400, "range_note": "claimed", "battery_kwh": 80, "power_kw": 750,
        "accel": 2.7, "top_kmh": 290, "dc_kw": None, "charge_time": None,
        "price_eur": 1500000, "price_note": "approx.",
        "tagline": "A legendary 1930s luxury brand, reborn as an electric coupé.",
        "about": [
            "Hispano Suiza was one of the grandest car makers of the 1920s and 30s, building luxury cars for kings and film stars. The founding family brought the name back in 2019.",
            "The Carmen is named after a granddaughter of the company's founder. Its shape is inspired by the 1938 Hispano-Suiza Dubonnet Xenia, with covered rear wheels and a long, flowing tail.",
            "Only 19 are being made, each built to order in Barcelona with a carbon fibre body and more than 1,000 horsepower.",
        ],
        "img": "https://thumb.wikimedia.org/wikipedia/commons/thumb/7/7d/2024_Hispano-Suiza_Carmen_Sagrera.jpg/1920px-2024_Hispano-Suiza_Carmen_Sagrera.jpg",
        "img_page": "https://commons.wikimedia.org/wiki/File:2024_Hispano-Suiza_Carmen_Sagrera.jpg",
        "img_author": "Calreyn88", "img_license": "CC BY-SA 4.0",
    },
    {
        "slug": "nio-ep9", "car_box": [0.05, 0.19, 0.99, 0.93], "img_ratio": 1.993, "make": "NIO", "model": "EP9", "country": "China",
        "type": "Track hypercar", "years": "2016 – 2019", "built": "Hand-built in very small numbers",
        "version": "EP9", "units": "16",
        "range_km": 427, "range_note": "claimed", "battery_kwh": None, "power_kw": 1000,
        "accel": 2.7, "top_kmh": 313, "dc_kw": None, "charge_time": "about 45 min (full)",
        "price_eur": 1400000, "price_note": "approx. ($1.48 million)",
        "tagline": "The Chinese electric car that set Nürburgring records.",
        "about": [
            "Before NIO sold family cars, it built the EP9 to prove what electric cars could do on a race track. It has 1 megawatt of power, about 1,360 horsepower.",
            "In 2017 it set a lap record for electric cars at Germany's famous Nürburgring Nordschleife, and it also completed a fast lap in Texas with nobody behind the wheel.",
            "Its batteries can be swapped out in about eight minutes, an idea NIO later used in its battery-swap stations for everyday cars.",
        ],
        "img": "https://thumb.wikimedia.org/wikipedia/commons/thumb/5/52/Nio_EP9.jpg/1920px-Nio_EP9.jpg",
        "img_page": "https://commons.wikimedia.org/wiki/File:Nio_EP9.jpg",
        "img_author": "Jengtingchen", "img_license": "CC BY-SA 4.0",
    },
    {
        "slug": "rolls-royce-spectre", "car_box": [0.02, 0.05, 0.98, 0.96], "img_ratio": 1.83, "make": "Rolls-Royce", "model": "Spectre", "country": "United Kingdom",
        "type": "Luxury coupé", "years": "2023 – today", "built": "Goodwood, West Sussex, England",
        "version": "Spectre", "units": "built to order",
        "range_km": 517, "range_note": "WLTP", "battery_kwh": 102, "power_kw": 430,
        "accel": 4.5, "top_kmh": 250, "dc_kw": 195, "charge_time": "about 34 min (10–80%)",
        "price_eur": 420000, "price_note": "approx.",
        "tagline": "The first electric Rolls-Royce, as silent as you'd expect.",
        "about": [
            "Charles Rolls predicted back in 1900 that electric cars would be perfectly noiseless and clean. More than a hundred years later, the Spectre is the brand's first fully electric car.",
            "It is a large two-door coupé with doors hinged at the back, tiny lights like stars in the door panels, and the famous Spirit of Ecstasy mascot, reshaped to slip through the air.",
            "Like every Rolls-Royce, almost every detail can be chosen by the owner, so no two cars are exactly the same.",
        ],
        "img": "https://thumb.wikimedia.org/wikipedia/commons/thumb/8/87/2023_Rolls-Royce_Spectre.jpg/1920px-2023_Rolls-Royce_Spectre.jpg",
        "img_page": "https://commons.wikimedia.org/wiki/File:2023_Rolls-Royce_Spectre.jpg",
        "img_author": "User3204", "img_license": "CC BY-SA 4.0",
    },
    {
        "slug": "cadillac-celestiq", "car_box": [0.19, 0.35, 0.89, 0.99], "img_ratio": 1.5, "make": "Cadillac", "model": "Celestiq", "country": "United States",
        "type": "Luxury saloon", "years": "2024 – today", "built": "Warren, Michigan, USA (by hand)",
        "version": "Celestiq", "units": "a few each week",
        "range_km": 488, "range_note": "EPA", "battery_kwh": 111, "power_kw": 488,
        "accel": 3.8, "top_kmh": None, "dc_kw": 200, "charge_time": None,
        "price_eur": 320000, "price_note": "approx. ($340,000)",
        "tagline": "Cadillac's hand-built flagship, made to order.",
        "about": [
            "The Celestiq is the most expensive Cadillac ever. Every car is built by hand at General Motors' technical centre in Michigan, only a couple per day.",
            "Buyers work with Cadillac's designers to choose colours, materials and details, and many parts are 3D-printed so they can be made specially for each car.",
            "Inside, a screen stretches across the whole dashboard, and the glass roof can switch between clear and dark in separate zones for each passenger.",
        ],
        "img": "https://thumb.wikimedia.org/wikipedia/commons/thumb/7/71/Cadilac_Celestiq_%2854324895617%29.jpg/1920px-Cadilac_Celestiq_%2854324895617%29.jpg",
        "img_page": "https://commons.wikimedia.org/wiki/File:Cadilac_Celestiq_(54324895617).jpg",
        "img_author": "John Bauld from Toronto, Canada", "img_license": "CC BY 2.0",
    },
    {
        "slug": "porsche-taycan-turbo-gt", "car_box": [0.02, 0.07, 0.99, 0.91], "img_ratio": 1.705, "make": "Porsche", "model": "Taycan Turbo GT", "country": "Germany",
        "type": "Sports saloon", "years": "2024 – today", "built": "Stuttgart-Zuffenhausen, Germany",
        "version": "Taycan Turbo GT", "units": "regular production",
        "range_km": 555, "range_note": "WLTP", "battery_kwh": 97, "power_kw": 760,
        "accel": 2.3, "top_kmh": 290, "dc_kw": 320, "charge_time": "about 18 min (10–80%)",
        "price_eur": 240000, "price_note": "approx.",
        "tagline": "The fastest Porsche saloon ever made.",
        "about": [
            "The Turbo GT is the most extreme version of the Taycan. With launch control it delivers more than 1,000 horsepower for a few seconds.",
            "In 2024 it lapped the Nürburgring Nordschleife faster than any other electric production car at the time. An optional \"Weissach\" pack removes the rear seats to save weight.",
            "Despite all that speed, it is still a four-door car you can drive every day, with fast charging that adds hundreds of kilometres in a coffee break.",
        ],
        "img": "https://thumb.wikimedia.org/wikipedia/commons/thumb/b/bc/Porsche_Taycan_Turbo_GT_MYLE_Festival_2025_DSC_9442.jpg/1920px-Porsche_Taycan_Turbo_GT_MYLE_Festival_2025_DSC_9442.jpg",
        "img_page": "https://commons.wikimedia.org/wiki/File:Porsche_Taycan_Turbo_GT_MYLE_Festival_2025_DSC_9442.jpg",
        "img_author": "Alexander Migl", "img_license": "CC BY-SA 4.0",
    },
    {
        "slug": "lucid-air-sapphire", "car_box": [0.07, 0.11, 0.91, 0.81], "img_ratio": 1.5, "make": "Lucid", "model": "Air Sapphire", "country": "United States",
        "type": "Luxury super-saloon", "years": "2023 – today", "built": "Casa Grande, Arizona, USA",
        "version": "Air Sapphire", "units": "regular production",
        "range_km": 687, "range_note": "EPA", "battery_kwh": 118, "power_kw": 920,
        "accel": 2.0, "top_kmh": 330, "dc_kw": 300, "charge_time": None,
        "price_eur": 230000, "price_note": "approx. ($249,000)",
        "tagline": "A comfy luxury saloon that sprints like a hypercar.",
        "about": [
            "Lucid is led by the engineer who developed the Tesla Model S, and the Air is known for going further on a charge than almost any other electric car.",
            "The Sapphire version adds a third motor and more than 1,200 horsepower. It reaches 60 mph (97 km/h) in under two seconds while still seating five people in comfort.",
            "It has special brakes and suspension so that it can handle that power on a race track, not just in a straight line.",
        ],
        "img": "https://thumb.wikimedia.org/wikipedia/commons/thumb/5/50/Lucid_Air_Sapphire%2C_GIMS_2024%2C_Le_Grand-Saconnex_%28GIMS0024-4%29.jpg/1920px-Lucid_Air_Sapphire%2C_GIMS_2024%2C_Le_Grand-Saconnex_%28GIMS0024-4%29.jpg",
        "img_page": "https://commons.wikimedia.org/wiki/File:Lucid_Air_Sapphire,_GIMS_2024,_Le_Grand-Saconnex_(GIMS0024-4).jpg",
        "img_author": "Matti Blume", "img_license": "CC BY-SA 4.0",
    },
    {
        "slug": "yangwang-u9", "car_box": [0.12, 0.36, 0.89, 0.84], "img_ratio": 1.333, "make": "Yangwang", "model": "U9", "country": "China",
        "type": "Supercar", "years": "2024 – today", "built": "Shenzhen, China",
        "version": "U9", "units": "limited",
        "range_km": 450, "range_note": "CLTC", "battery_kwh": 80, "power_kw": 960,
        "accel": 2.36, "top_kmh": 391, "dc_kw": 500, "charge_time": None,
        "price_eur": 220000, "price_note": "approx. (1.68 million yuan)",
        "tagline": "BYD's luxury supercar can jump and dance on its suspension.",
        "about": [
            "Yangwang is the luxury brand of BYD, one of the world's biggest electric car makers. The U9 is its supercar, with four motors and almost 1,300 horsepower.",
            "Its clever active suspension can make the car bounce, hop over potholes and keep driving safely after a tyre blowout. Videos of it \"dancing\" went viral around the world.",
            "A special U9 test car later set a world speed record for electric cars of more than 470 km/h.",
        ],
        "img": "https://thumb.wikimedia.org/wikipedia/commons/thumb/2/2a/Yangwang_U9_003.jpg/1920px-Yangwang_U9_003.jpg",
        "img_page": "https://commons.wikimedia.org/wiki/File:Yangwang_U9_003.jpg",
        "img_author": "JustAnotherCarDesigner", "img_license": "CC0",
    },
    {
        "slug": "maserati-granturismo-folgore", "car_box": [0.03, 0.11, 0.97, 0.86], "img_ratio": 1.497, "make": "Maserati", "model": "GranTurismo Folgore", "country": "Italy",
        "type": "Grand tourer", "years": "2023 – today", "built": "Turin (Mirafiori), Italy",
        "version": "GranTurismo Folgore", "units": "regular production",
        "range_km": 450, "range_note": "WLTP", "battery_kwh": 92.5, "power_kw": 560,
        "accel": 2.7, "top_kmh": 325, "dc_kw": 270, "charge_time": None,
        "price_eur": 205000, "price_note": "approx.",
        "tagline": "Maserati's first electric car, an Italian grand tourer.",
        "about": [
            "Folgore means \"lightning\" in Italian. It is the name Maserati uses for its electric cars, and the GranTurismo Folgore was the first.",
            "It is an elegant four-seat coupé with three motors and 761 horsepower, made to cross a continent quickly and in comfort.",
            "It uses an 800-volt system, the same fast-charging technology found in the Porsche Taycan, so it can add a lot of range in a short stop.",
        ],
        "img": "https://thumb.wikimedia.org/wikipedia/commons/thumb/2/20/2023_Maserati_GranTurismo_Folgore_1.jpg/1920px-2023_Maserati_GranTurismo_Folgore_1.jpg",
        "img_page": "https://commons.wikimedia.org/wiki/File:2023_Maserati_GranTurismo_Folgore_1.jpg",
        "img_author": "Calreyn88", "img_license": "CC0",
    },
    {
        "slug": "tesla-roadster", "car_box": [0.05, 0.1, 0.97, 0.9], "img_ratio": 1.47, "make": "Tesla", "model": "Roadster", "country": "United States",
        "type": "Hypercar", "years": "2028 (planned)", "built": "Texas, USA (planned)",
        "version": "Roadster (Performance)", "units": "not published",
        "range_km": 480, "range_note": "claimed", "battery_kwh": None, "power_kw": None,
        "accel": 1.6, "accel_text": "<1.6", "top_kmh": 370, "dc_kw": None, "charge_time": None,
        "price_eur": 190000, "price_note": "first announced in 2017, final price not yet set",
        "tagline": "Tesla's long-awaited electric supercar, still to be built.",
        "about": [
            "Tesla first showed the new Roadster in 2017 and finally revealed the production car in October 2026. Customers can reserve one now, but deliveries are not planned until 2028.",
            "Tesla claims 0 to 60 mph in under 1.6 seconds for the Performance version, a top speed above 230 mph (370 km/h) and more than 300 miles (480 km) of range. These are claims, not tested figures.",
            "An optional Thrust version adds rocket-style cold-gas thrusters from SpaceX to launch the car even faster, and an invitation-only Rocket version goes further still.",
        ],
        "img": "", "img_page": "", "img_author": "", "img_license": "CC BY 2.0",
    },
    {
        "slug": "mcmurtry-speirling", "car_box": [0, 0, 1, 1], "img_ratio": 1.5, "make": "McMurtry", "model": "Spéirling Pure", "country": "United Kingdom",
        "type": "Fan-car hypercar", "years": "2026 – today", "built": "Gloucestershire, England",
        "version": "Spéirling Pure", "units": "limited series",
        "range_km": None, "range_note": "claimed", "battery_kwh": 60, "power_kw": 746,
        "accel": 1.55, "accel_text": "1.55", "top_kmh": None, "dc_kw": None, "charge_time": None,
        "price_eur": 1150000, "price_note": "approx. (£995,000)",
        "tagline": "A tiny British fan car that is quicker up a hill than Formula 1 cars.",
        "about": [
            "The Spéirling is a single-seater, so small it fits in a parking space with room to spare. Two fans under the car suck it onto the road, so it grips even when standing still, and could in theory drive upside down.",
            "In 2022 it set the all-time record at the Goodwood Festival of Speed hill climb, beating every car that had tried before, including Formula 1 cars.",
            "The road-going Pure version has about 1,000 horsepower and reaches 60 mph (97 km/h) in about 1.55 seconds.",
        ],
        "img": "", "img_page": "", "img_author": "", "img_license": "CC BY-SA 4.0",
    },
    {
        "slug": "estrema-fulminea", "car_box": [0, 0, 1, 1], "img_ratio": 1.5, "make": "Automobili Estrema", "model": "Fulminea", "country": "Italy",
        "type": "Hypercar", "years": "2025 – today", "built": "Modena, Italy",
        "version": "Fulminea", "units": "61",
        "range_km": 520, "range_note": "claimed", "battery_kwh": 100, "power_kw": 1500,
        "accel": 1.99, "accel_text": "<2", "top_kmh": None, "dc_kw": None, "charge_time": None,
        "price_eur": 1960000, "price_note": "list price",
        "tagline": "An Italian electric hypercar with more than 2,000 horsepower.",
        "about": [
            "Fulminea comes from the Italian word for lightning. It is built by Automobili Estrema, a small company from the Modena area, home of Ferrari, Lamborghini and Pagani.",
            "Four electric motors make about 2,040 horsepower. Estrema says it reaches 100 km/h in under 2 seconds and 320 km/h in under 10 seconds.",
            "Its battery mixes battery cells with supercapacitors for quick bursts of power. Only 61 will be made.",
        ],
        "img": "", "img_page": "", "img_author": "", "img_license": "CC BY-SA 4.0",
    },
]

# Every car above is electric; the price is the price when new.
for _c in CARS:
    _c.setdefault("cat", "electric")
    _c.setdefault("price_label", "Price when new")
    _c.setdefault("engine", "Electric")

# Classic, hyper, super and F1 cars (added December 2026) are in cars_more.py
from cars_more import MORE_CARS  # noqa: E402
CARS += MORE_CARS
