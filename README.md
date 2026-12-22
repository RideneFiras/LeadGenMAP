# LeadGenMAP

Find businesses in an area by moving a map. Pick a type of business, frame the area you want, and get a list with names, addresses, phone numbers, websites and ratings.

![Search form with a dark map of northern Tunisia](map.png)

## What it does

- Searches Google Maps results through the [Serper](https://serper.dev) API, for the area shown on the map.
- Takes a business type and an optional keyword, such as "accountant" and "tax".
- Saves the results so you can give each lead a status and a note.
- Imports and exports CSV.

## Built with

FastAPI, SQLite, Leaflet, plain HTML, CSS and JavaScript, Docker.

## Run it

You need Python 3.10 or newer and a Serper API key.

```bash
git clone https://github.com/RideneFiras/LeadGenMAP.git
cd LeadGenMAP
```

Create a `.env` file with your key:

```
SERPER_API_KEY=your_key
```

Then start it with Docker (`make up`), or with Python:

```bash
pip install -r backend/requirements.txt
make run
```

Open http://localhost:8000.

## License

MIT
