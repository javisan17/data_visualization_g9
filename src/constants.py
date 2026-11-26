"""Domain constants, readable labels, and colorblind-safe palettes (Munzner / CIE HCL compliant)."""

from __future__ import annotations

# Official 2011 U.S. BTS carrier code -> airline name mapping (all 15 carriers in hflights)
CARRIER_NAMES: dict[str, str] = {
    "XE": "ExpressJet Airlines",
    "CO": "Continental Airlines",
    "WN": "Southwest Airlines",
    "OO": "SkyWest Airlines",
    "MQ": "American Eagle Airlines",
    "US": "US Airways",
    "AA": "American Airlines",
    "DL": "Delta Air Lines",
    "EV": "Atlantic Southeast Airlines",
    "FL": "AirTran Airways",
    "UA": "United Airlines",
    "F9": "Frontier Airlines",
    "B6": "JetBlue Airways",
    "AS": "Alaska Airlines",
    "YV": "Mesa Airlines",
}

# Ordered by total flight volume descending
CARRIER_ORDER: list[str] = [
    "XE", "CO", "WN", "OO", "MQ", "US", "AA", "DL", "EV", "FL", "UA", "F9", "B6", "AS", "YV"
]

CARRIER_CHOICES: dict[str, str] = {
    code: f"{code} · {CARRIER_NAMES[code]}" for code in CARRIER_ORDER
}

ORIGIN_NAMES: dict[str, str] = {
    "IAH": "IAH · George Bush Intercontinental",
    "HOU": "HOU · William P. Hobby",
}

MONTH_NAMES: dict[int, str] = {
    1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
    7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec",
}

MONTH_FULL_NAMES: dict[int, str] = {
    1: "January", 2: "February", 3: "March", 4: "April", 5: "May", 6: "June",
    7: "July", 8: "August", 9: "September", 10: "October", 11: "November", 12: "December",
}

DAY_NAMES: dict[int, str] = {
    1: "Mon", 2: "Tue", 3: "Wed", 4: "Thu", 5: "Fri", 6: "Sat", 7: "Sun",
}

DAY_FULL_NAMES: dict[int, str] = {
    1: "Monday", 2: "Tuesday", 3: "Wednesday", 4: "Thursday",
    5: "Friday", 6: "Saturday", 7: "Sunday",
}

SEASON_MONTHS: dict[str, list[int]] = {
    "Winter": [12, 1, 2],
    "Spring": [3, 4, 5],
    "Summer": [6, 7, 8],
    "Autumn": [9, 10, 11],
}

MONTH_TO_SEASON: dict[int, str] = {
    month: season for season, months in SEASON_MONTHS.items() for month in months
}

SEASON_ORDER: list[str] = ["Winter", "Spring", "Summer", "Autumn"]

CANCELLATION_LABELS: dict[str, str] = {
    "A": "Carrier (Internal)",
    "B": "Weather",
    "C": "National Airspace (NAS)",
    "D": "Security",
}

# Major 2011 U.S. federal/travel holidays visible in Houston traffic anomalies
US_HOLIDAYS_2011: dict[str, str] = {
    "2011-01-01": "New Year's Day",
    "2011-01-17": "MLK Jr. Day",
    "2011-02-21": "Presidents' Day",
    "2011-05-30": "Memorial Day",
    "2011-07-04": "Independence Day",
    "2011-09-05": "Labor Day",
    "2011-11-24": "Thanksgiving Day",
    "2011-12-25": "Christmas Day",
}

# Strictly perceptually uniform & colorblind-safe palettes (NO rainbow colormaps)
SEQUENTIAL_PALETTES: dict[str, str] = {
    "Blues": "Blues (Sequential)",
    "Viridis": "Viridis (Perceptually Uniform)",
    "Cividis": "Cividis (Colorblind-Optimized)",
    "YlGnBu": "YlGnBu (Multi-hue Sequential)",
}

DIVERGING_PALETTES: dict[str, str] = {
    "RdBu_r": "Blue–White–Red (Colorblind-Safe)",
    "PuOr_r": "Purple–White–Orange (Colorblind-Safe)",
    "BrBG": "Brown–White–Teal (Colorblind-Safe)",
}

# Okabe-Ito colorblind-safe categorical palette for Origins & Focus airlines
OKABE_ITO: dict[str, str] = {
    "blue": "#0072B2",
    "orange": "#E69F00",
    "vermilion": "#D55E00",
    "bluish_green": "#009E73",
    "sky_blue": "#56B4E9",
    "reddish_purple": "#CC79A7",
    "yellow": "#F0E442",
    "slate": "#475569",
    "muted": "#94A3B8",
}

ORIGIN_COLORS: dict[str, str] = {
    "IAH": OKABE_ITO["blue"],
    "HOU": OKABE_ITO["vermilion"],
}
