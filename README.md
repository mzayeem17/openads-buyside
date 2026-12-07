# OpenAds Buy Side

**An MCP server for programmatic buyers, built with a publisher's eye: supply path audits, DSP campaign health, a deal report both sides can agree on, and Google Ads waste.**

*OpenAds by Zayeem.* Part of OpenAds: see also [OpenAds GAM](https://github.com/mzayeem17/openads-gam) and [OpenAds SpringServe](https://github.com/mzayeem17/openads-springserve). Built on [OpenAds core](https://github.com/mzayeem17/openads-core), [adstxt-manager](https://github.com/mzayeem17/adstxt-manager) and [schain-validator](https://github.com/mzayeem17/schain-validator).

> Status: v0.1.1. Every tool works from report exports (CSV, TSV or JSON rows), so no DSP or Google Ads credentials are needed. Demo mode runs on synthetic data with no network.

Buyers see half of every deal and half of every supply path. This server reads the reports you already export and adds what the sell side knows: who is really allowed to sell a site, why a deal stops spending, and which placements exist only to show ads.

## 60-second quick start (demo mode, no credentials)

Needs [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/mzayeem17/openads-buyside.git
cd openads-buyside
uv sync
uv run openads-buyside call supply_path_audit '{"report": "demo"}'
```

You get a verdict like:

```
"verdict": "2 unauthorised path(s) carrying 662.00 USD (5.3% of the report): the sites' ads.txt files do not list these sellers. 13 path(s) across 5 site(s); 59% direct, 20% reseller, 15% not verifiable. 1 path(s) have more than 3 hops."
```

followed by a keep / drop list per site. The data is synthetic: fictional publishers and exchanges on `*.example` hosts, with planted problems for the tools to find.

Every tool takes `"demo"` as its report. To see the files behind the demo, or to use them as column templates:

```bash
uv run openads-buyside demo export samples
```

### Use it from Claude Code

```bash
claude mcp add openads-buyside -- uv run --directory /absolute/path/to/openads-buyside openads-buyside serve
```

### Use it from Claude Desktop

Add this to `claude_desktop_config.json` (Settings → Developer → Edit Config), then restart Claude Desktop:

```json
{
  "mcpServers": {
    "openads-buyside": {
      "command": "uv",
      "args": ["run", "--directory", "/absolute/path/to/openads-buyside", "openads-buyside", "serve"]
    }
  }
}
```

Then ask: "Audit the supply paths in this DSP report", "Which of my deals are not spending and why?", "Compare the publisher's deal report with mine", or "Where is this Google Ads account wasting money?"

## Tools

| Tool | Profile | What it does |
| --- | --- | --- |
| `supply_path_audit` | trader | Rebuilds each path in a DSP domain / app report from the publisher's ads.txt, the exchange's sellers.json and the schain. Flags unauthorised sellers, long chains and duplicate paths, and gives a keep / drop list per site (a simple SPO list) |
| `dsp_pacing` | trader | Pacing vs budget or impression goal per line, with an end-of-flight projection, the daily rate needed, and the day the budget runs out |
| `dsp_trends` | trader | Win rate, bid rate and CPM by exchange or deal: the last N days against the N before |
| `dsp_deal_check` | trader | Which PMP / PG deals are not spending and at which step they stop (no requests, not bidding, not winning), with the checks a publisher would run |
| `deal_debug` | trader | The publisher's deal report next to the buyer's: finds deal ID mismatches, requests that never arrive, a floor above the bid, blocked creatives and impression gaps, and writes one table both sides can read |
| `google_ads_queries` | search | The GAQL to run with the [official Google Ads MCP server](https://github.com/googleads/google-ads-mcp), one query per tool below |
| `google_ads_search_term_waste` | search | Spend on search terms that never convert, and the negative keywords to add (phrase negatives only for words no converting term contains) |
| `google_ads_pmax_waste` | search | Performance Max search categories that take clicks and never convert |
| `google_ads_placement_review` | search | Where Display, Video and Performance Max ads ran: flags made-for-advertising sites, game and kids apps, children's video and unreal click rates; can read each site's ads.txt |

Profiles: `serve --profile trader` exposes the first five, `--profile search` the Google Ads four, `all` (default) everything. The `trader` tools are also in `troubleshoot`.

## What each report needs

Column names are matched loosely (case, punctuation and units such as "(USD)" are ignored), and each answer lists which column was read as what.

| Tool | Needs | Better with |
| --- | --- | --- |
| `supply_path_audit` | Site (App/URL, Domain), Exchange (Supply Vendor, SSP) | Seller / Publisher ID (makes the check exact), Supply Chain, Impressions, spend |
| `dsp_pacing` | Date, a line column (Line Item, Insertion Order, Campaign), Impressions or spend | Budget or Impression goal, Start date, End date (in the report or in a separate `plan`) |
| `dsp_trends` | Date, Exchange or a deal column, Impressions, spend | Bids, Bid requests |
| `dsp_deal_check` | Date, a deal column (Inventory Source, Deal) | Bid requests, Bids, Inventory Source Type |
| `deal_debug` | Deal ID on both reports | Bid requests, Bids, Impressions, Floor, Average bid CPM, Bids below floor, Creative blocked |
| Google Ads tools | The rows from `google_ads_queries`, or the same report exported from the Google Ads UI | |

Exports from DV360, The Trade Desk and Amazon DSP load without a mapping in most cases. The supply path audit needs each exchange's ads.txt domain. No vendor list is built in: pass `exchange_map`, a JSON object of exchange name → domain (for example `{"SSP One": "ssp-one.example"}`), or use a report whose exchange column already holds domains. Exchanges without a domain are reported as not verifiable and named in the output.

## With the official Google Ads MCP

This server does not connect to Google Ads. Install Google's own server for that, then:

1. `google_ads_queries` returns the GAQL for search terms, Performance Max search categories and placements.
2. Run each query with Google's `search_search` tool.
3. Pass the rows to `google_ads_search_term_waste`, `google_ads_pmax_waste` or `google_ads_placement_review`.

A CSV export from the Google Ads UI works the same way.

## Command line

```bash
uv run openads-buyside tools                       # list the tools
uv run openads-buyside call dsp_deal_check '{"report": "exports/dv360_daily.csv"}'
uv run openads-buyside call deal_debug '{"publisher_report": "pub.csv", "buyer_report": "dsp.csv"}'
uv run openads-buyside serve --profile trader      # MCP over stdio
```

## Safety

- **Read-only.** No tool changes anything in a DSP, an ad server or Google Ads. There are no write tools.
- **No credentials.** Tools read report exports. The only network use is fetching public ads.txt and sellers.json files (in `supply_path_audit`, and in `google_ads_placement_review` when `check_ads_txt` is set).
- **Guarded network.** Those fetches refuse private, loopback and link-local addresses, including through redirects.
- **Guarded file reads.** MCP tools only read `.csv`, `.tsv`, `.txt` and `.json` files, never hidden files. Set `OPENADS_FILES_DIR` to confine reads to one folder.
- **HTTP transport needs a token** when bound beyond localhost (`OPENADS_HTTP_TOKEN`, 24+ characters).
- **No telemetry.**

## Limitations

- Tested on synthetic exports shaped like DV360, The Trade Desk and Amazon DSP reports, and live against public ads.txt and sellers.json files. It has not been run on real DSP or Google Ads accounts. DSP API connectors are not built yet.
- `supply_path_audit` judges web inventory. Apps are listed as not checked: app-ads.txt needs the store listing, which a DSP report does not carry ([inapp-ad-debugger](https://github.com/mzayeem17/inapp-ad-debugger) does that lookup).
- Without a seller ID column, a path is judged by exchange only. Without a schain column, hop counts are a lower bound.
- The keep / drop list assumes a publisher's own account is the best route. Check deal terms and reach before blocking anything.
- Deal diagnoses name the usual cause for each step; the reports alone cannot always prove which one applies.
- Google reports no cost for Performance Max search categories or placements, so those are judged on clicks and impressions.
- The made-for-advertising signals are warning signs for review, not an industry classification.

## Development

```bash
uv sync
uv run pytest --cov
uv run ruff check . && uv run ruff format --check .
uv run mypy src
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). Sources and API versions are in [research-notes.md](research-notes.md).

## License

MIT © Mohttashim Zayeem Chekan. OpenAds by Zayeem.
