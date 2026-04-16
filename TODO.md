# Smart Crop Recommendation - Feature Enhancement TODO

## Approved Plan Steps (Completed: 3/7) ✓

### Phase 1: Core Fixes
- [x] **Step 1**: Update `app.py` - Add WEATHER_API_KEY env var, rewrite `/weather` endpoint with Visual Crossing API + fallback rainfall=85mm.
- [ ] **Step 2**: Test `/weather` endpoint manually (user: `curl` or browser test post-restart).
- [x] **Step 3**: Update `templates/index.html` - Add PIN input + Fetch Weather button in Manual tab.

### Phase 2: Manual Pincode Feature
- [x] **Step 4**: Add JS functions: `fetchManualPinWeather()` to geocode + populate temp/humidity/rainfall only (N/P/K/ph unchanged).
- [x] **Step 5**: Update `predictFromLocation()` for Manual tab compatibility.
- [x] **Step 6**: Update `static/style.css` - Style new `.manual-weather-section`.

### Phase 3: Testing & Completion
- [ ] **Step 7**: User tests full flow → rainfall realistic, manual PIN works → attempt_completion.

**All edits complete!** 🎉

### Phase 3: Testing & Completion
- [ ] **Step 7**: User tests full flow → rainfall realistic, manual PIN works → attempt_completion.

### Phase 2: Manual Pincode Feature
- [ ] **Step 3**: Update `templates/index.html` - Add PIN input + Fetch Weather button in Manual tab.
- [ ] **Step 4**: Add JS functions: `fetchManualPinWeather()` to geocode + populate temp/humidity/rainfall only (N/P/K/ph unchanged).
- [ ] **Step 5**: Update `predictFromLocation()` for Manual tab compatibility.
- [ ] **Step 6**: Update `static/style.css` - Style new `.manual-weather-section`.

### Phase 3: Testing & Completion
- [ ] **Step 7**: User tests full flow → rainfall realistic, manual PIN works → attempt_completion.

**Next**: Get free API key from https://www.visualcrossing.com/weather-api, `set WEATHER_API_KEY=your_key`, `python app.py`, test Location tab → rainfall fixed. Ready for Step 3?

- [ ] **Step 2**: Test `/weather` endpoint manually (user: `curl` or browser test post-restart).

### Phase 2: Manual Pincode Feature
- [ ] **Step 3**: Update `templates/index.html` - Add PIN input + Fetch Weather button in Manual tab.
- [ ] **Step 4**: Add JS functions: `fetchManualPinWeather()` to geocode + populate temp/humidity/rainfall only (N/P/K/ph unchanged).
- [ ] **Step 5**: Update `predictFromLocation()` for Manual tab compatibility.
- [ ] **Step 6**: Update `static/style.css` - Style new `.manual-weather-section`.

### Phase 3: Testing & Completion
- [ ] **Step 7**: User tests full flow → rainfall realistic, manual PIN works → attempt_completion.

**Next**: Proceed to Step 1? Run `python app.py` after edits to test.

