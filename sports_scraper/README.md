# Sports Scraper Project

## ✅ Status: WORKING WITH CAVEATS

The sports scraper is **successfully working** and **gathering data into MySQL**, but with some limitations noted below.

---

## 📊 Current Data Status

| Component | Status | Details |
|-----------|--------|---------|
| **Matches** | ✅ **WORKING** | Scraping Premier League matches from ESPN API |
| **News** | ✅ **WORKING** | Fetching 6+ recent Premier League news articles |
| **Standings** | ⚠️ **LIMITED** | ESPN API standings endpoint returns empty data |
| **Transfers** | ❌ **NOT IMPLEMENTED** | Requires separate data source (ESPN doesn't provide) |
| **MySQL Storage** | ✅ **WORKING** | Data successfully stored in MySQL database |

---

## 🗄️ Database Setup

**Database Name:** `sports_data`  
**Location:** localhost  
**Credentials:** root / M52535253ali@

### Tables Created:
- `matches` - Match results (2+ records)
- `news` - News articles (6+ records)
- `standings` - Team standings (ready, awaiting data)
- `transfers` - Transfer market (ready, awaiting implementation)
- `teams` - Team information
- `leagues` - League information

---

## 🚀 How to Run

### 1. **Check Everything is Working**
```bash
python diagnostic.py
```
Should show all 3 checks as PASS ✓

### 2. **Test the Scraper**
```bash
python test_scraper.py
```
Should show data being added to all working tables

### 3. **Run Production (24/7 Scraper)**
```bash
python main.py
```
Runs scheduler that scrapes every 15 minutes. Press Ctrl+C to stop.

---

## 📦 Dependencies

All dependencies are in `requirements.txt`:
- `mysql-connector-python` - MySQL connection
- `requests` - HTTP requests for APIs
- `schedule` - Task scheduling
- `python-dotenv` - Environment variables

### Install:
```bash
pip install -r requirements.txt
```

---

## 🔗 Live Data Sources

| Source | Endpoint | Status |
|--------|----------|--------|
| **ESPN Scoreboard** | `/soccer/eng.1/scoreboard` | ✅ Working |
| **ESPN News** | `/soccer/eng.1/news` | ✅ Working |
| **ESPN Standings** | `/soccer/eng.1/standings` | ❌ Empty (API limitation) |

---

## ⚠️ Known Issues & Solutions

### Issue: Empty Standings Table
**Reason:** ESPN API's standings endpoint returns empty data  
**Solutions:**
1. **Scrape Transfermarkt** - More detailed standings data
2. **Use SofaScore API** - Alternative sports data provider
3. **Parse Premier League website** - Official source
4. **Manual database update** - Update standings manually

### Issue: No Transfer Data
**Reason:** ESPN doesn't provide transfer market information  
**Solutions:**
1. **Integrate Transfermarkt API**
2. **Web scrape Transfermarkt.com**
3. **Use Sports Radar API**

### Issue: API Rate Limiting
**Current:** No rate limiting implemented  
**Risk:** High volume of requests may get blocked  
**Solution:** Implement caching and request throttling

---

## 📋 Project Files

```
sports_scraper/
├── scraper/
│   ├── config.py              # Configuration settings
│   ├── database.py            # MySQL connection
│   ├── espn_api.py            # ESPN API functions
│   ├── fixtures_scraper.py    # Match data scraping
│   ├── standings_scraper.py   # Standings data (limited)
│   ├── news_scraper.py        # News articles
│   └── transfer_scraper.py    # Placeholder for transfers
├── scheduler/
│   └── scheduler.py           # Job scheduler (every 15 min)
├── main.py                    # Entry point
├── diagnostic.py              # System health check
├── test_scraper.py            # Test data insertion
├── status_report.py           # Detailed status report
├── check_api.py               # API response debug
├── database.sql               # Database schema
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

---

## 🔧 Configuration

**File:** `scraper/config.py`

```python
DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "M52535253ali@"
DB_NAME = "sports_data"
ESPN_LEAGUE = "eng.1"           # Premier League
SCHEDULE_INTERVAL = 15          # minutes
```

---

## 📈 Example Queries

### View All Matches
```sql
SELECT * FROM matches ORDER BY match_date DESC;
```

### View Recent News
```sql
SELECT title, published FROM news ORDER BY published DESC LIMIT 10;
```

### View Team Statistics
```sql
SELECT team, position, played, wins, draws, losses, points 
FROM standings ORDER BY position;
```

### Count Records by Table
```sql
SELECT 'matches' as table_name, COUNT(*) as count FROM matches
UNION ALL
SELECT 'news', COUNT(*) FROM news
UNION ALL
SELECT 'standings', COUNT(*) FROM standings;
```

---

## 🎯 Next Steps for Developers

### High Priority:
1. **Fix Standings Scraper** - Implement alternative data source
2. **Add Duplicate Prevention** - Use UNIQUE constraints properly
3. **Add Error Logging** - Log failures to file

### Medium Priority:
1. **Implement Transfers** - Add transfer market scraper
2. **Support Multiple Leagues** - Add La Liga, Serie A, etc.
3. **Add Database Backup** - Automated backup schedule

### Low Priority:
1. **Web Dashboard** - Visualize scraped data
2. **REST API** - Expose data via API endpoint
3. **Alerts** - Notify on important match events

---

## 🐛 Troubleshooting

### MySQL Not Running
```bash
# Windows
net start MySQL80

# Linux
sudo service mysql start
```

### Python Module Not Found
```bash
pip install -r requirements.txt --upgrade
```

### API Returns 404
- Check internet connection
- Verify ESPN API is accessible at espn.com
- Confirm league code is correct (eng.1 = Premier League)

### Scheduler Not Running Continuously
- Don't close the terminal window
- Use `nohup python main.py &` on Linux to run in background
- Use Task Scheduler on Windows for persistent execution

---

## 📞 Support

For issues or questions:
1. Check `diagnostic.py` output
2. Review error messages in `status_report.py`
3. Check ESPN API availability
4. Verify MySQL connections

---

## 📝 License

Project Template - Free to modify and extend

---

**Last Updated:** March 6, 2026  
**Version:** 1.0 (Beta)
