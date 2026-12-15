import requests

tests = [
    ('https://api-samenmeten.rivm.nl/v1.0', {}),
    ('https://api-samenmeten.rivm.nl/v1.0/Things', {'$top': 2}),
    ('https://api-samenmeten.rivm.nl/v1.0/Locations', {'$top': 2}),
    ('https://api-samenmeten.rivm.nl/v1.0/Locations', {
        '$filter': "st_within(location, geography'POLYGON((6.86 52.20,6.93 52.20,6.93 52.24,6.86 52.24,6.86 52.20))')",
        '$top': 5}),
]
for url, params in tests:
    try:
        r = requests.get(url, params=params, timeout=60)
        print(f'{r.status_code}  {r.headers.get("content-type")}  {r.url[:120]}')
        print('   ', repr(r.text[:300]), '\n')
    except Exception as e:
        print('ERROR', url, e, '\n')