# Universal Lead Generator (Map-Based)

A powerful lead generation tool that scrapes business contact information from Google Maps using the Serper API. Features an interactive map for precise area targeting and a comprehensive list of business types.

![Map Interface](map.png)

## Features

*   **Interactive Map Search**: Drag and zoom to select your target area.
*   **Comprehensive Place Types**: Search for Restaurants, Gyms, Dentists, Lawyers, and more.
*   **Lead Management**: View results in a clean dashboard.
*   **CSV Export/Import**: Easily manage your lead data.
*   **Containerized**: Run with Docker or locally with Python.

## Setup

### Prerequisites

*   Python 3.10+
*   Serper API Key (Get one at [serper.dev](https://serper.dev))

### Installation

1.  Clone the repository:
    ```bash
    git clone https://github.com/RideneFiras/LeadGenMAP.git
    cd LeadGenMAP
    ```

2.  Create a `.env` file in the root directory:
    ```bash
    cp .env.example .env
    # Edit .env and add your SERPER_API_KEY
    ```

3.  Run the application:
    ```bash
    make run
    ```
    Or with Docker:
    ```bash
    make up
    ```

4.  Open your browser at `http://localhost:8000`.

## Usage

1.  Select a "Target Type" (e.g., Accountant).
2.  (Optional) Enter a keyword (e.g., "Tax").
3.  Drag the map to the area you want to search.
4.  Click "Start Scraping Area".

## License

MIT
