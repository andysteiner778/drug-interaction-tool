# Drug Interaction & Harm Reduction Web Tool

Built and deployed an interactive Flask/JS web tool hosted on PythonAnywhere for quick, reliable drug interaction safety checks across 16 substances (120+ pairings), each with a clinical risk rating and plain-language harm-reduction explanation — tailored for student safety outreach via QR codes.

## Run it

The whole thing is a single self-contained app.py — the HTML, CSS, JavaScript and the full interaction dataset are all embedded in that one file, so there are no templates, static folders or database to set up.

1. Save the script. Hit Copy above and save it locally as app.py.
2. Install the only dependency.

   ```
   pip install flask
   ```
3. Run it. Flask's dev server starts on http://127.0.0.1:5000.

   ```
   python app.py
   ```
4. Optionally enable debug mode. The script calls app.run(debug=os.environ.get("FLASK_DEBUG") == "1"), so debug/auto-reload is off unless you set that variable.

   ```
   # Windows
   set FLASK_DEBUG=1
   
   # macOS / Linux
   export FLASK_DEBUG=1
   ```
5. Open http://127.0.0.1:5000 in a browser and pick two substances from the dropdowns.

Note: No API keys, config files or environment setup beyond that. Nothing is fetched at runtime — every risk rating and harm-reduction note is baked into the interaction table inside app.py, so it works fully offline.

Part of [my portfolio](https://andysteiner778.github.io/AndySteiner/).
