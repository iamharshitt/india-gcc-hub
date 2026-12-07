# India GCC Hub

Shortlist Indian cities for a Global Capability Center and compare access to scheduled airports. Choose up to five cities, inspect the nearest airport and nearby airport count, and download a CSV with the source URLs and snapshot dates.

## Run locally

Use Python 3.12.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Data and method

The shortlist covers eight cities. [OurAirports](https://ourairports.com/data/) provides airport coordinates and scheduled-service flags, while [Natural Earth](https://www.naturalearthdata.com/downloads/10m-cultural-vectors/10m-populated-places/) provides city reference points. Both datasets are public domain. The source URLs in the [checked-in data](data/city-access.csv) are pinned to specific commits. Dates describe the snapshots and do not indicate when each airport record was last verified.

The comparison uses great-circle distances and includes medium and large Indian airports with an IATA code and scheduled service. It uses 100 km as a radius, regardless of road access. Flight frequency, road travel time, costs, and other site-selection criteria are outside the dataset.

Regenerate the same data with `python build_city_access.py`. The app reads the bundled snapshot and works without fetching data at runtime.

Market, vendor, and Copilot views remain clearly labeled concept demos using fictional data or scripted content. Policy and talent views are placeholders.
