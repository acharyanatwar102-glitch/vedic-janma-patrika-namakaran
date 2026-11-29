# How to validate accuracy (please do this before relying on a report)
No software can honestly promise "100% accuracy": results depend on the ayanamsa chosen, ephemeris (Swiss Ephemeris data files vs built-in Moshier),
sunrise definition, and the exactness of the recorded birth time. This app shows these choices in every report so they can be compared.

1. Pick 3-5 births you trust (include one before sunrise, one near a Nakshatra/Lagna change, one outside India).
2. Generate each report here, then compute the same chart in an independent tool (for example Drik Panchang, JHora, or Jagannatha Hora) using the SAME ayanamsa, node type and sunrise definition.
3. Compare: Sun/Moon/Lagna longitudes (should match within about 1 arc-minute), Tithi/Nakshatra/Yoga/Karana and their end times (within a minute or two), sunrise (within the definition difference).
4. Record differences and send them to the developer. A difference larger than a few arc-minutes means a bug, not a convention.
5. Run `pytest` in /backend. The tests marked as ephemeris tests only run where pyswisseph is installed.
