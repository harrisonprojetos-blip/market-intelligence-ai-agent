# Market Intelligence AI Agent

![Status](https://img.shields.io/badge/Status-In%20Development-orange)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow)
![AI](https://img.shields.io/badge/AI-Gemini-blueviolet)

## About the Project

**Market Intelligence AI Agent** is a market intelligence project that combines automation, data analytics, and generative artificial intelligence to monitor economic indicators and transform raw data into strategic insights.

The solution collects economic indicators from the Central Bank of Brazil, processes and stores the data, identifies relevant variations, generates AI-powered analysis, and presents the results through an interactive Power BI dashboard.

The project is currently under development, with its core integrations implemented and final validation and refinement in progress.

## Project Objective

To develop an intelligent agent capable of automating economic indicator monitoring, identifying relevant market movements, and generating analytical reports to support economic scenario assessment and decision-making.

## Solution Architecture

1. **Data Collection:** Integration with the Central Bank of Brazil's SGS API.
2. **Data Processing:** Data cleaning, transformation, and storage using Python and SQLite.
3. **Monitoring:** Calculation of indicator variations and application of rules to identify alerts.
4. **Artificial Intelligence:** Integration with Google Gemini to generate analytical reports and insights.
5. **Automation:** Scheduled execution through GitHub Actions.
6. **Data Storage:** Export of economic indicators and AI reports into CSV files stored on GitHub.
7. **Data Visualization:** Power BI integration for monitoring indicators, alerts, and AI-generated insights.

## Monitored Economic Indicators

- **Selic Rate:** Brazil's benchmark interest rate.
- **IPCA:** Brazil's official consumer inflation index.
- **USD/BRL Exchange Rate:** US dollar exchange rate against the Brazilian real.

## Technologies Used

| Technology | Application |
|---|---|
| Python | Agent development and data processing |
| SQLite | Structured data storage |
| Central Bank SGS API | Economic data collection |
| Google Gemini | AI-powered analysis and report generation |
| Pandas | Data manipulation and processing |
| GitHub Actions | Workflow automation |
| GitHub | Version control and data storage |
| Power BI | Dashboard and strategic visualization |
| Telegram Bot API | Automated notifications |

## Implemented Features

- Automated collection of economic indicators.
- Data processing and structured storage.
- Monitoring of economic indicator variations.
- Rule-based alert identification.
- AI-generated analytical reports.
- Automated Telegram notifications.
- CSV export of indicators and AI reports.
- Integration of GitHub-hosted data with Power BI.

## Power BI Dashboard

The project includes a Power BI dashboard designed to monitor economic conditions and provide strategic insights.

The dashboard features:

- Economic indicators and historical trends.
- Daily indicator variations.
- Market monitoring and alert status.
- AI-generated reports and insights.
- Executive summary with overall market priority.

Dashboard file: [`powerbi/Market_Intelligence_Dashboard.pbix`](powerbi/Market_Intelligence_Dashboard.pbix).

Link Streamlit: (https://sample-superstore-analytics.streamlit.app/).

## Automation and Data Updates

The agent uses GitHub Actions to execute its data processing workflow on a scheduled basis.

After each execution, the CSV files are updated in the repository, allowing Power BI to retrieve the latest available data directly from GitHub.

## Repository Structure

```text
market-intelligence-ai-agent/
│
├── .github/
│   └── workflows/
│
├── data/
│   ├── indicadores.csv
│   └── relatorios_ia.csv
│
├── powerbi/
│   ├── Market_Intelligence_Dashboard.pbix
│   └── README.md
│
├── main.py
├── market_intelligence_agent.ipynb
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

## Setup and Configuration

To run the agent locally, install the project dependencies:

```bash
pip install -r requirements.txt
```

The following environment variables must also be configured for external integrations:

- `GEMINI_API_KEY`
- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`

Credentials must be stored securely and must never be committed directly to the repository.

## Development Status

**Implemented:**
- Python-based agent architecture.
- Central Bank of Brazil API integration.
- SQLite database.
- Google Gemini integration.
- Telegram notifications.
- GitHub Actions automation.
- Data and report CSV exports.
- Power BI integration.

**In Development / Finalization:**
- End-to-end data update workflow validation.
- Power BI dashboard visual refinement.
- Technical documentation and results reporting.
- Final portfolio presentation.

## Final Notes

This project demonstrates the practical application of knowledge in Computer Engineering, data analytics, automation, API integration, database management, artificial intelligence, and Business Intelligence.

Its goal is to demonstrate how multiple technologies can be integrated into an automated market intelligence solution that transforms economic data into actionable insights.
