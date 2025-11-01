import requests
import os
import csv
from io import StringIO
from pathlib import Path

# Data.gov.in: prefer resource id + api key
API_BASE = os.getenv("DATA_GOV_API_BASE", "https://api.data.gov.in/resource")

RAINFALL_RESOURCE_ID = os.getenv("RAINFALL_RESOURCE_ID")
RAINFALL_API_KEY = os.getenv("RAINFALL_API_KEY")

CROP_RESOURCE_ID = os.getenv("CROP_RESOURCE_ID")
CROP_API_KEY = os.getenv("CROP_API_KEY")


def _get_json_or_csv_response(res):
    try:
        return res.json()
    except Exception:
        text = res.text
        try:
            reader = csv.DictReader(StringIO(text))
            return [row for row in reader]
        except Exception:
            return {}


def _fetch_by_resource(resource_id, api_key, params=None):
    if not resource_id:
        return {}
    url = f"{API_BASE}/{resource_id}"
    params = params or {}
    if api_key:
        params = {**params, "api-key": api_key, "format": "json"}
    res = requests.get(url, params=params, timeout=20)
    return _get_json_or_csv_response(res) if res.status_code == 200 else {}


def fetch_rainfall_data(params=None):
    # use resource id + api key
    data = _fetch_by_resource(RAINFALL_RESOURCE_ID, RAINFALL_API_KEY, params=params)
    return data


def fetch_crop_data(params=None):
    data = _fetch_by_resource(CROP_RESOURCE_ID, CROP_API_KEY, params=params)
    return data


def summarize_rainfall(data, state=None, years=None):
    """Compute average rainfall by year for the given state (if present).

    Returns dict: {year: avg_mm}
    """
    if not data:
        return {}
    records = data if isinstance(data, list) else data.get('records', [])
    buckets = {}
    for r in records:
        try:
            st = (r.get('state') or r.get('State') or r.get('STATE') or r.get('district_state') or '').strip()
            yr = r.get('year') or r.get('Year') or r.get('YEAR') or r.get('season') or ''
            # rainfall value heuristics
            rf = None
            for k in ('rainfall', 'mm', 'quantity', 'rain'):
                if k in r and r[k] not in (None, ''):
                    try:
                        rf = float(r[k])
                        break
                    except Exception:
                        continue
            if state and state.lower() not in st.lower():
                continue
            if years and yr:
                if isinstance(years, (list, tuple)) and str(yr) not in [str(y) for y in years]:
                    continue
            if not yr:
                yr = 'unknown'
            if rf is None:
                continue
            buckets.setdefault(yr, []).append(rf)
        except Exception:
            continue
    return {y: (sum(vals) / len(vals)) for y, vals in buckets.items() if vals}


def summarize_crop_production(data, state=None, year=None, top_n=3):
    """Aggregate crop production and return top crops as list of tuples (crop, total).
    """
    if not data:
        return []
    records = data if isinstance(data, list) else data.get('records', [])
    agg = {}
    for r in records:
        try:
            st = (r.get('state') or r.get('State') or r.get('STATE') or '').strip()
            yr = r.get('year') or r.get('Year') or r.get('YEAR') or r.get('season') or ''
            if state and state.lower() not in st.lower():
                continue
            if year and yr and str(year) != str(yr):
                continue
            crop = r.get('crop') or r.get('commodity') or r.get('Crop') or r.get('COMMODITY') or ''
            prod = None
            for k in ('production', 'yield', 'production_tonnes', 'production_in_tonnes', 'qty'):
                if k in r and r[k] not in (None, ''):
                    try:
                        prod = float(r[k])
                        break
                    except Exception:
                        continue
            if not crop:
                continue
            agg[crop] = agg.get(crop, 0) + (prod or 0)
        except Exception:
            continue
    items = sorted(agg.items(), key=lambda x: x[1], reverse=True)
    return items[:top_n]
