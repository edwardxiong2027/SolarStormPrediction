"""Export data to JSON for web app"""
import json
from pathlib import Path
from data_loader import load_sunspot_monthly, load_solar_flares, merge_sunspot_flare_data

WEBAPP_DIR = Path(__file__).parent.parent / "webapp" / "src" / "data"
WEBAPP_DIR.mkdir(exist_ok=True, parents=True)

def export_sunspot_data():
    """Export sunspot data to JSON"""
    df = load_sunspot_monthly()
    df = df[df['ssn'] >= 0]  # Remove missing values

    # Sample every 3 months for smaller file size
    df_sampled = df.iloc[::1].copy()

    data = []
    for _, row in df_sampled.iterrows():
        data.append({
            'date': row['date'].strftime('%Y-%m-%d'),
            'year': int(row['year']),
            'month': int(row['month']),
            'ssn': float(row['ssn']) if row['ssn'] >= 0 else None
        })

    with open(WEBAPP_DIR / 'sunspots.json', 'w') as f:
        json.dump(data, f)
    print(f"Exported {len(data)} sunspot records")

def export_flare_data():
    """Export flare summary to JSON"""
    flares = load_solar_flares()

    # Group by year
    flares = flares.copy()
    flares['year_val'] = flares['date'].dt.year.astype(int)

    yearly_data = []
    for year in sorted(flares['year_val'].unique()):
        year_flares = flares[flares['year_val'] == year]
        yearly_data.append({
            'year': int(year),
            'total': len(year_flares),
            'c_class': int((year_flares['class'] == 'C').sum()),
            'm_class': int((year_flares['class'] == 'M').sum()),
            'x_class': int((year_flares['class'] == 'X').sum())
        })

    with open(WEBAPP_DIR / 'flares.json', 'w') as f:
        json.dump(yearly_data, f)
    print(f"Exported {len(yearly_data)} years of flare data")

def export_solar_cycles():
    """Export solar cycle information"""
    cycles = [
        {"number": 1, "start": 1755, "end": 1766, "max": 144.1},
        {"number": 2, "start": 1766, "end": 1775, "max": 193.0},
        {"number": 3, "start": 1775, "end": 1784, "max": 264.3},
        {"number": 4, "start": 1784, "end": 1798, "max": 235.3},
        {"number": 5, "start": 1798, "end": 1810, "max": 82.0},
        {"number": 6, "start": 1810, "end": 1823, "max": 81.2},
        {"number": 7, "start": 1823, "end": 1833, "max": 119.2},
        {"number": 8, "start": 1833, "end": 1843, "max": 244.9},
        {"number": 9, "start": 1843, "end": 1855, "max": 219.9},
        {"number": 10, "start": 1855, "end": 1867, "max": 186.2},
        {"number": 11, "start": 1867, "end": 1878, "max": 234.0},
        {"number": 12, "start": 1878, "end": 1890, "max": 124.4},
        {"number": 13, "start": 1890, "end": 1902, "max": 146.5},
        {"number": 14, "start": 1902, "end": 1913, "max": 107.1},
        {"number": 15, "start": 1913, "end": 1923, "max": 175.7},
        {"number": 16, "start": 1923, "end": 1933, "max": 130.2},
        {"number": 17, "start": 1933, "end": 1944, "max": 198.6},
        {"number": 18, "start": 1944, "end": 1954, "max": 218.7},
        {"number": 19, "start": 1954, "end": 1964, "max": 285.0},
        {"number": 20, "start": 1964, "end": 1976, "max": 156.6},
        {"number": 21, "start": 1976, "end": 1986, "max": 232.9},
        {"number": 22, "start": 1986, "end": 1996, "max": 212.5},
        {"number": 23, "start": 1996, "end": 2008, "max": 180.3},
        {"number": 24, "start": 2008, "end": 2019, "max": 116.4},
        {"number": 25, "start": 2019, "end": None, "max": None}
    ]

    with open(WEBAPP_DIR / 'cycles.json', 'w') as f:
        json.dump(cycles, f)
    print(f"Exported {len(cycles)} solar cycle records")

if __name__ == "__main__":
    print("Exporting data for web app...")
    export_sunspot_data()
    export_flare_data()
    export_solar_cycles()
    print("Done!")
