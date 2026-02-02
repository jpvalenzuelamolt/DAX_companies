# DAX 40 Data Collection & Analysis Project

## Overview
This project collects, processes, and analyzes data for the **DAX 40 companies** (German stock market index).

It is structured into two main phases:

**Phase 1 – Data Collection & Processing**
- Scraping company and financial data from Wikipedia
- Performing NLP-based entity extraction
- Downloading and resizing company logos
- Storing all data in a DuckDB database

**Phase 2 – Data Analysis & Visualization**
- Aggregating market capitalization data
- Creating visualizations and exploratory analysis
- Generating plots for insights and reporting

---

## Table of Contents
- [Installation](#installation)
- [How to Run](#how-to-run)
  - [Phase 1: Data Collection](#phase-1-data-collection)
  - [Phase 2: Data Analysis](#phase-2-data-analysis)
- [Expected Outputs](#expected-outputs)
- [Project Structure](#project-structure)
- [Dependencies](#dependencies)
- [Troubleshooting](#troubleshooting)

---

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)
- Internet connection (required for web scraping)

### Setup Instructions

**1. Clone the repository:**
```bash
git clone <repository-url>
cd DSF_final_assignment
```

**2. Create a Python virtual environment (recommended):**

```bash
python -m venv .venv
```

**3. Activate the virtual environment:**

**Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**Linux / MacOS:**
```bash
source .venv/bin/activate
```

**4. Install dependencies:**

```bash
pip install -r requirements.txt
```

The `requirements.txt` file includes the following packages:
- `duckdb` - Analytical database
- `pandas` - Data manipulation
- `requests` - Web scraping
- `beautifulsoup4` - HTML parsing
- `imageio` - Image loading & saving
- `Pillow` - Image processing
- `numpy` - Numerical operations
- `matplotlib` - Plotting
- `seaborn` - Statistical visualization
- `scipy` - Image resizing (optional)

---

## How to Run

### Phase 1: Data Collection

Phase 1 gathers and processes all raw data.

**Option 1: Run the orchestrator (recommended):**

```bash
python main.py
```

This will automatically run all Phase 1 scripts in the correct order.

**Option 2: Run scripts individually (for debugging):**

```bash
python 1_1_scrape_dax.py
python 1_2_scrape_finance.py
python 1_3_nlp_entities.py
python 1_4_download_logos.py
```

**What Phase 1 does:**
- Scrapes DAX 40 company data from Wikipedia
- Stores company metadata (ticker, sector, name) in DuckDB
- Scrapes financial information (market capitalization)
- Applies NLP to extract named entities from company descriptions
- Downloads company logos and resizes them using NumPy-based image processing
- Saves all results into a DuckDB database

**Estimated runtime:** 5-10 minutes (depending on connection and rate limits)

---

### Phase 2: Data Analysis

Phase 2 performs analysis and generates plots from the collected data.

**To run Phase 2:**

```bash
python 2_1_cap_by_sector.py
python 2_2_visuals.py
```

**What Phase 2 does:**
- Aggregates total market capitalization by sector
- Counts companies per sector
- Identifies top 10 companies by market capitalization
- Analyzes named entity distributions
- Computes average market capitalization by sector (optional bonus)
- Generates publication-ready plots

**Estimated runtime:** 1-3 minutes

---

## Expected Outputs

### Database

After Phase 1, you should see:

**Database file:**
- `data/dax.duckdb` - DuckDB database containing all structured data

### Logos

After running `1_4_download_logos.py`:

**Folder:** `logos/`
- Resized PNG images (factor 4 reduction)
- Naming convention: `TICKER_logo.png`

**Examples:**
- `BMW_logo.png`
- `SAP_logo.png`

### Plots

After Phase 2, generated inside the `plots/` folder:

**Visualization files:**
- `market_cap_by_sector.png` - Total market capitalization per sector
- `companies_per_sector.png` - Number of DAX companies per sector
- `top10_market_cap.png` - Top 10 DAX companies by market cap
- `entity_distribution.png` - Most frequent named entities from NLP analysis
- `avg_market_cap_by_sector.png` - Average market capitalization by sector (optional bonus)

### Console Output

**Phase 1:**
- Progress messages showing data collection status
- Number of companies processed
- Logo download status
- Any errors or warnings during scraping

**Phase 2:**
- Summary statistics
- Plot generation confirmations
- Location of generated files

---

## Project Structure

```
DSF_final_assignment/
│
├── data/
│   └── dax.duckdb                 # DuckDB database
│
├── logos/                         # Downloaded & resized company logos
├── plots/                         # Generated visualizations
│
├── main.py                        # Orchestrator script for Phase 1 and 2
│
├── 1_1_scrape_dax.py              # Scrape DAX company data
├── 1_2_scrape_finance.py          # Scrape financial data
├── 1_3_nlp_entities.py            # NLP entity extraction
├── 1_4_download_logos.py          # Download & resize logos
│
├── 2_1_cap_by_sector.py           # Market cap aggregation
├── 2_2_visuals.py                 # Plots & optional analysis
│
├── README.md                      # This file
├── requirements.txt               # Python dependencies
└── .venv/                         # Virtual environment (created during setup)
```

---

## DuckDB Data Dictionary

The DuckDB database (`data/dax.duckdb`) contains the following tables:

### Table: `dax`
| Column | Type | Description |
|--------|------|-------------|
| `ticker` | TEXT | Company stock ticker |
| `company_name` | TEXT | Full company name |
| `sector` | TEXT | Industry sector |
| `description` | TEXT | Company description (Wikipedia) |

### Table: `finance`
| Column | Type | Description |
|--------|------|-------------|
| `ticker` | TEXT | Company stock ticker |
| `market_cap` | DOUBLE | Market capitalization (numeric) |

### Table: `entities`
| Column | Type | Description |
|--------|------|-------------|
| `ticker` | TEXT | Company stock ticker |
| `entity_list` | TEXT | Comma-separated named entities (NLP) |

### Table: `cap_sec`
| Column | Type | Description |
|--------|------|-------------|
| `sector` | TEXT | Industry sector |
| `total_market_cap` | DOUBLE | Total market capitalization per sector |

---

## Dependencies

The project requires the following Python packages (installed via `requirements.txt`):

| Package | Purpose |
|---------|---------|
| `duckdb` | Analytical database |
| `pandas` | Data manipulation |
| `requests` | Web scraping |
| `beautifulsoup4` | HTML parsing |
| `imageio` | Image loading & saving |
| `Pillow` | Image processing |
| `numpy` | Numerical operations |
| `matplotlib` | Plotting |
| `seaborn` | Statistical visualization |
| `scipy` | Image resizing (optional) |

---

## Troubleshooting

### Common Issues

**1. Wikipedia rate-limiting (429 errors):**
```
Solution:
- Add delays between requests
- Re-run the script after a few minutes
- Wikimedia may temporarily block automated downloads
```

**2. Logos fail to download (SVG thumbnails):**
```
Solution:
- Some Wikipedia thumbnails return server errors
- Script handles failures gracefully and continues
- Missing logos will not prevent the rest of the pipeline from running
```

**3. DuckDB file not found in Phase 2:**
```
Solution:
- Make sure Phase 1 has been run first
- Check that data/dax.duckdb exists
- Verify all Phase 1 scripts completed successfully
```

**4. No plots generated:**
```
Solution:
- Ensure plots/ directory exists (create it manually if needed)
- Check database tables contain data
- Review console output for errors
- Verify matplotlib backend is configured correctly
```

**5. Virtual environment activation fails (Windows):**
```
Solution: Run PowerShell as Administrator and execute:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**6. Package installation errors:**
```
Solution: Upgrade pip first:
python -m pip install --upgrade pip
Then retry: pip install -r requirements.txt
```

---

## Notes

- **Data Source:** Publicly available Wikipedia content
- **Educational Use:** This project is intended for academic purposes
- **Data Accuracy:** Financial figures may not be real-time or exact
- **Robots Policy:** Excessive scraping may trigger temporary blocks from Wikipedia

---

## License

This project is for educational purposes only.

---

## Contact

For questions or issues, please open an issue in the repository.
